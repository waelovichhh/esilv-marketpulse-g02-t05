import pandas as pd
import pytest

from monitor.analytics import risk


@pytest.fixture
def close():
    return pd.Series(
        [100.0, 120.0, 90.0, 150.0],
        index=pd.date_range("2026-01-01", periods=4),
    )


def test_daily_returns_known_values(close):
    assert risk.daily_returns(close).tolist() == pytest.approx([0.2, -0.25, 2 / 3])


def test_period_return_uses_first_and_last_close(close):
    assert risk.period_return(close) == pytest.approx(0.5)


def test_base_100_starts_at_100(close):
    assert risk.base_100(close).tolist() == pytest.approx([100, 120, 90, 150])


def test_drawdown_is_never_positive_and_finds_the_worst_fall(close):
    result = risk.drawdown(close)
    assert (result <= 0).all()
    assert result.min() == pytest.approx(-0.25)


def test_volatility_is_annualised():
    returns = pd.Series([0.01, -0.01, 0.01, -0.01])
    assert risk.annualised_vol(returns) == pytest.approx(returns.std() * 252**0.5)


@pytest.mark.parametrize("level", [0.95, 0.99])
def test_var_is_a_positive_loss(level):
    returns = pd.Series([-0.05, -0.02, 0.0, 0.01, 0.03])
    assert 0 < risk.var_hist(returns, level) <= 0.05


def test_sharpe_without_volatility_is_not_a_number():
    assert pd.isna(risk.sharpe(pd.Series([0.0, 0.0, 0.0])))
