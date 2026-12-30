import pytest

from providers.bloomberg_provider import find_series, normalize_series


@pytest.fixture
def payload():
    observation = {
        "observation_date": "2026-09-01",
        "open_value": 6592,
        "high_value": 6615,
        "low_value": 6580,
        "close_value": 6600,
        "volume_value": 0,
    }
    return {
        "series": [
            {
                "provider_identifier": "SPX Index",
                "canonical_ticker": "SP500",
                "observations": [observation],
            }
        ]
    }


def test_series_is_renamed_to_the_marketpulse_format(payload):
    rows = normalize_series(find_series(payload, "SPX Index"))

    assert rows == [
        {
            "date": "2026-09-01",
            "ticker": "SP500",
            "open": 6592.0,
            "high": 6615.0,
            "low": 6580.0,
            "close": 6600.0,
            "volume": 0,
        }
    ]


def test_unknown_identifier_raises_an_error(payload):
    with pytest.raises(ValueError):
        find_series(payload, "MSFT US Equity")
