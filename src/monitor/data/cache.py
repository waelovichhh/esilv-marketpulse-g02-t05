"""Cache on disk: one CSV file per ticker."""

import time
from pathlib import Path

import pandas as pd


class DiskCache:
    def __init__(self, folder: Path, max_age: float = 900) -> None:
        self.folder = folder
        self.max_age = max_age  # seconds

    def _paths(self, ticker: str) -> tuple[Path, Path]:
        return self.folder / f"{ticker}.csv", self.folder / f"{ticker}.source"

    def load(self, ticker: str, allow_old: bool = False) -> tuple[pd.DataFrame, str] | None:
        """Return the prices and the name of their source, or None."""
        prices, source = self._paths(ticker)
        if not prices.exists() or not source.exists():
            return None

        age = time.time() - prices.stat().st_mtime
        if age > self.max_age and not allow_old:
            return None

        frame = pd.read_csv(prices, parse_dates=["date"]).set_index("date")
        return frame, source.read_text(encoding="utf-8")

    def save(self, ticker: str, frame: pd.DataFrame, source_name: str) -> None:
        """Write to a temporary file, then rename: never a half-written file."""
        self.folder.mkdir(parents=True, exist_ok=True)
        prices, source = self._paths(ticker)
        temporary = prices.with_suffix(".tmp")
        frame.to_csv(temporary)
        source.write_text(source_name, encoding="utf-8")
        temporary.replace(prices)
