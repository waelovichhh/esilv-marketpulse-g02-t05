"""The instruments shown in the dashboard and their name in each source."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    ticker: str
    name: str
    yahoo: str
    bloomberg: str


INSTRUMENTS = {
    item.ticker: item
    for item in (
        Instrument("AAPL", "Apple", "AAPL", "AAPL US Equity"),
        Instrument("SP500", "S&P 500", "^GSPC", "SPX Index"),
        Instrument("MSFT", "Microsoft", "MSFT", "MSFT US Equity"),
        Instrument("NVDA", "Nvidia", "NVDA", "NVDA US Equity"),
        Instrument("CAC40", "CAC 40", "^FCHI", "CAC Index"),
        Instrument("EURUSD", "EUR/USD", "EURUSD=X", "EUR Curncy"),
    )
}
