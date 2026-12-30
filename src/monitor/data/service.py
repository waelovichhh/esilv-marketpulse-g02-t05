"""Get prices without ever crashing the dashboard.

Order: recent cache, main source, old cache, offline source.
"""

import logging
from dataclasses import dataclass
from datetime import date

import pandas as pd

from monitor.data.cache import DiskCache
from monitor.data.source import PriceSource, SourceError

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Prices:
    frame: pd.DataFrame
    origin: str


class PriceService:
    def __init__(self, main: PriceSource, fallback: PriceSource, cache: DiskCache) -> None:
        self.main = main
        self.fallback = fallback
        self.cache = cache

    def load(self, ticker: str, start: date, end: date) -> Prices:
        recent = self.cache.load(ticker)
        if recent is not None:
            return Prices(*recent)

        try:
            frame = self.main.history(ticker, start, end)
            self.cache.save(ticker, frame, self.main.name)
            return Prices(frame, self.main.name)
        except SourceError as exc:
            log.warning("main source failed for %s: %s", ticker, exc)

        old = self.cache.load(ticker, allow_old=True)
        if old is not None:
            frame, name = old
            return Prices(frame, f"{name}, old cache")

        return Prices(self.fallback.history(ticker, start, end), self.fallback.name)
