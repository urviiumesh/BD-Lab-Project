from __future__ import annotations

import pandas as pd

from .metrics import annualized_volatility, max_drawdown, sharpe_ratio


def risk_table(returns: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name in returns.columns:
        series = returns[name].dropna()
        rows.append({"asset": name, "annualized_return": (1 + series).prod() ** (252 / len(series)) - 1 if len(series) else float("nan"), "annualized_volatility": annualized_volatility(series), "max_drawdown": max_drawdown(series), "sharpe": sharpe_ratio(series)})
    return pd.DataFrame(rows)
