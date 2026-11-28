# Data sources

| Source | Use | Mode | Notes |
|---|---|---|---|
| Stooq daily CSV | ETF OHLCV history | delayed/historical | No credential; availability can change |
| Coinbase Exchange candles | BTC-USD daily candles | public endpoint | No credential; bounded response |
| BLS Public API | CPI-U and unemployment series | public endpoint | Monthly observations and revision caveat |
| U.S. Treasury CSV | Daily Treasury yield curve | public endpoint | Latest available curve is labelled |

The UI exposes retrieval metadata and does not present the deterministic fixture as market evidence.
