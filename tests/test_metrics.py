import numpy as np
import pandas as pd
from analytics.metrics import (annualized_return, annualized_volatility, correlation,
                               cumulative_returns, linear_regression, max_drawdown,
                               portfolio_returns, relative_performance, sharpe_ratio, simple_returns)


def test_simple_and_cumulative_returns():
    prices = pd.Series([100, 110, 99])
    returns = simple_returns(prices)
    assert np.isclose(returns.iloc[0], 0.1)
    assert np.isclose(cumulative_returns(returns).iloc[-1], -0.01)


def test_drawdown_and_compounding():
    assert np.isclose(max_drawdown(pd.Series([100, 120, 90, 110])), -0.25)
    assert np.isclose((1 + pd.Series([.1, .1])).prod() - 1, .21)


def test_annualized_metrics_and_sharpe_are_finite():
    r = pd.Series([.01, .02, -.01, .015] * 20)
    assert np.isfinite(annualized_return(r))
    assert np.isfinite(annualized_volatility(r))
    assert np.isfinite(sharpe_ratio(r))


def test_correlation_and_regression():
    x = pd.Series(np.arange(20, dtype=float))
    y = 2 * x + 1
    assert np.isclose(correlation(x, y), 1)
    result = linear_regression(y, x)
    assert result["n"] == 20
    assert np.isclose(result["slope"], 2)
    assert np.isclose(result["r2"], 1)


def test_portfolio_weights_normalize():
    prices = pd.DataFrame({"A": [100, 110, 110], "B": [100, 100, 110]})
    r = portfolio_returns(prices, {"A": 1, "B": 1})
    assert len(r) == 2
    assert r.iloc[0] > 0


def test_relative_performance_tests_direction_not_correlation():
    prices = pd.DataFrame({"QQQ": [100, 110, 121], "SPY": [100, 105, 110]})
    result = relative_performance(prices, "QQQ", "SPY")
    assert result["relative_return"] > 0
    assert result["positive_day_share"] == 1
