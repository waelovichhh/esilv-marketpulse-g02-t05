from datetime import date

import pandas as pd
import pytest

from monitor.data.cache import DiskCache
from monitor.data.sample import SampleSource
from monitor.data.service import PriceService
from monitor.data.source import SourceError, check_prices

START, END = date(2026, 1, 1), date(2026, 1, 31)


class FakeSource:
    def __init__(self, name, works=True):
        self.name = name
        self.works = works
        self.calls = 0

    def history(self, ticker, start, end):
        self.calls += 1
        if not self.works:
            raise SourceError("down")
        index = pd.date_range("2026-01-01", periods=3, name="date")
        return pd.DataFrame({"close": [1.0, 2.0, 3.0]}, index=index)


def test_prices_are_fetched_once_then_read_from_the_cache(tmp_path):
    main = FakeSource("main")
    service = PriceService(main, FakeSource("backup"), DiskCache(tmp_path))

    first = service.load("AAPL", START, END)
    second = service.load("AAPL", START, END)

    assert main.calls == 1
    assert first.origin == second.origin == "main"
    assert second.frame["close"].tolist() == [1.0, 2.0, 3.0]


def test_old_cache_is_used_when_the_source_is_down(tmp_path):
    main = FakeSource("main")
    service = PriceService(main, FakeSource("backup"), DiskCache(tmp_path, max_age=-1))
    service.load("AAPL", START, END)
    main.works = False

    assert service.load("AAPL", START, END).origin == "main, old cache"


def test_fallback_is_used_when_there_is_no_cache(tmp_path):
    service = PriceService(
        FakeSource("main", works=False), FakeSource("backup"), DiskCache(tmp_path)
    )

    assert service.load("AAPL", START, END).origin == "backup"


def test_sample_source_only_knows_the_teaching_tickers():
    assert len(SampleSource().history("AAPL", START, END)) == 21
    with pytest.raises(SourceError):
        SampleSource().history("NVDA", START, END)


def test_empty_table_is_refused():
    with pytest.raises(SourceError):
        check_prices(pd.DataFrame(), "AAPL")
