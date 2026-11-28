# Test report

## Executed checks

- `python -m pytest -q` — numerical analytics and deterministic provider fixture tests.
- `python -m py_compile app/Home.py analytics/metrics.py ingestion/providers/public_data.py` — syntax check.
- `powershell -ExecutionPolicy Bypass -File scripts/verify_bigdata.ps1` — reports local executable availability.
- Streamlit smoke launch — starts the UI on the local machine and `/_stcore/health` returns `ok`.

## Scope

Unit tests cover returns, compounding, annualized metrics, drawdown, Sharpe, correlation, regression, portfolio weighting, demo determinism, and provider schema. Live provider tests are intentionally not asserted as pass/fail because external availability is outside the test process.

## Limitations

HDFS/Pig/Spark integration is not marked passed unless those runtimes are actually installed and a genuine job is run on the target machine.

Browser visual inspection was attempted through the available Windows browser bridge but the bridge could not determine the current browser URL and stopped safely. No visual pass is claimed.
