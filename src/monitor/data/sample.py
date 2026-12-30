"""Offline source: the teaching CSV, only for AAPL and SP500."""

from datetime import date
from pathlib import Path

import pandas as pd

from monitor.data.source import SourceError, check_prices

SAMPLE_FILE = Path(__file__).resolve().parents[3] / "data" / "sample" / "prices.csv"


class SampleSource:
    name = "Teaching sample (offline)"

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        prices = pd.read_csv(SAMPLE_FILE, parse_dates=["date"])
        frame = prices[prices["ticker"] == ticker].set_index("date")
        if frame.empty:
            raise SourceError(f"{ticker} is not in the teaching sample")
        return check_prices(frame, ticker)
