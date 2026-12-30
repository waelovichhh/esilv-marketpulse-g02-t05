import csv
import json
import os
import sys
from pathlib import Path

from analytics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)
from providers.bloomberg_provider import (
    ACCESS_MODE,
    BLOOMBERG_IDENTIFIERS,
    fetch_bloomberg_prices,
)
from providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices

DATA_DIR = Path("data/sample")

# These starter values mirror config/settings.yml.
# settings.yml is a human-readable configuration contract in the CORE.
# Parsing YAML is optional and is not required by the 18-hour lab sequence.
LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"

# Used when no provider is given: python src/main.py [yahoo | bloomberg | csv]
DEFAULT_PROVIDER = "yahoo"
PROVIDER_LABELS = {
    "yahoo": "Yahoo Finance via yfinance",
    "bloomberg": f"Bloomberg stage - {ACCESS_MODE}",
    "csv": "CSV",
}


def load_instruments():
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
        return json.load(file)


def load_prices():
    with open(DATA_DIR / "prices.csv", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def normalize_price_row(row):
    return {
        "date": row["date"],
        "ticker": row["ticker"],
        "open": float(row["open"]),
        "high": float(row["high"]),
        "low": float(row["low"]),
        "close": float(row["close"]),
        "volume": int(row["volume"]),
    }


def filter_prices(prices, ticker):
    return [row for row in prices if row["ticker"] == ticker]


def load_series(provider, ticker):
    """Get the canonical rows of one ticker from the chosen provider."""
    if provider == "yahoo":
        return fetch_yahoo_prices(YAHOO_SYMBOLS[ticker], ticker)

    if provider == "bloomberg":
        return fetch_bloomberg_prices(BLOOMBERG_IDENTIFIERS[ticker])

    if provider == "csv":
        prices = [normalize_price_row(row) for row in load_prices()]
        return filter_prices(prices, ticker)

    raise ValueError(f"Unknown provider: {provider}")


def build_market_snapshot(provider=DEFAULT_PROVIDER):
    """Compute once the result shown by the terminal and the dashboard."""
    instruments = load_instruments()
    instrument = instruments["instrument"]
    benchmark = instruments["benchmark"]

    instrument_prices, benchmark_prices = align_series(
        load_series(provider, instrument["ticker"]),
        load_series(provider, benchmark["ticker"]),
    )

    instrument_return = calculate_period_return(instrument_prices)
    benchmark_return = calculate_period_return(benchmark_prices)

    return {
        "provider": PROVIDER_LABELS[provider],
        "lookback": LOOKBACK_LABEL,
        "interval": INTERVAL_LABEL,
        "instrument": {
            "ticker": instrument["ticker"],
            "name": instrument["name"],
        },
        "benchmark": {
            "ticker": benchmark["ticker"],
            "name": benchmark["name"],
        },
        "instrument_return": instrument_return,
        "benchmark_return": benchmark_return,
        "relative_performance": calculate_relative_performance(
            instrument_return,
            benchmark_return,
        ),
        "instrument_base_100": calculate_base_100(instrument_prices),
        "benchmark_base_100": calculate_base_100(benchmark_prices),
    }


def print_market_snapshot(snapshot):
    """Show the snapshot in the terminal, without any new calculation."""
    instrument = snapshot["instrument"]
    benchmark = snapshot["benchmark"]
    first_row = snapshot["instrument_base_100"][0]
    last_row = snapshot["instrument_base_100"][-1]

    print("=== MarketPulse ===")
    print()
    print("Provider")
    print(snapshot["provider"])
    print()
    print("Market configuration")
    print(f"Instrument : {instrument['ticker']} - {instrument['name']}")
    print(f"Benchmark  : {benchmark['ticker']} - {benchmark['name']}")
    print(f"Period     : {snapshot['lookback']}")
    print(f"Interval   : {snapshot['interval']}")
    print(f"First date : {first_row['date']}")
    print(f"Last date  : {last_row['date']}")
    print()
    print("Performance")
    print(f"Instrument return    : {snapshot['instrument_return']:+.2f}%")
    print(f"Benchmark return     : {snapshot['benchmark_return']:+.2f}%")
    print(
        f"{instrument['ticker']} vs {benchmark['ticker']}        : "
        f"{snapshot['relative_performance']:+.2f} percentage points"
    )
    print()
    print("Base 100")
    for series in (snapshot["instrument_base_100"], snapshot["benchmark_base_100"]):
        ticker = series[0]["ticker"]
        print(f"{ticker:<5} : {series[0]['value']:.2f} -> {series[-1]['value']:.2f}")


def main():
    provider = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PROVIDER
    snapshot = build_market_snapshot(provider)
    print_market_snapshot(snapshot)


if __name__ == "__main__":
    main()
