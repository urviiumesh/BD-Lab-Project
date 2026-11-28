"""Small, defensive financial analytics used by the FinScope UI."""
from __future__ import annotations

import math
import numpy as np
import pandas as pd


def simple_returns(prices: pd.Series) -> pd.Series:
    prices = pd.to_numeric(prices, errors="coerce").replace([np.inf, -np.inf], np.nan)
    return prices.pct_change().replace([np.inf, -np.inf], np.nan).dropna()


def cumulative_returns(returns: pd.Series) -> pd.Series:
    return (1 + pd.to_numeric(returns, errors="coerce").fillna(0)).cumprod() - 1


def annualized_return(returns: pd.Series, periods_per_year: int = 252) -> float:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    if len(r) == 0 or (1 + r).prod() <= 0:
        return float("nan")
    return float((1 + r).prod() ** (periods_per_year / len(r)) - 1)


def annualized_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    return float(r.std(ddof=1) * math.sqrt(periods_per_year)) if len(r) > 1 else float("nan")


def max_drawdown(prices: pd.Series) -> float:
    p = pd.to_numeric(prices, errors="coerce").dropna()
    if p.empty:
        return float("nan")
    drawdown = p / p.cummax() - 1
    return float(drawdown.min())


def sharpe_ratio(returns: pd.Series, risk_free_annual: float = 0.04, periods_per_year: int = 252) -> float:
    r = pd.to_numeric(returns, errors="coerce").dropna()
    if len(r) < 2 or r.std(ddof=1) == 0:
        return float("nan")
    rf_period = (1 + risk_free_annual) ** (1 / periods_per_year) - 1
    return float((r.mean() - rf_period) / r.std(ddof=1) * math.sqrt(periods_per_year))


def portfolio_returns(price_frame: pd.DataFrame, weights: dict[str, float]) -> pd.Series:
    frame = price_frame[list(weights)].pct_change().dropna(how="all").fillna(0)
    w = pd.Series(weights, dtype=float)
    w = w / w.sum() if w.sum() else w
    return frame.mul(w, axis=1).sum(axis=1)


def correlation(a: pd.Series, b: pd.Series) -> float:
    joined = pd.concat([a, b], axis=1).dropna()
    if len(joined) < 3 or joined.iloc[:, 0].nunique() < 2 or joined.iloc[:, 1].nunique() < 2:
        return float("nan")
    return float(joined.iloc[:, 0].corr(joined.iloc[:, 1]))


def linear_regression(y: pd.Series, x: pd.Series) -> dict:
    joined = pd.concat([x.rename("x"), y.rename("y")], axis=1).dropna()
    if len(joined) < 8 or joined.x.nunique() < 2:
        return {"n": len(joined), "slope": float("nan"), "intercept": float("nan"), "r2": float("nan"), "corr": float("nan")}
    slope, intercept = np.polyfit(joined.x.to_numpy(), joined.y.to_numpy(), 1)
    pred = slope * joined.x + intercept
    ss_res = ((joined.y - pred) ** 2).sum()
    ss_tot = ((joined.y - joined.y.mean()) ** 2).sum()
    return {"n": len(joined), "slope": float(slope), "intercept": float(intercept), "r2": float(1 - ss_res / ss_tot) if ss_tot else float("nan"), "corr": float(joined.x.corr(joined.y))}


def relative_performance(price_frame: pd.DataFrame, asset: str, benchmark: str) -> dict:
    """Compare two assets in return space, including the direction of outperformance."""
    prices = price_frame[[asset, benchmark]].dropna()
    returns = prices.pct_change().dropna()
    if returns.empty:
        return {"n": 0, "asset_return": float("nan"), "benchmark_return": float("nan"), "relative_return": float("nan"), "positive_day_share": float("nan"), "relative_series": pd.Series(dtype=float)}
    asset_total = float((1 + returns[asset]).prod() - 1)
    benchmark_total = float((1 + returns[benchmark]).prod() - 1)
    relative = returns[asset] - returns[benchmark]
    return {"n": len(returns), "asset_return": asset_total, "benchmark_return": benchmark_total, "relative_return": asset_total - benchmark_total, "positive_day_share": float((relative > 0).mean()), "relative_series": relative}


def event_window(prices: pd.Series, event_date: str, before: int = 20, after: int = 20) -> pd.DataFrame:
    p = pd.to_numeric(prices, errors="coerce").dropna().sort_index()
    event = pd.Timestamp(event_date)
    before_idx = p.index[p.index <= event]
    after_idx = p.index[p.index >= event]
    if len(before_idx) == 0 or len(after_idx) == 0:
        return pd.DataFrame(columns=["day", "price", "return", "normalised"])
    base_i = before_idx[-1]
    window = p.loc[base_i:].iloc[:after + 1].copy()
    if len(before_idx) > before:
        pre = p.loc[before_idx[-before - 1:base_i]].copy()
        window = pd.concat([pre, window.iloc[1:]])
    return pd.DataFrame({"day": range(-len(window.loc[:base_i]) + 1, len(window) - len(window.loc[:base_i]) + 1), "price": window.values, "return": simple_returns(window).reindex(window.index).fillna(0).values, "normalised": window / window.loc[base_i] - 1})
