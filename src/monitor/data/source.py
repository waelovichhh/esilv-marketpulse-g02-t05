"""The single interface that every price source follows."""

from datetime import date
from typing import Protocol

import pandas as pd


class SourceError(Exception):
    """A source could not give prices."""


class PriceSource(Protocol):
    name: str

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        """Daily prices: a DatetimeIndex and one "close" column."""
        ...


def check_prices(frame: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Clean a price table at the edge of the application."""
    if frame.empty or "close" not in frame:
        raise SourceError(f"no price for {ticker}")

    frame = frame[["close"]].astype(float).dropna().sort_index()
    frame = frame[~frame.index.duplicated(keep="last")]
    frame.index.name = "date"

    if frame.empty:
        raise SourceError(f"no valid price for {ticker}")

    return frame
