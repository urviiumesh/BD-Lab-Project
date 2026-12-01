# FinScope Night Market

Night Market is a dark, interactive finance analysis game built around one question:

> Given 31 real market closes, can you forecast the next one?

Every round is a historical case file built from public FRED observations. The player sees the evidence, types a numeric forecast, locks it, and then gets the real outcome, a rule-based score, and a short explanation of which signals helped or hurt. There are no uploads, no multiple-choice prompts, and no fake values.

## What you can do

- **Play 28 blind historical case files** from the 1971 Nixon Shock to the 2025 tariff deadline. The event and dates stay hidden until you lock a forecast. Cases span stock indexes (S&P 500, Nasdaq, Nikkei), currencies (yen, pound, Swiss franc, baht) and Bitcoin.
- **Four run modes:** chronological Campaign, 8-case Quick run, one-era Chapter, or a Single case.
- **Read the evidence:** news known at the time, two opposing readings, a tape chart with a switchable context exhibit (VIX, 10-year yield, yield curve, oil, Fed funds, inflation, unemployment), macro context tiles and a toolkit with a move calculator.
- **Pattern-recognition questions** (how big was the last move compared with a typical day? where does the close sit in its range?) answered from the Pig-computed features.
- **Forecast with a number and a confidence.** Scoring combines accuracy relative to the real move size, direction and a Brier-style calibration bonus. Three optional hints cost 5 points each.
- **A real debrief after every forecast:** what happened, why prices moved, what came next, the transferable lesson, a concept-check question and sources. The chart adds the actual close, your call and the one and two typical-move range.
- **Run summary:** score, direction hit rate, calibration table, forecast-vs-actual chart and a style archetype (Momentum Rider, Contrarian, Anchor, Overreactor, Balanced Analyst).
- **Finance Academy:** ten lessons from what a share is to how crises spread, each with an interactive lab (several on the real data) and a quiz.
- **Data Lab:** explore any of 15 FRED series, compare two, rebase, switch to log scale and see statistics such as drawdown and volatility.
- **Glossary** of 56 terms, and an **Under the hood** page that shows each Hadoop, Pig and Spark stage with the real data.
- **Progression:** XP, seven ranks and nine badges.

This is historical replay and financial education, not trading advice or a promise that the rules predict live markets.

## Architecture

```text
FRED public CSV series (15)
  SP500 / NASDAQCOM / NIKKEI225 / FX / BTC + VIXCLS, DFF,
  DGS10, T10Y2Y, WTI, CPI, UNRATE
          |
          v
scripts/build_game_cases.py
  28 historical case files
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
Pig Latin launched by Java 17 (adds win_low/high, range_pos,
  daily_sigma, move_z)
  src/main/java/com/finscope/pig/PigCaseRunner.java
  pipelines/pig/game_features.pig
          |
          v
HDFS silver: /finscope/silver/night_market/pig
          |
          v
Spark SQL Java 17 (window functions: drawdown; aggregates)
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

Setup downloads these FRED snapshots into `data/game/` (all public, no key needed):

| Group | Series |
|---|---|
| Equity indexes | `SP500` (FRED keeps ten years), `NASDAQCOM` (1971+), `NIKKEI225` (1949+) |
| Currencies | `DEXJPUS`, `DEXUSUK`, `DEXSZUS`, `DEXTHUS` (noon New York buying rates) |
| Crypto | `CBBTCUSD` (Coinbase, 2014+) |
| Rates and risk | `DFF`, `DGS10`, `T10Y2Y`, `VIXCLS` |
| Commodities and macro | `DCOILWTICO`, `CPIAUCSL`, `UNRATE` |

`scripts/build_game_cases.py` turns them into `case_file.csv`: 868 rows across 28 cases, each 31 observed sessions ending at the decision close plus a hidden next-session target. Details that matter:

- The forecast unit depends on the asset: index points, yen per dollar, dollars per pound, francs per dollar, baht per dollar or US dollars.
- Monthly series are lagged (CPI about 40 days, unemployment 38) so a case does not see releases that were not yet public. FRED values are the latest revised values, not the originals.
- Where an event was announced over a weekend (Nixon Shock, Volcker, Plaza, the US downgrade) the decision close is the last close before the announcement and the forecast session is the first one after it.
- Text fields contain no commas or quotes because Hadoop and Pig split on raw commas. The builder enforces this.
- The news is handwritten context in `app/briefings_a.py` and `app/briefings_b.py`, with source links per case. The data feed contains prices and rates rather than articles. Cases are chosen for teaching, so a score does not measure live forecasting skill.

Sources:

- [FRED S&P 500 series](https://fred.stlouisfed.org/series/SP500)
- [FRED VIXCLS series](https://fred.stlouisfed.org/series/VIXCLS)
- [FRED DFF series](https://fred.stlouisfed.org/series/DFF)
- [Nasdaq Composite](https://fred.stlouisfed.org/series/NASDAQCOM)
- [Nikkei 225](https://fred.stlouisfed.org/series/NIKKEI225)
- [Bitcoin](https://fred.stlouisfed.org/series/CBBTCUSD)
- [CPI](https://fred.stlouisfed.org/series/CPIAUCSL) and [unemployment](https://fred.stlouisfed.org/series/UNRATE)
- [Ten-year Treasury yield](https://fred.stlouisfed.org/series/DGS10)
- [WTI crude oil](https://fred.stlouisfed.org/series/DCOILWTICO)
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

## Tests

```powershell
python -m pytest tests -q
```

Unit tests cover the scoring engine, content completeness for all 28 cases and pipeline integrity (31 sessions per case, no lookahead, sane Pig features). Headless app tests play every case and open every page and Academy lesson. The data tests skip when the pipeline outputs have not been built.

## Repository map

```text
app/Home.py                         Navigation, sidebar progress, page routing
app/play.py                         Case room, debrief and run summary
app/engine.py                       Scoring, hints, ranks, badges, archetypes (pure, tested)
app/briefings_a.py, briefings_b.py  Case narratives, quizzes and sources
app/academy.py                      Ten lessons with labs
app/datalab.py, glossary.py         Data explorer and glossary
app/pipeline_page.py                Hadoop, Pig and Spark explainer on real data
app/data.py, theme.py               Data loaders and styling
scripts/build_game_cases.py         Case-file builder
scripts/wsl/                        Local WSL2 setup and pipeline commands
src/main/java/com/finscope/         Java Hadoop, Pig and Spark implementations
pipelines/pig/game_features.pig     Pig Latin transformation
infrastructure/wsl/                 HDFS/YARN/Spark configuration
tests/                              Unit, content and app tests
```
