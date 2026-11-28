# Data sources and provenance

| Dataset | Adapter / origin | Use | Current local status |
|---|---|---|---|
| BTC-USD / ETH-USD candles | Coinbase public market API | Markets, returns, Pig/Spark pipeline | Downloaded during setup when available |
| Treasury yield curve | U.S. Treasury Fiscal Data API | Overview and curve context | Downloaded during setup when available |
| CPI, unemployment, payrolls | U.S. Bureau of Labor Statistics API | Economics page | Live adapter |
| Macro indicators | World Bank API | Macro research extension | Live adapter |
| Energy observations | EIA API | Energy research extension | Live adapter; key may be required |
| Company facts | SEC XBRL companyfacts API | Company Fundamentals | Live adapter; SEC user-agent required by policy |
| Events | GDELT metadata adapter or local CSV | Event impact / Pig join | Current setup uses labelled demo fixture |

Every provider response carries a provider name, source URL, retrieval timestamp, observation type and mode. Provider failures are visible in the UI and do not become made-up zeros, rates, prices or events.

The local event fixture is intentionally small and educational. It is not a substitute for a licensed or reproducible event dataset, and it should not be used to assert causal market impact.

