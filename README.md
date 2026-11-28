# FinScope — Financial and Economic Intelligence Laboratory

FinScope is a local Streamlit research notebook for learning finance through evidence. It compares public market data, explores macro indicators, tests configurable relationships, replays event windows, and makes the limits of each conclusion visible.

## Quick start

```powershell
cd D:\FinTech
python -m pip install -r requirements.txt
python -m streamlit run app/Home.py
```

Open the URL printed by Streamlit, normally `http://localhost:8501`. The default **demo** mode is deterministic and works without credentials or network access. Switch the sidebar to **live** to attempt the public endpoints; any fallback stays explicitly labelled.

## What is implemented

- Markets: normalized performance and return/risk metrics for SPY, QQQ, GLD, TLT, USO and BTC-USD.
- Economics: BLS CPI/unemployment and Treasury yield curve adapters with source/date metadata.
- Event Impact: non-causal event-window charts.
- Hypothesis Lab: correlation/regression and conservative research verdicts.
- Historical Replay and Relationship Explorer: schema stages, correlation matrix and replay labels.
- Portfolio Lab: weighted historical experiment with volatility and drawdown.
- Learn Finance: five progressive concepts and a compound-growth calculator.
- Data & Pipeline: provider provenance plus truthful HDFS/Pig/Spark status.

## Project shape

`app/` contains the UI, `analytics/` contains calculations, `ingestion/providers/` contains public adapters, `tests/` contains executed unit tests, and `scripts/` contains operational shims. The code is intentionally small enough for a normal laptop.

## Data sources and safeguards

Stooq daily CSV is used for ETF history, Coinbase public candles for BTC-USD, BLS Public API for CPI/unemployment, and U.S. Treasury yield curve CSV for rates. Public provider availability can change. No API credential is required. The app does not silently replace failed live observations with unexplained numbers; it uses an explicit deterministic offline mode and displays the source metadata.

## Testing and verification

```powershell
python -m pytest -q
powershell -ExecutionPolicy Bypass -File scripts/verify_bigdata.ps1
```

The second command only reports whether HDFS, Pig and Spark executables are present. It does not claim a job ran. Genuine academic infrastructure commands can be documented after those runtimes are installed and tested on the target machine.

## Git checkpoint

The repository remote is configured as `origin` pointing at `https://github.com/urviiumesh/BD-Lab-Project.git`. After reviewing local changes, use `git add .`, `git commit -m "Build FinScope MVP"`, and `git push -u origin main` (or the current branch) when GitHub credentials are available.
