"""Data access for the app. Game cases come from the Hadoop -> Pig -> Spark
outputs in data/game/derived; the Data Lab reads the raw FRED snapshots."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "data" / "game"
DERIVED = GAME / "derived"
PROCESSED = ROOT / "data" / "processed"

# Column order written by the Pig stage (headerless CSV).
PIG_COLUMNS = [
    "case_id", "case_title", "case_intro", "decision_date", "history_date", "history_index",
    "sp500", "vix", "fed_funds", "return_1d", "return_5d", "return_20d", "vol_5d", "vol_20d",
    "vix_change_5d", "target_date", "target_close", "target_return", "target_vix",
    "target_direction", "source", "source_url", "asset_code", "asset_label", "ust10y",
    "curve_2s10s", "wti", "cpi_yoy", "unemployment", "win_low", "win_high", "range_pos",
    "daily_sigma", "move_z",
]


@st.cache_data(show_spinner=False)
def load_tape() -> pd.DataFrame:
    """The Pig feature file: every observed session for every case."""
    frame = pd.read_csv(DERIVED / "pig_features.csv", header=None, names=PIG_COLUMNS)
    return frame.sort_values(["case_id", "history_index"]).reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_metrics() -> pd.DataFrame:
    """The Spark SQL output: one row per case with window statistics."""
    return pd.read_csv(DERIVED / "spark_metrics.csv").set_index("case_id").sort_values("decision_date")


def pipeline_ready() -> bool:
    return (DERIVED / "pig_features.csv").exists() and (DERIVED / "spark_metrics.csv").exists()


def load_evidence() -> dict:
    out = {}
    for name in ["pipeline", "hadoop", "pig", "spark"]:
        path = PROCESSED / f"java_{name}_evidence.json"
        if path.exists():
            try:
                out[name] = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                pass
    return out


# Data Lab catalogue: label -> (file, column, kind, description)
SERIES = {
    "S&P 500": ("sp500_fred.csv", "SP500", "level", "Large US companies, daily close. FRED keeps ten years."),
    "Nasdaq Composite": ("NASDAQCOM.csv", "NASDAQCOM", "level", "Technology-heavy US index since 1971."),
    "Nikkei 225": ("NIKKEI225.csv", "NIKKEI225", "level", "Large Japanese companies since 1949."),
    "VIX (expected volatility)": ("vix_fred.csv", "VIXCLS", "rate", "Options-implied S&P 500 volatility since 1990."),
    "Fed funds rate (%)": ("fed_funds_fred.csv", "DFF", "rate", "The central bank’s overnight policy rate."),
    "10-year Treasury yield (%)": ("DGS10.csv", "DGS10", "rate", "What the US government pays to borrow for ten years."),
    "Yield curve 10y minus 2y (%)": ("T10Y2Y.csv", "T10Y2Y", "rate", "Below zero means the curve is inverted, historically a recession warning."),
    "WTI crude oil ($/barrel)": ("DCOILWTICO.csv", "DCOILWTICO", "level", "US benchmark oil price."),
    "Yen per US dollar": ("DEXJPUS.csv", "DEXJPUS", "level", "A falling line means a stronger yen."),
    "US dollars per British pound": ("DEXUSUK.csv", "DEXUSUK", "level", "A falling line means a weaker pound."),
    "Swiss francs per US dollar": ("DEXSZUS.csv", "DEXSZUS", "level", "A falling line means a stronger franc."),
    "Thai baht per US dollar": ("DEXTHUS.csv", "DEXTHUS", "level", "A rising line means a weaker baht."),
    "Bitcoin (US dollars)": ("CBBTCUSD.csv", "CBBTCUSD", "level", "Coinbase daily price since 2014."),
    "Unemployment rate (%)": ("UNRATE.csv", "UNRATE", "rate", "Share of the labour force out of work and looking."),
    "Inflation, CPI year-on-year (%)": ("CPIAUCSL.csv", "CPIAUCSL", "yoy", "Annual change in consumer prices."),
}


@st.cache_data(show_spinner=False)
def load_series(label: str) -> pd.Series:
    file, column, kind, _ = SERIES[label]
    frame = pd.read_csv(GAME / file)
    series = pd.to_numeric(frame[column], errors="coerce")
    series.index = pd.to_datetime(frame["observation_date"])
    series = series.dropna()
    if kind == "yoy":
        series = (series.pct_change(12) * 100).dropna()
    series.name = label
    return series


def available_series() -> list[str]:
    return [label for label, (file, *_rest) in SERIES.items() if (GAME / file).exists()]
