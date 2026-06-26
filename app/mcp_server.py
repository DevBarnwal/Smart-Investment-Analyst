import json
import random
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Smart Investment Analyst Tools")

@mcp.tool()
def get_stock_history(ticker: str) -> str:
    """Fetch historical stock price and volume information for a given ticker for the last 5 trading days.

    Args:
        ticker: The stock ticker symbol (e.g., AAPL, GOOG, MSFT).
    """
    t = ticker.upper().strip()
    prices = {
        "AAPL": [180.50, 181.20, 179.80, 182.10, 183.40],
        "GOOG": [172.10, 173.50, 171.80, 174.20, 175.90],
        "MSFT": [415.20, 417.80, 414.50, 419.10, 421.30],
        "AMZN": [182.30, 184.10, 181.90, 185.50, 187.20],
        "TSLA": [175.40, 172.10, 169.80, 173.50, 178.60]
    }
    
    if t in prices:
        history = prices[t]
    else:
        # Generate stable mock history based on hash of ticker to avoid inconsistencies
        base = 50 + (hash(t) % 250)
        history = [round(base + (i * 0.5), 2) for i in range(5)]

    result = {
        "ticker": t,
        "history_5_days_close": history,
        "currency": "USD",
        "average_volume": "10.5M",
        "description": f"Historical close prices for {t} over the last 5 trading days."
    }
    return json.dumps(result, indent=2)


@mcp.tool()
def get_company_news(ticker: str) -> str:
    """Get the latest financial and corporate news headlines for a given ticker.

    Args:
        ticker: The stock ticker symbol (e.g., AAPL, GOOG).
    """
    t = ticker.upper().strip()
    news_db = {
        "AAPL": [
            "Apple announces new AI integration in next-gen iOS updates.",
            "Supply chain report indicates high demand for premium devices.",
            "Apple targets clean energy milestone for production partners."
        ],
        "GOOG": [
            "Google Cloud unveils custom silicon chips for enterprise AI workloads.",
            "Regulators inspect ad-tech marketplace competitive practices.",
            "Alphabet beats Q1 earnings expectations on strong cloud performance."
        ],
        "MSFT": [
            "Microsoft expands Copilot features to Microsoft 365 consumer plans.",
            "Azure continues double-digit growth driven by AI application hostings.",
            "Partnership with top security firms to combat ransomware attacks."
        ],
        "TSLA": [
            "Tesla delivers record number of electric vehicles in Q2.",
            "New factory expansion plans revealed for European market.",
            "Autonomous driving beta software receives high safety ratings."
        ]
    }

    articles = news_db.get(t, [
        f"{t} stock fluctuates as market analyzes macro trends.",
        f"Analysts adjust price target for {t} ahead of upcoming earnings report.",
        f"Sector-wide shift affects volume and trading sentiment for {t}."
    ])

    result = {
        "ticker": t,
        "recent_headlines": articles
    }
    return json.dumps(result, indent=2)


@mcp.tool()
def get_risk_metrics(ticker: str) -> str:
    """Evaluate financial and risk parameters including Beta, debt level, and volatility correlation for a stock.

    Args:
        ticker: The stock ticker symbol (e.g., AAPL, GOOG).
    """
    t = ticker.upper().strip()
    risk_db = {
        "AAPL": {"beta": 1.12, "debt_to_equity": 1.45, "volatility_rating": "Medium", "vix_correlation": 0.65},
        "GOOG": {"beta": 1.05, "debt_to_equity": 0.08, "volatility_rating": "Low-Medium", "vix_correlation": 0.58},
        "MSFT": {"beta": 0.89, "debt_to_equity": 0.24, "volatility_rating": "Low", "vix_correlation": 0.50},
        "TSLA": {"beta": 1.62, "debt_to_equity": 0.12, "volatility_rating": "High", "vix_correlation": 0.78}
    }

    if t in risk_db:
        metrics = risk_db[t]
    else:
        # Deterministic generation
        val = hash(t)
        metrics = {
            "beta": round(0.5 + (val % 13) * 0.1, 2),
            "debt_to_equity": round(0.1 + (val % 19) * 0.1, 2),
            "volatility_rating": "Medium" if (val % 2 == 0) else "High",
            "vix_correlation": round(0.4 + (val % 9) * 0.05, 2)
        }

    result = {
        "ticker": t,
        "risk_parameters": metrics,
        "analysis_notes": f"Beta of {metrics['beta']} indicates market sensitivity. Volatility index rating is {metrics['volatility_rating']}."
    }
    return json.dumps(result, indent=2)


@mcp.tool()
def get_financial_ratios(ticker: str) -> str:
    """Retrieve primary valuation ratios such as PE, EPS, Dividend Yield, and profit margins.

    Args:
        ticker: The stock ticker symbol (e.g., AAPL, GOOG).
    """
    t = ticker.upper().strip()
    ratios_db = {
        "AAPL": {"pe_ratio": 29.5, "dividend_yield": 0.52, "profit_margin_percent": 25.8, "eps": 6.16},
        "GOOG": {"pe_ratio": 26.2, "dividend_yield": 0.45, "profit_margin_percent": 24.3, "eps": 6.95},
        "MSFT": {"pe_ratio": 35.1, "dividend_yield": 0.71, "profit_margin_percent": 34.6, "eps": 11.60},
        "TSLA": {"pe_ratio": 58.4, "dividend_yield": 0.00, "profit_margin_percent": 11.2, "eps": 2.90}
    }

    if t in ratios_db:
        ratios = ratios_db[t]
    else:
        # Deterministic generation
        val = hash(t)
        ratios = {
            "pe_ratio": round(15.0 + (val % 35), 1),
            "dividend_yield": round((val % 4) * 0.8, 2),
            "profit_margin_percent": round(5.0 + (val % 30), 1),
            "eps": round(1.0 + (val % 10) * 1.5, 2)
        }

    result = {
        "ticker": t,
        "valuation_metrics": ratios
    }
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run()
