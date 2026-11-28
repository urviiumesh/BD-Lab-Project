# Financial methods

- Simple return: `P_t / P_(t-1) - 1`.
- Cumulative return: product of `(1 + r_t)` minus one.
- Annualized return: cumulative growth raised to `periods_per_year / observations` minus one.
- Annualized volatility: sample standard deviation times square root of periods per year.
- Maximum drawdown: minimum of `price / running_peak - 1`.
- Sharpe: annualized excess mean return divided by annualized volatility, using a configurable 4% annual risk-free assumption in the UI.
- Correlation and regression are exploratory sample statistics with pairwise missing rows removed.
- Portfolio returns are weighted sums of component periodic returns; weights are normalized to their sum.
- Event windows use the last available observation on or before the reference date as the baseline.

These are descriptive calculations. They do not constitute investment advice or a causal identification strategy.
