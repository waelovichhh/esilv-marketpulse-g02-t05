import pytest

from analytics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)


def make_rows(closes, ticker="AAPL"):
    """Build rows dated 2026-01-01, 2026-01-02, ... from a list of closes."""
    return [
        {"date": f"2026-01-{day:02d}", "ticker": ticker, "close": close}
        for day, close in enumerate(closes, start=1)
    ]


def test_align_series_keeps_only_common_dates():
    instrument = make_rows([10.0, 11.0, 12.0])
    benchmark = make_rows([100.0, 101.0, 102.0], ticker="SP500")[1:]

    aligned_instrument, aligned_benchmark = align_series(instrument, benchmark)

    assert [row["date"] for row in aligned_instrument] == ["2026-01-02", "2026-01-03"]
    assert [row["date"] for row in aligned_benchmark] == ["2026-01-02", "2026-01-03"]


@pytest.mark.parametrize(
    ("closes", "expected"),
    [
        ([250.0, 266.2], 6.48),  # 266.2 / 250 - 1, calculated by hand
        ([200.0, 100.0], -50.0),
        ([100.0, 150.0, 100.0], 0.0),
    ],
)
def test_period_return_matches_known_values(closes, expected):
    assert calculate_period_return(make_rows(closes)) == pytest.approx(expected)


def test_base_100_with_a_single_row_is_100():
    result = calculate_base_100(make_rows([42.0]))

    assert [row["value"] for row in result] == [100.0]


def test_relative_performance_is_instrument_minus_benchmark():
    assert calculate_relative_performance(-3.96, -0.18) == pytest.approx(-3.78)
