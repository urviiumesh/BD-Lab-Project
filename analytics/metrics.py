from __future__ import annotations

import math
import numpy as np
import pandas as pd


def simple_returns(prices: pd.Series) -> pd.Series:
    values = pd.to_numeric(prices, errors="coerce")
    return values.pct_change().replace([np.inf, -np.inf], np.nan).dropna()


def cumulative_returns(returns: pd.Series) -> pd.Series:
    values = pd.to_numeric(returns, errors="coerce").dropna()
    return (1.0 + values).cumprod() - 1.0


def annualized_return(returns: pd.Series, periods_per_year: int = 252) -> float:
    values = pd.to_numeric(returns, errors="coerce").dropna()
    if values.empty or (1 + values <= 0).any():
        return float("nan")
    return float((1 + values).prod() ** (periods_per_year / len(values)) - 1)


def annualized_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    values = pd.to_numeric(returns, errors="coerce").dropna()
    return float(values.std(ddof=1) * math.sqrt(periods_per_year)) if len(values) > 1 else float("nan")


def max_drawdown(returns: pd.Series) -> float:
    curve = 1 + cumulative_returns(returns)
    if curve.empty:
        return float("nan")
    return float((curve / curve.cummax() - 1).min())


def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252) -> float:
    values = pd.to_numeric(returns, errors="coerce").dropna()
    if len(values) < 2:
        return float("nan")
    periodic_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess = values - periodic_rf
    return float(excess.mean() / excess.std(ddof=1) * math.sqrt(periods_per_year)) if excess.std(ddof=1) else float("nan")


def inflation_adjusted_returns(nominal: pd.Series, inflation: pd.Series) -> pd.Series:
    aligned = pd.concat([nominal, inflation], axis=1).dropna()
    if aligned.empty:
        return pd.Series(dtype=float)
    return (1 + aligned.iloc[:, 0]) / (1 + aligned.iloc[:, 1]) - 1


def correlation(left: pd.Series, right: pd.Series, method: str = "pearson") -> float:
    aligned = pd.concat([left, right], axis=1).dropna()
    if len(aligned) < 2 or aligned.iloc[:, 0].nunique() < 2 or aligned.iloc[:, 1].nunique() < 2:
        return float("nan")
    return float(aligned.iloc[:, 0].corr(aligned.iloc[:, 1], method=method))


def portfolio_returns(returns: pd.DataFrame, weights: dict[str, float], rebalance: str = "daily") -> pd.Series:
    frame = returns[list(weights)].copy().sort_index().fillna(0.0)
    weight = pd.Series(weights, dtype=float)
    if weight.sum() == 0:
        raise ValueError("portfolio weights must not sum to zero")
    weight = weight / weight.sum()
    result = frame.mul(weight, axis=1).sum(axis=1)
    if rebalance not in {"daily", "buy_and_hold"}:
        raise ValueError("rebalance must be daily or buy_and_hold")
    if rebalance == "buy_and_hold":
        growth = (1 + frame).cumprod()
        total = growth.iloc[0].dot(weight)
        result = growth.dot(weight).pct_change().fillna(growth.iloc[0].dot(weight) - 1)
    return result


def discount_cash_flow(cash_flows: list[float], discount_rate: float, terminal_value: float = 0.0) -> float:
    if discount_rate <= -1:
        raise ValueError("discount_rate must be greater than -100%")
    return float(sum(cf / ((1 + discount_rate) ** (i + 1)) for i, cf in enumerate(cash_flows)) + terminal_value / ((1 + discount_rate) ** len(cash_flows)))
