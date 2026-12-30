"""Bloomberg provider, in APPROVED_SAMPLE mode.

The prices come from the teaching file given by the instructor, not from a
live Bloomberg session. The mapping is documented in
docs/BLOOMBERG_FIELD_MAPPING.md.
"""

import json
from pathlib import Path

ACCESS_MODE = "APPROVED_SAMPLE"
REFERENCE_SAMPLE = Path("data/sample/bloomberg_reference_sample.json")

# MarketPulse ticker -> identifier used by Bloomberg
BLOOMBERG_IDENTIFIERS = {
    "AAPL": "AAPL US Equity",
    "SP500": "SPX Index",
}


def load_reference_sample(path=REFERENCE_SAMPLE):
    """Read the whole teaching file."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def find_series(payload, identifier):
    """Find one series in the file from its Bloomberg identifier."""
    for series in payload["series"]:
        if series["provider_identifier"] == identifier:
            return series

    raise ValueError(f"Bloomberg series not found: {identifier}")


def normalize_series(series):
    """Rename the teaching keys to the MarketPulse canonical fields."""
    rows = []

    for observation in series["observations"]:
        rows.append(
            {
                "date": observation["observation_date"],
                "ticker": series["canonical_ticker"],
                "open": float(observation["open_value"]),
                "high": float(observation["high_value"]),
                "low": float(observation["low_value"]),
                "close": float(observation["close_value"]),
                "volume": int(observation["volume_value"]),
            }
        )

    return rows


def fetch_bloomberg_prices(identifier):
    """Return the canonical rows of one Bloomberg identifier."""
    payload = load_reference_sample()
    return normalize_series(find_series(payload, identifier))
