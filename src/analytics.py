"""Shared comparison logic for MarketPulse.

These functions only read canonical rows (date, ticker, close...).
They do not know where the data comes from.
"""


def index_by_date(prices):
    """Turn a list of rows into a dictionary: date -> row."""
    return {row["date"]: row for row in prices}


def align_series(instrument_prices, benchmark_prices):
    """Keep only the dates that exist in both series."""
    instrument_by_date = index_by_date(instrument_prices)
    benchmark_by_date = index_by_date(benchmark_prices)

    common_dates = sorted(set(instrument_by_date) & set(benchmark_by_date))

    aligned_instrument = [instrument_by_date[date] for date in common_dates]
    aligned_benchmark = [benchmark_by_date[date] for date in common_dates]

    return aligned_instrument, aligned_benchmark


def calculate_period_return(prices):
    """Return in %, between the first and the last close."""
    first_close = prices[0]["close"]
    last_close = prices[-1]["close"]

    return (last_close / first_close - 1) * 100


def calculate_relative_performance(instrument_return, benchmark_return):
    """Instrument return minus benchmark return, in percentage points."""
    return instrument_return - benchmark_return


def calculate_base_100(prices):
    """Rescale the closes so that the series starts at 100."""
    first_close = prices[0]["close"]
    result = []

    for row in prices:
        result.append(
            {
                "date": row["date"],
                "ticker": row["ticker"],
                "value": row["close"] / first_close * 100,
            }
        )

    return result
