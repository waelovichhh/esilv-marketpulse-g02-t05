"""Returns and risk, from daily closes.

Returns are decimals (0.01 = 1%). A year has 252 trading days.
"""

import pandas as pd

TRADING_DAYS = 252


def daily_returns(close: pd.Series) -> pd.Series:
    """Simple daily returns."""
    return close.pct_change().dropna()


def period_return(close: pd.Series) -> float:
    """Return between the first and the last close."""
    return float(close.iloc[-1] / close.iloc[0] - 1)


def base_100(close: pd.Series) -> pd.Series:
    """Rescale the closes so that the series starts at 100."""
    return close / close.iloc[0] * 100


def annualised_vol(returns: pd.Series) -> float:
    """Standard deviation of daily returns, over one year."""
    return float(returns.std() * TRADING_DAYS**0.5)


def rolling_vol(returns: pd.Series, window: int = 21) -> pd.Series:
    """Annualised volatility over a moving window (21 days = one month)."""
    return (returns.rolling(window).std() * TRADING_DAYS**0.5).dropna()


def drawdown(close: pd.Series) -> pd.Series:
    """Distance to the highest close so far: 0 at a new high, else negative."""
    return close / close.cummax() - 1


def var_hist(returns: pd.Series, level: float = 0.99) -> float:
    """One-day historical VaR, given as a positive loss."""
    return float(-returns.quantile(1 - level))


def sharpe(returns: pd.Series, risk_free: float = 0.0) -> float:
    """Annualised return above the risk-free rate, per unit of volatility."""
    excess = returns - risk_free / TRADING_DAYS
    deviation = excess.std()
    if not deviation > 0:
        return float("nan")
    return float(excess.mean() / deviation * TRADING_DAYS**0.5)
