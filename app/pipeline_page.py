"""Under the Hood: show how Hadoop, Pig and Spark produce the game's data."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.data import DERIVED, GAME, PIG_COLUMNS, load_evidence, pipeline_ready

HIDDEN = {"target_date", "target_close", "target_return", "target_vix", "target_direction"}


def render_pipeline() -> None:
    st.caption("How the case files are built")
    st.title("Under the hood")
    st.write(
        "Night Market is a small big-data project. Public FRED series are joined into case files, stored in **HDFS**, "
        "cleaned by a **Hadoop MapReduce** job, enriched by an **Apache Pig** script and summarised by an **Apache Spark** SQL job. "
        "The game only reads the output of that chain."
    )
    evidence = load_evidence()
    stages = [
        ("1 · Ingest", "FRED CSV → case builder",
         "scripts/build_game_cases.py joins 15 public series (stock indexes, currencies, Bitcoin, rates, oil, VIX, CPI and unemployment) into 28 case files of 31 sessions plus a hidden next-session target. "
         "Monthly releases are lagged so a case never sees data that was not yet public. The result is loaded into HDFS as the bronze zone."),
        ("2 · Hadoop MapReduce", "CaseMapReduce.java",
         "The mapper keys every row by case id. The reducer sorts and drops duplicate rows per case, and counts what it wrote. This is the distributed cleaning step, written in Java and run on YARN."),
        ("3 · Pig Latin", "pipelines/pig/game_features.pig",
         "Pig loads the cleaned rows, filters invalid ones, groups by case to find each window’s low and high, joins that back and derives **range_pos** (where the close sits in its range), "
         "**daily_sigma** (the typical daily move) and **move_z** (how surprising the latest move was). Those are the features the game’s tape-reading questions, hints and scoring use."),
        ("4 · Spark SQL", "JavaSparkGameMetrics.java",
         "Spark aggregates each case: window high and low, average and peak VIX, largest daily move, number of up days, and uses a window function to compute the running peak and deepest drawdown. "
         "It writes the gold table with one row per case."),
        ("5 · The game", "Streamlit",
         "The app reads the Pig features for the chart and the Spark table for the clues. Your forecast is scored against the hidden target from the same pipeline."),
    ]
    for title, subtitle, text in stages:
        st.markdown(f'<div class="nm-stage"><div class="nm-kicker">{subtitle}</div><h4>{title}</h4>{text}</div>', unsafe_allow_html=True)

    st.subheader("Latest pipeline run")
    if not evidence:
        st.info("No pipeline evidence found. Run scripts/run_game_pipeline_wsl.ps1 to execute Hadoop, Pig and Spark.")
    else:
        summary = evidence.get("pipeline", {})
        a, b, c = st.columns(3)
        a.metric("Rows processed", summary.get("case_rows", "n/a"))
        b.metric("Cases", summary.get("cases", "n/a"))
        c.metric("Completed (UTC)", str(summary.get("completed_at_utc", "n/a"))[:19].replace("T", " "))
        for name in ["hadoop", "pig", "spark"]:
            item = evidence.get(name)
            if item:
                st.markdown(f"- **{item.get('engine', name)}** — run `{item.get('run_id', '?')}` → `{item.get('output', '')}`")
        st.caption("HDFS and YARN web interfaces: http://localhost:9870 and http://localhost:8088 while the cluster is running.")

    if pipeline_ready():
        st.subheader("Look at the data at each stage")
        files = {
            "Bronze (builder output)": (GAME / "case_file.csv", True),
            "Silver 1: Hadoop MapReduce": (DERIVED / "hadoop_cases.csv", True),
            "Silver 2: Pig features": (DERIVED / "pig_features.csv", False),
            "Gold: Spark metrics": (DERIVED / "spark_metrics.csv", True),
        }
        label = st.selectbox("Stage", list(files))
        path, has_header = files[label]
        frame = pd.read_csv(path) if has_header else pd.read_csv(path, header=None, names=PIG_COLUMNS)
        played = st.session_state.get("seen_cases", set())
        frame = frame.drop(columns=[c for c in HIDDEN if c in frame.columns])
        cases = sorted(frame.case_id.unique())
        case = st.selectbox("Case", cases, format_func=lambda c: f"{c} · {'played' if c in played else 'hidden target'}")
        st.write(f"{len(frame):,} rows, {len(frame.columns)} columns in this stage. Target columns are hidden so the cases stay a surprise.")
        st.dataframe(frame[frame.case_id == case].reset_index(drop=True), use_container_width=True, height=300)
        if label.startswith("Silver 2"):
            st.caption("New in this stage: win_low, win_high, range_pos, daily_sigma, move_z.")
        if label.startswith("Gold"):
            st.caption("New in this stage: history_rows, history_low/high, average_vix, peak_vix, largest_daily_move, up_days, max_drawdown.")

    with st.expander("What are Hadoop, Pig and Spark? (for beginners)"):
        st.markdown(
            "**HDFS** is a file system that splits big files across many machines and keeps copies. **Hadoop MapReduce** processes those files in two steps: *map* turns each record into a key and value, "
            "and *reduce* combines all values for each key.\n\n"
            "**Pig** is a scripting language that compiles into MapReduce jobs. You describe what to load, filter, group and join, and Pig plans the work.\n\n"
            "**Spark** keeps data in memory between steps and offers SQL and DataFrames, which makes aggregation and window calculations fast.\n\n"
            "This data would fit on a laptop, but the same code scales to millions of rows, which is the point of building it this way."
        )
