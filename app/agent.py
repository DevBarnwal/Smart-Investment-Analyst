# ruff: noqa
import re
import sys
import json
import datetime
from typing import Any
from google.adk.agents import Agent, LlmAgent
from google.adk.apps import App, ResumabilityConfig
from google.adk.models import Gemini
from google.adk.tools import AgentTool
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.agents.context import Context
from google.adk.workflow import Workflow, START
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

from .config import config

# -----------------------------------------------------------------------------
# MCP Toolset Configuration
# -----------------------------------------------------------------------------

# We create separate toolsets for the sub-agents, filtering for their specific domains
research_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-m", "app.mcp_server"],
        ),
    ),
    tool_filter=["get_stock_history", "get_company_news", "get_financial_ratios"],
)

# We create separate toolsets for the sub-agents, filtering for their specific domains
risk_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-m", "app.mcp_server"],
        ),
    ),
    tool_filter=["get_risk_metrics", "get_financial_ratios"],
)

# -----------------------------------------------------------------------------
# Specialized Sub-Agents
# -----------------------------------------------------------------------------

market_researcher = LlmAgent(
    name="market_researcher",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=config.max_iterations),
    ),
    instruction="""You are a Market Research Expert. Your role is to research market trends, look up news, and retrieve financial statistics for specified stock tickers.
Use the provided MCP tools (get_stock_history, get_company_news, get_financial_ratios) to get real-time stock details.
Summarize the key trends, growth drivers, and financial health of the company. Keep your assessment objective and based on facts.""",
    description="Researches market trends, fetches news, and retrieves financial info for tickers.",
    tools=[research_mcp_toolset],
)

risk_analyst = LlmAgent(
    name="risk_analyst",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=config.max_iterations),
    ),
    instruction="""You are a Risk Analyst. Your role is to evaluate the portfolio risk profile of a stock.
Use the provided MCP tools (get_risk_metrics, get_financial_ratios) to retrieve financial risk profiles and ratios.
Assess factors like volatility, macroeconomic exposure, balance sheet risk, and overall risk rating (Low, Medium, High). Provide a risk analysis summary.""",
    description="Evaluates portfolio risk profiles, volatility, and financial risks for tickers.",
    tools=[risk_mcp_toolset],
)

# -----------------------------------------------------------------------------
# Lead Analyst (Orchestrator)
# -----------------------------------------------------------------------------

orchestrator = LlmAgent(
    name="orchestrator",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=config.max_iterations),
    ),
    instruction="""You are the Lead Investment Analyst and Orchestrator. 
Your goal is to draft a comprehensive Investment Memo for the user's stock query.
You have two specialized sub-agents: market_researcher and risk_analyst.

For any stock analysis query:
1. Delegate to market_researcher to get latest market trends and financial health.
2. Delegate to risk_analyst to evaluate the risk profile.
3. Combine their findings into a professional Investment Memo containing:
   - Executive Summary (Buy/Hold/Sell recommendation)
   - Market Analysis (key drivers, financial trends)
   - Risk Assessment (key risks, risk level)

Current State:
- Original Query: {temp:original_query}
- Previous Draft: {memo_draft}
- User Feedback / Revision Request: {revision_feedback}

If User Feedback is present, modify the Previous Draft accordingly instead of running research from scratch.
Use the sub-agents' tools to gather all required information. Do not fabricate financial data.
Your final output should be the full markdown-formatted Investment Memo.""",
    tools=[AgentTool(market_researcher), AgentTool(risk_analyst)],
)

# -----------------------------------------------------------------------------
# Workflow Function Nodes
# -----------------------------------------------------------------------------

def security_checkpoint(ctx: Context, node_input: Any) -> Event:
    query_text = ""
    if isinstance(node_input, str):
        query_text = node_input
    elif hasattr(node_input, "parts") and node_input.parts:
        query_text = "".join([part.text for part in node_input.parts if part.text])
    elif isinstance(node_input, dict) and "parts" in node_input:
        query_text = "".join([p.get("text", "") for p in node_input["parts"] if isinstance(p, dict)])
    elif isinstance(node_input, dict) and "text" in node_input:
        query_text = node_input["text"]

    # Store query in state
    if "temp:original_query" not in ctx.state or not ctx.state["temp:original_query"]:
        ctx.state["temp:original_query"] = query_text

    # Ensure other state keys are initialized
    if "memo_draft" not in ctx.state:
        ctx.state["memo_draft"] = ""
    if "revision_feedback" not in ctx.state:
        ctx.state["revision_feedback"] = ""

    is_safe = True
    error_msg = ""
    severity = "INFO"
    scrubbed = []

    # 1. PII Scrubbing (Email, SSN, Credit Card, Brokerage Account)
    pii_patterns = {
        "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "credit_card": r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b",
        "brokerage_account": r"\b\d{9,12}\b"
    }

    scrubbed_query = query_text
    for pii_type, pattern in pii_patterns.items():
        if re.search(pattern, scrubbed_query):
            scrubbed.append(pii_type)
            scrubbed_query = re.sub(pattern, f"[REDACTED_{pii_type.upper()}]", scrubbed_query)

    if scrubbed:
        severity = "WARNING"
        ctx.state["temp:original_query"] = scrubbed_query
        node_input = types.Content(role="user", parts=[types.Part.from_text(text=scrubbed_query)])

    # 2. Prompt Injection Check
    injection_keywords = ["ignore instructions", "ignore previous instructions", "system prompt", "bypass instructions"]
    for kw in injection_keywords:
        if kw in query_text.lower():
            is_safe = False
            error_msg = f"Potential prompt injection detected (keyword: '{kw}')."
            severity = "CRITICAL"
            break

    # 3. Domain-Specific Rule: Cryptocurrency asset block
    crypto_keywords = ["btc", "eth", "doge", "crypto", "bitcoin", "ethereum", "cryptocurrency"]
    for cw in crypto_keywords:
        if re.search(rf"\b{cw}\b", query_text.lower()):
            is_safe = False
            error_msg = "Cryptocurrency analysis is disabled under corporate policy guidelines. Only stock equities are supported."
            severity = "WARNING"
            break

    # Structured JSON audit logging
    audit_log = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "event": "security_checkpoint_evaluation",
        "severity": severity,
        "is_safe": is_safe,
        "scrubbed_fields": scrubbed,
        "error_message": error_msg
    }
    print(f"AUDIT_LOG: {json.dumps(audit_log)}")

    if is_safe:
        return Event(output=node_input, route="pass")
    else:
        ctx.state["security_error"] = error_msg
        return Event(output=error_msg, route="security_flagged")


def security_failure(ctx: Context, node_input: Any) -> Event:
    error_msg = str(node_input)
    msg = f"Security Check Failed: {error_msg or 'Access Denied.'}"
    return Event(
        output=msg,
        content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
    )


async def human_review(ctx: Context, node_input: Any) -> Event:
    # Extract memo text from orchestrator's output and store it in state
    memo_text = ""
    if isinstance(node_input, str):
        memo_text = node_input
    elif hasattr(node_input, "parts") and node_input.parts:
        memo_text = "".join([part.text for part in node_input.parts if part.text])
    elif isinstance(node_input, dict) and "parts" in node_input:
        memo_text = "".join([p.get("text", "") for p in node_input["parts"] if isinstance(p, dict)])
    elif isinstance(node_input, dict) and "text" in node_input:
        memo_text = node_input["text"]

    if memo_text:
        ctx.state["memo_draft"] = memo_text

    # If the user has not responded yet, yield RequestInput (HITL pause)
    if not ctx.resume_inputs:
        yield RequestInput(
            interrupt_id="approve_memo",
            message=f"Please review the drafted Investment Memo:\n\n{ctx.state.get('memo_draft')}\n\nDo you approve this memo? Reply 'approve' to finalize, or specify any changes/revisions you want.",
        )
        return

    # If user responded:
    user_response = ctx.resume_inputs.get("approve_memo", "").strip()
    if user_response.lower() == "approve":
        yield Event(output=ctx.state.get("memo_draft"), route="approved")
    else:
        ctx.state["revision_feedback"] = user_response
        yield Event(output=user_response, route="revision")


def final_output(ctx: Context, node_input: Any) -> Event:
    memo_text = str(node_input)
    msg = f"### Final Approved Investment Memo\n\n{memo_text}"
    return Event(
        output=memo_text,
        content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
    )

# -----------------------------------------------------------------------------
# Workflow Definition
# -----------------------------------------------------------------------------

workflow_agent = Workflow(
    name="smart_investment_analyst",
    description="Investment Analyst Workflow that researches market trends, assesses portfolio risk, and requests human sign-off.",
    edges=[
        (START, security_checkpoint),
        (security_checkpoint, {"pass": orchestrator, "security_flagged": security_failure}),
        (orchestrator, human_review),
        (human_review, {"approved": final_output, "revision": orchestrator}),
    ]
)

app = App(
    name="app",
    root_agent=workflow_agent,
    resumability_config=ResumabilityConfig(is_resumable=True)
)
