import asyncio
import json
import os
import yfinance as yf
from agents import Agent, Runner


def fetch_stock_snapshot(symbol: str) -> dict:
    ticker_obj = yf.Ticker(symbol)
    snapshot = dict(getattr(ticker_obj, "fast_info", {}) or {})
    return {"symbol": symbol, **snapshot}


async def run_assistant() -> None:
    try:
        with open("config.json", "r", encoding="utf-8") as cfg_file:
            config = json.load(cfg_file)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error reading config.json: {exc}")
        return

    os.environ["OPENAI_API_KEY"] = config.get("OPENAI_API_KEY", "")

    symbol = input("Ticker (GOOGL / AMZN / META): ").strip().upper()
    if not symbol:
        print("No ticker entered. Aborting.")
        return

    stock_data = fetch_stock_snapshot(symbol)

    equities_bot = Agent(
        name="EquityHelper",
        instructions=(
            "You are a market assistant.\n"
            "- Use only the provided JSON snapshot.\n"
            "- Give 3–5 concise points: current price & daily move, "
            "52-week high/low, market cap, and momentum in plain English.\n"
            "- End with: 'Not financial advice'."
        ),
        model="gpt-4.1-mini",
    )

    query = f"SNAPSHOT:\n{json.dumps(stock_data, ensure_ascii=False)}"
    response = await Runner.run(equities_bot, query)

    print("\n=== Assistant Response ===")
    print(response.final_output)


if __name__ == "__main__":
    asyncio.run(run_assistant())
