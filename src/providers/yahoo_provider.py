"""Yahoo Finance provider, through the yfinance package.

Everything specific to Yahoo stays in this file. The rest of MarketPulse
only receives canonical rows (date, ticker, open, high, low, close, volume).
"""

import yfinance as yf

# MarketPulse ticker -> symbol used by Yahoo
YAHOO_SYMBOLS = {
    "AAPL": "AAPL",
    "SP500": "^GSPC",
}

PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def fetch_yahoo_prices(symbol, canonical_ticker, period="1mo", interval="1d"):
    """Download prices from Yahoo and return them as canonical rows."""
    history = yf.Ticker(symbol).history(
        period=period,
        interval=interval,
        auto_adjust=False,
    )

    if history.empty:
        raise ValueError(f"No Yahoo Finance data returned for {symbol}")

    # A day without a complete price cannot be compared, so it is dropped.
    history = history.dropna(subset=PRICE_COLUMNS)

    rows = []

    for timestamp, row in history.iterrows():
        rows.append(
            {
                "date": timestamp.strftime("%Y-%m-%d"),
                "ticker": canonical_ticker,
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"]),
            }
        )

    return rows
