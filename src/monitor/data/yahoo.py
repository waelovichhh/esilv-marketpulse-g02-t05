"""Yahoo Finance source, used by default."""

from datetime import date, timedelta

import pandas as pd
import yfinance as yf

from monitor.data.instruments import INSTRUMENTS
from monitor.data.source import SourceError, check_prices


class YahooSource:
    name = "Yahoo Finance"

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        symbol = INSTRUMENTS[ticker].yahoo
        try:
            # Yahoo excludes the end date. Prices are adjusted for splits and dividends.
            raw = yf.Ticker(symbol).history(
                start=start.isoformat(),
                end=(end + timedelta(days=1)).isoformat(),
                interval="1d",
                auto_adjust=True,
            )
        except Exception as exc:  # yfinance raises many different errors
            raise SourceError(f"Yahoo failed for {ticker}: {exc}") from exc

        if raw.empty:
            raise SourceError(f"Yahoo returned nothing for {ticker}")

        frame = raw.rename(columns={"Close": "close"})
        frame.index = pd.to_datetime([stamp.date() for stamp in frame.index])
        return check_prices(frame, ticker)
