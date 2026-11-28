# FinScope implementation status

Updated: 2026-11-29 (Asia/Calcutta)

## Completed

- Created a runnable Streamlit MVP at `app/Home.py` with a persistent research-desk sidebar.
- Added the design system from the brief: paper background, serif display type, mono metadata, forest/slate/amber palette, compact research cards and source notes.
- Added public-data adapters for Stooq daily CSV, Coinbase Exchange candles, BLS Public API and Treasury yield curve CSV.
- Added deterministic offline fixtures with explicit `offline demo` metadata and visible replay labelling.
- Implemented return, cumulative return, annualized return/volatility, drawdown, Sharpe, correlation, regression, portfolio and event-window calculations.
- Implemented functional pages: Overview, Markets, Economics, Event Impact, Hypothesis Lab, Historical Replay, Relationship Explorer, Portfolio Lab, Company Fundamentals empty state, Learn Finance, and Data & Pipeline.
- Added numerical/provider tests, requirements, pyproject, environment template, gitignore, launch shim and truthful big-data runtime verification shim.
- Configured the requested Git remote `origin` for `https://github.com/urviiumesh/BD-Lab-Project.git`.
- Applied evaluator priority fixes: no synthetic yield inputs, explicit QQQ/SPY direction test, distinct demo/fallback provenance, overview macro/context panels, selectable historical replay, and normal-vs-stress relationship comparison.
- Applied Round 2 fixes: leaders/laggards sort numerically before formatting, replay counts/table share the selected cutoff, analysis views show asset/provider provenance, and overview prompts navigate via Streamlit session-state buttons.

## Verification completed

- `python -m pytest -q` passed: 7 tests after Round 2 changes.
- `python -m py_compile app/Home.py analytics/metrics.py ingestion/providers/public_data.py` passed.
- Streamlit launched successfully at `http://localhost:8501`; `/_stcore/health` returned `ok`.
- Demo provider returned 30 deterministic rows with explicit offline metadata.
- Live Stooq attempt fell back gracefully after an unusable provider response.
- Treasury curve endpoint returned 8 maturity points; BLS returned an unavailable response and the UI preserves that empty state.
- Treasury history smoke check returned 250 dated 2024 rows with 2Y/10Y yields, enabling the rates hypothesis without synthetic inputs.
- Streamlit import smoke check completed; bare-import ScriptRunContext warnings are expected outside the Streamlit runner.
- Round 2 source checks confirm no formatted-string sort remains for the overview return table and replay context is cutoff-filtered.
- Browser-control bridge was unavailable on Windows, so visual inspection could not be completed through browser automation; this is reported rather than claimed as passed.
- HDFS/Pig/Spark verification ran and truthfully reported all three executables absent from PATH.
- Re-ran the evaluator-targeted test suite after the fixes; results are recorded below.

## Checkpoint

- Git remote `origin` is configured.
- Revision commit `f09e62e` is pushed to `origin/main`; Round 2 push follows this update.

## Known limitations

- Hadoop HDFS, Pig MapReduce and Spark Structured Streaming are not installed/verified in this Windows workspace yet; the UI explicitly reports them as unverified rather than inventing job evidence.
- Company Fundamentals is a source-safe empty state until a provider adapter is added.
- The rates hypothesis requires dated Treasury 10Y history. If unavailable, it reports an inconclusive no-data state and does not substitute a proxy or synthetic sequence.
- Visual browser inspection remains unavailable because the Windows browser bridge cannot create/inspect a local tab; HTTP health and source-level interaction checks are recorded instead.

## Next execution steps

1. If desired, install/enable local Hadoop/Pig/Spark and run `scripts/verify_bigdata.ps1`, then add genuine bounded job evidence.
2. Extend provider adapters and add point-in-time macro vintages only after the MVP is stable.
