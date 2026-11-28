# Test report

## Executed checks

- `python -m pytest -q` — numerical analytics and deterministic provider fixture tests.
- `python -m py_compile app/Home.py analytics/metrics.py ingestion/providers/public_data.py` — syntax check.
- `powershell -ExecutionPolicy Bypass -File scripts/verify_bigdata.ps1` — reports local executable availability.
- Streamlit smoke launch — starts the UI on the local machine and `/_stcore/health` returns `ok`.
- Evaluator fixes — rates hypothesis has no synthetic input, QQQ/SPY uses relative-return direction, provenance has separate intentional-demo/fallback origins, and replay/stress flows are selectable/computed.

## Scope

Revision verification: the updated run produced 7 passing tests; the Treasury history smoke check returned 250 dated rows with `yield_2y` and `yield_10y`; and the Streamlit health endpoint returned `ok` after the revision.

Unit tests cover returns, compounding, annualized metrics, drawdown, Sharpe, correlation, regression, relative performance direction, portfolio weighting, demo determinism/provenance, and provider schema. Live provider tests are intentionally not asserted as pass/fail because external availability is outside the test process.

## Limitations

HDFS/Pig/Spark integration is not marked passed unless those runtimes are actually installed and a genuine job is run on the target machine.

Browser visual inspection was attempted through the available Windows browser bridge but the bridge could not determine the current browser URL and stopped safely. No visual pass is claimed.

## Round 2 revision verification

- Overview leaders/laggards now sort on numeric returns before percentage formatting.
- Historical Replay counts and latest-row table are filtered to the selected replay cutoff.
- Event Impact, Hypothesis Lab, and Relationship Explorer show source, mode, and observation-period provenance beside analysis outputs.
- Overview research prompts use working Streamlit navigation buttons.
- Tests and compilation passed after these changes; final Streamlit health and diff checks were run after the report update.
