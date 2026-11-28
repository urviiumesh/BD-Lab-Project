import numpy as np
import pandas as pd

from analytics.metrics import (
    annualized_return,
    annualized_volatility,
    cumulative_returns,
    discount_cash_flow,
    inflation_adjusted_returns,
    max_drawdown,
    portfolio_returns,
    sharpe_ratio,
    simple_returns,
)


def test_simple_and_cumulative_returns():
    prices = pd.Series([100.0, 110.0, 99.0])
    returns = simple_returns(prices)
    assert np.allclose(returns.to_numpy(), [0.10, -0.10])
    assert np.isclose(cumulative_returns(returns).iloc[-1], -0.01)


def test_risk_metrics_and_compounding():
    returns = pd.Series([0.01, 0.01, -0.01])
    assert annualized_return(returns, 3) > 0
    assert annualized_volatility(returns, 3) > 0
    assert max_drawdown(returns) < 0
    assert np.isfinite(sharpe_ratio(returns, periods_per_year=3))


def test_inflation_portfolio_and_dcf():
    nominal = pd.Series([0.10, 0.00])
    inflation = pd.Series([0.05, 0.02])
    assert np.isclose(inflation_adjusted_returns(nominal, inflation).iloc[0], (1.10 / 1.05) - 1)
    returns = pd.DataFrame({"a": [0.1, 0.0], "b": [0.0, 0.1]})
    portfolio = portfolio_returns(returns, {"a": 0.5, "b": 0.5})
    assert np.allclose(portfolio.to_numpy(), [0.05, 0.05])
    assert np.isclose(discount_cash_flow([100, 100], 0.1), 173.55371900826447)
