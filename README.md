# FinScope

FinScope is a locally hosted financial and economic intelligence laboratory for learning finance through attributable observations, transparent analytics, and reproducible Hadoop/Pig/Spark processing.

The application is implemented for a local Windows + WSL2 environment. It does not require Docker.

## What is implemented

- A Streamlit research workspace with Overview, Markets, Economics, Event Impact, Hypothesis Lab, Historical Replay, Relationship Explorer, Portfolio Lab, Company Fundamentals, Learn Finance, and Data & Pipeline pages.
- Public-data adapters for Coinbase candles, U.S. Treasury rates, BLS, World Bank, EIA, SEC XBRL facts, and GDELT metadata search.
- HDFS bronze/silver/gold/stream/checkpoint zones.
- Pig MapReduce cleaning for market and event data plus a market-event join.
- Spark SQL batch analysis for returns, correlations, and portfolio summaries.
- Spark Structured Streaming with file replay, watermarking, deduplication, aggregation, and HDFS checkpointing.
- Evidence JSON written by the runtime wrappers and surfaced in the UI.
- Unit tests for financial math, event alignment, hypothesis classification, provider provenance, schemas, and pipeline evidence.

## Prerequisites

- Windows 10/11 with WSL2 enabled.
- An Ubuntu WSL distribution. If it is not installed: `wsl --install -d Ubuntu` from an elevated PowerShell, then restart if Windows asks.
- Python 3.11+ on Windows for Streamlit and tests. The Hadoop/Pig/Spark runtime uses Java/Python inside WSL2.
- Internet access for the first runtime download and public-data ingestion. After setup, local replay and processing can run from the downloaded files.

## First-time setup

Run from `D:\FinTech`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\health_wsl.ps1
```

The setup downloads the pinned Hadoop, Pig, and Spark archives into the WSL user runtime, installs Java/Python dependencies, fetches public market and Treasury observations, and uploads the data into HDFS. It does not install software into the repository and does not use Docker.

## Run the end-to-end data platform

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_pig_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_spark_batch_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\replay_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_streaming_wsl.ps1 -Once
```

The wrappers return non-zero on failure and write compact evidence to `data/processed/`. The detailed Hadoop/Pig/Spark logs are under `logs/` and are ignored by Git.

## Launch the application

After setup, the single documented application launch command is:

```powershell
python -m streamlit run app/Home.py
```

Open http://localhost:8501. The Data & Pipeline page shows the latest local Hadoop, Pig, Spark batch, replay, and streaming evidence. The HDFS NameNode, YARN, and JobHistory pages are available at http://localhost:9870, http://localhost:8088, and http://localhost:19888.

## Tests

```powershell
python -m pytest -q
python -m compileall -q app analytics ingestion pipelines tests
```

## Stop the local services

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\stop_hadoop.ps1
```

## Data posture and limitations

The application never substitutes synthetic values when a provider fails. `data/sample/` contains small labelled fixtures for tests and demonstrations. The current offline event demo uses `data/sample/events.csv` and is explicitly marked `TEST_DEMO_FIXTURE` in the setup manifest because GDELT availability is not guaranteed. Replace it with a legally obtained event export before making event-impact claims. The SEC/EIA/World Bank adapters are available for research pages but do not silently fill missing observations.

This is a research and education tool, not investment advice, a trading system, or a guarantee of causal inference.

