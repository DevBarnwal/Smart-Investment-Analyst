# Submission Write-Up: Smart Investment Analyst

## 1. Problem Statement
In the fast-paced world of financial markets, professional and retail investors need to process vast amounts of unstructured and structured data (market trends, news articles, financial ratios, risk metrics) before making investment decisions. Doing this manually is time-consuming, prone to human error, and poses compliance risks (such as exposing sensitive personal account details or violating internal asset investment guidelines).

`smart-investment-analyst` addresses this by orchestrating a secure, secure-by-design multi-agent workflow that aggregates market data, evaluates volatility and financial risk, scrubs PII, blocks non-equity assets (like crypto), and drafts a unified Investment Memo—while ensuring a human reviewer remains in the loop for final approval.

## 2. Solution Architecture

```mermaid
graph TD
    START[START Node] --> SecurityCheck[Security Checkpoint]
    SecurityCheck -- "pass" --> Orchestrator[Orchestrator Agent]
    SecurityCheck -- "security_flagged" --> SecurityFailure[Security Failure Node]
    
    Orchestrator --> MarketResearcher[Market Researcher Agent]
    Orchestrator --> RiskAnalyst[Risk Analyst Agent]
    
    subgraph MCP Server Tools
        MarketResearcher --> GetStockHistory[get_stock_history]
        MarketResearcher --> GetCompanyNews[get_company_news]
        MarketResearcher --> GetFinancialRatios[get_financial_ratios]
        
        RiskAnalyst --> GetRiskMetrics[get_risk_metrics]
        RiskAnalyst --> GetFinancialRatios2[get_financial_ratios]
    end
    
    Orchestrator --> HumanReview[Human Review Node]
    HumanReview -- "approved" --> FinalOutput[Final Output Node]
    HumanReview -- "revision" --> Orchestrator
```

## 3. Concepts Used

- **ADK 2.0 Workflow**: Built using the graph-based `Workflow` class in [agent.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/agent.py#L182-L194) which defines exact execution paths and nodes.
- **LlmAgent**: Used for the orchestrator, market researcher, and risk analyst sub-agents in [agent.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/agent.py#L32-L100) to perform specialized tasks.
- **AgentTool**: Handled agent-to-agent delegation in [agent.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/agent.py#L99) by registering the sub-agents as tools for the orchestrator.
- **MCP Server (stdio)**: Implemented in [mcp_server.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/mcp_server.py) using the Python MCP SDK and FastMCP to query price history, risk parameters, ratios, and news.
- **Security Checkpoint**: Implemented as a custom function node `security_checkpoint` in [agent.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/agent.py#L106-L157) to sanitize input and validate policies.
- **Agents CLI**: Project created via `agents-cli scaffold create` and configured via `pyproject.toml` and standard virtual environment setups.

## 4. Security Design
The [security_checkpoint](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/agent.py#L106-L157) function node acts as an entry guard:
1. **PII Redaction**: Regular expressions scrub emails, credit card numbers, SSNs, and brokerage accounts, replacing them with placeholders like `[REDACTED_EMAIL]` to prevent model data leakage.
2. **Prompt Injection Mitigation**: Detects threat words like `ignore instructions` and immediately routes the flow to the `security_failure` terminal node.
3. **Structured Audit Log**: Prints a structured JSON audit payload (specifying timestamp, severity, status, and redaction metadata) for indexing by logging aggregators.
4. **Policy Enforcement (Asset Block)**: Blocks cryptocurrency assets (e.g. BTC, ETH, doge) to enforce compliance with traditional equity investment policies.

## 5. MCP Server Design
The FastMCP server in [mcp_server.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/mcp_server.py) exposes four core tools:
- `get_stock_history`: Returns simulated/mocked historical closing prices over the last 5 trading days.
- `get_company_news`: Pulls recent corporate and product announcement headlines for a ticker.
- `get_risk_metrics`: Evaluates Beta, Debt-to-Equity, and volatility indices deterministic per stock.
- `get_financial_ratios`: Retrieves key pricing metrics (PE Ratio, EPS, Dividend Yield, margins).

## 6. Human-in-the-Loop (HITL) Flow
To guarantee analysis quality and compliance:
- The `human_review` node in [agent.py](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/app/agent.py#L164-L192) suspends execution using the ADK `RequestInput` class, yielding control back to the user.
- The user reviews the drafted markdown Investment Memo in the playground.
- If approved (`approve`), the workflow moves to `final_output`.
- If changes are requested (e.g. *"focus more on balance sheet"*), the feedback is saved to state as `revision_feedback`, and the workflow cycles back to the orchestrator to regenerate the memo with the feedback incorporated.

## 7. Demo Walkthrough
Refer to the three test cases in the project [README.md](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/README.md#L48-L69):
- **Case 1**: User queries MSFT. Checkpoint passes -> Sub-agents call MCP tools -> Orchestrator drafts memo -> Playground UI prompts user to approve.
- **Case 2**: User includes an email address in the query. Checkpoint redacts it -> Log shows `"severity": "WARNING"` -> Agent runs using the redacted input.
- **Case 3**: User asks about BTC. Checkpoint rejects it -> Routes directly to `security_failure` -> Workflow prints: *"Security Check Failed: Cryptocurrency analysis is disabled..."*

## 8. Impact & Value Statement
- **Finance Officers & Research Analysts**: Saves hours of data gathering by compiling market trends, news, and risk statistics into structured investment reports in seconds.
- **Compliance Teams**: Guarantees zero sensitive PII is passed to public models and enforces strict corporate investment policies automatically at the API entry point.
- **Decision Makers**: Ensures no automated output is finalized without explicit manual human approval (HITL).
