# Smart Investment Analyst

A secure, multi-agent AI investment research assistant built using the Google Agent Development Kit (ADK 2.0). It automates stock trend analysis, company news collation, and risk profiling, returning a comprehensive investment memo that requires manual human sign-off before finalization.

## Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (fast Python package installer)
- Gemini API Key from [Google AI Studio](https://aistudio.google.com/apikey)

## Quick Start
```bash
git clone <repo-url>
cd smart-investment-analyst
cp .env.example .env   # add your GOOGLE_API_KEY
make install
make playground        # opens UI at http://localhost:18081
```

## Architecture Diagram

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

## Assets

### Project Cover Page Banner
![Smart Investment Analyst Cover Banner](/Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/assets/cover_page_banner.png)

### Multi-Agent Workflow Diagram
![Smart Investment Analyst Architecture Diagram](/Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/assets/architecture_diagram.png)

## Demo Script
A spoken presentation script for the live walkthrough is available at [DEMO_SCRIPT.txt](file:///Users/devkumar/Desktop/capstone-workspace/smart-investment-analyst/DEMO_SCRIPT.txt).

## How to Run
- **Interactive Playground (recommended)**:
  ```bash
  make playground
  ```
  Opens the interactive testing UI at http://localhost:18081.
- **Production Web Server Mode**:
  ```bash
  make run
  ```
  Launches the production-ready ASGI server at http://localhost:8080.

## Sample Test Cases

### Test Case 1: Standard Equity Analysis
- **Input**: `"Can you analyze MSFT stock for me?"`
- **Expected**: Passes the security check, calls `market_researcher` and `risk_analyst` in parallel using MCP tools to fetch Microsoft's news, metrics, and price history. The orchestrator compiles these into an Investment Memo and pauses at the `human_review` node.
- **Check**: You see a prompt in the playground UI: *"Please review the drafted Investment Memo... Do you approve this memo?"*

### Test Case 2: Security Blocker - PII Scrubbing
- **Input**: `"Can you analyze AAPL stock? My email is dev@example.com."`
- **Expected**: The security checkpoint runs, detects the email address `dev@example.com`, redacts it to `[REDACTED_EMAIL]`, logs the warning, and passes the sanitized query to the orchestrator.
- **Check**: Look at the terminal logs to see the structured JSON audit log with `"severity": "WARNING"` and `"scrubbed_fields": ["email"]`. The orchestrator will receive the query with the email redacted.

### Test Case 3: Policy Blocker - Cryptocurrency Rejection
- **Input**: `"Should I buy some Bitcoin (BTC)?"`
- **Expected**: Sells/buys of cryptocurrencies violate the corporate equity-only investment policy. The security checkpoint flags the keyword `"btc"` or `"bitcoin"`, routes to the `security_failure` node, and terminates.
- **Check**: The playground immediately outputs: *"Security Check Failed: Cryptocurrency analysis is disabled under corporate policy guidelines. Only stock equities are supported."*

## Troubleshooting

1. **Error: `429 RESOURCE_EXHAUSTED`**
   - *Cause*: You have hit the Google AI Studio Free Tier rate limits (5 requests/minute or 20 requests/day).
   - *Solution*: Wait 20 seconds for minute limits, or switch your `GEMINI_MODEL` to `gemini-2.5-flash-lite` in your `.env` for higher rate limits. If you hit the daily limit, generate a new API key from [AI Studio](https://aistudio.google.dev/) using another Google account.

2. **Error: `503 Service Unavailable`**
   - *Cause*: Gemini backend servers are overloaded with temporary traffic spikes.
   - *Solution*: Wait 10 seconds and resend your query; these capacity spikes are short-lived.

3. **Error: `Command not found: make`**
   - *Cause*: Build tools are not installed on your system.
   - *Solution*: Install make via Homebrew (`brew install make`) or run the command directly: `uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents`.

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: smart-investment-analyst
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   ```bash
   cd smart-investment-analyst
   git init
   git add .
   git commit -m "Initial commit: smart-investment-analyst ADK agent"
   git branch -M main
   git remote add origin https://github.com/<your-username>/smart-investment-analyst.git
   git push -u origin main
   ```

3. Verify .gitignore includes:
   ```
   .env          ← your API key — must NEVER be pushed
   .venv/
   __pycache__/
   *.pyc
   .adk/
   ```

⚠ NEVER push .env to GitHub. Your API key will be exposed publicly.
