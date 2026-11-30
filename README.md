# FinScope Night Market

Night Market is a dark, interactive finance analysis game built around one question:

> Given 31 real market closes, can you forecast the next one?

Every round is a historical case file built from public FRED observations. The player sees the evidence, types a numeric forecast, locks it, and then gets the real outcome, a rule-based score, and a short explanation of which signals helped or hurt. There are no uploads, no multiple-choice prompts, and no fake values.

## Feature

The game opens directly into the case room:

- A dark case room with a curated digest of news known by the decision close, two ways to interpret it, and an interactive glossary and forecast calculator. The event name, dates, and primary-source links appear after submission.
- Real S&P 500 price history as the primary tape.
- VIX volatility and effective federal funds rate as context clues.
- An interactive price and VIX chart that adds your prediction and the actual close after submission.
- A free-text numeric next-close prediction. The player must type the number.
- Rule-based scoring for accuracy and direction, with a streak and a flat-forecast benchmark.
- Reveal screen with the actual close, signed error, points, rule trace, and a research takeaway.
- Case rotation and replay. The app is intentionally one experience instead of a collection of disconnected dashboards.

This is historical replay and financial education, not trading advice or a promise that the rules predict live markets.

## Architecture

```text
FRED public CSV series
  SP500 + VIXCLS + DFF
          |
          v
scripts/build_game_cases.py
  nine real historical case files
          |
          v
HDFS bronze: /finscope/bronze/night_market/case_file.csv
          |
          v
Hadoop Java MapReduce
  src/main/java/com/finscope/hadoop/CaseMapReduce.java
          |
          v
HDFS silver: /finscope/silver/night_market/hadoop
          |
          v
Pig Latin launched by Java 17
  src/main/java/com/finscope/pig/PigCaseRunner.java
  pipelines/pig/game_features.pig
          |
          v
HDFS silver: /finscope/silver/night_market/pig
          |
          v
Spark SQL Java 17
  src/main/java/com/finscope/spark/JavaSparkGameMetrics.java
          |
          v
HDFS gold + data/game/derived/spark_metrics.csv
          |
          v
Streamlit Night Market UI
  app/Home.py
```

The Java pipeline is real Java code, not a Python alias:

- Hadoop MapReduce mapper/reducer: `CaseMapReduce.java`.
- Pig execution driver: `PigCaseRunner.java`, using `game_features.pig` for the Pig Latin transformation.
- Spark SQL job: `JavaSparkGameMetrics.java`.
- All three execute on Java 17 inside local WSL2. The downloaded Apache runtimes live outside the repository under the WSL user runtime.

## Tech stack

- UI: Streamlit + Plotly + custom CSS.
- Data preparation: Python only for joining the downloaded public series into deterministic case files.
- Distributed processing: Hadoop 3.5.0 HDFS/YARN, Pig 0.18.0, Spark 3.5.6.
- Language/runtime: Java 17 for Hadoop, Pig runner and Spark job; Python 3.11+ for the UI and case builder.
- Local orchestration: WSL2 Ubuntu scripts. Docker is not required.
- Storage: local files for the game and HDFS bronze/silver/gold zones for the processing proof.

## Real datasets

Setup downloads the source snapshots into `data/game/` locally:

- `sp500_fred.csv` — FRED series `SP500`, S&P 500 daily close.
- `vix_fred.csv` — FRED series `VIXCLS`, CBOE Volatility Index.
- `fed_funds_fred.csv` — FRED series `DFF`, effective federal funds rate.
- `case_file.csv` — 279 rows across 9 curated cases from February 2020 through September 2024. Each case has 31 observed S&P 500 trading closes and the next trading close as the scoring target. The builder skips rows with missing index levels and carries the latest available contextual observation forward on missing dates. The rate series uses historical observation dates, which can differ from publication dates.
- Units are S&P 500 index points, VIX index points, and an annual percentage rate for DFF. Returns are close-to-close changes expressed as fractions in the CSV. The S&P series excludes dividends.
- The news is handwritten context in `app/briefings.py`, with primary-source citations per case. The data feed contains prices and rates rather than articles. The cases are selected for teaching and a score on them does not measure live forecasting skill.

Sources:

- [FRED S&P 500 series](https://fred.stlouisfed.org/series/SP500)
- [FRED VIXCLS series](https://fred.stlouisfed.org/series/VIXCLS)
- [FRED DFF series](https://fred.stlouisfed.org/series/DFF)
- [FRED data download service](https://fred.stlouisfed.org/docs/api/fred/series_observations.html)

Refresh the snapshots and rebuild the case file using WSL:

```powershell
wsl -d Ubuntu -- bash -lc 'cd /mnt/d/FinTech && bash scripts/wsl/download_game_data.sh'
```

## Run locally

First-time WSL2 runtime setup:

```powershell
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\scripts\setup_wsl.ps1
```

Build and execute the complete Java/Hadoop/Pig/Spark pipeline:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_game_pipeline_wsl.ps1
```

Launch the game:

```powershell
python -m streamlit run app/Home.py
```

Open http://localhost:8501.

The latest pipeline evidence is written to `data/processed/java_pipeline_evidence.json`, `java_hadoop_evidence.json`, `java_pig_evidence.json`, and `java_spark_evidence.json`. HDFS and YARN can be inspected at http://localhost:9870 and http://localhost:8088.

## Repository map

```text
app/Home.py                         Night Market game UI
app/briefings.py                    Blind news, beginner terms and source links
data/game/                          FRED snapshots, case file, derived metrics
scripts/build_game_cases.py        case-file builder
scripts/wsl/                        local WSL2 setup and pipeline commands
src/main/java/com/finscope/         Java Hadoop, Pig and Spark implementations
pipelines/pig/game_features.pig    Pig Latin transformation
infrastructure/wsl/                 HDFS/YARN/Spark configuration
```
