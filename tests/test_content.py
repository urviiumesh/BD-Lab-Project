"""Integrity of case content and the Hadoop -> Pig -> Spark outputs."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.briefings import ASSETS, CASES  # noqa: E402
from app.data import PIG_COLUMNS  # noqa: E402

DERIVED = ROOT / "data" / "game" / "derived"
needs_data = pytest.mark.skipif(not (DERIVED / "pig_features.csv").exists(), reason="pipeline outputs not built")

FIELDS = ["era", "title", "headlines", "background", "bear", "bull", "question", "term", "story",
          "mechanism", "aftermath", "lesson", "quiz", "sources"]


@pytest.mark.parametrize("case_id", sorted(CASES))
def test_case_content_is_complete(case_id):
    case = CASES[case_id]
    for field in FIELDS:
        assert case.get(field), f"{case_id} missing {field}"
    assert len(case["headlines"]) == 3
    question, options, answer, explain = case["quiz"]
    assert 0 <= answer < len(options) == 4 and explain
    assert all(url.startswith("https://") for url in case["sources"])
    assert len(case["background"]) > 250 and len(case["story"]) > 100


def test_quiz_answers_are_not_always_the_same_position():
    assert len({case["quiz"][2] for case in CASES.values()}) > 1


@needs_data
def test_pipeline_covers_every_case_without_lookahead():
    tape = pd.read_csv(DERIVED / "pig_features.csv", header=None, names=PIG_COLUMNS)
    metrics = pd.read_csv(DERIVED / "spark_metrics.csv")
    assert set(tape.case_id) == set(metrics.case_id) == set(CASES)
    for case_id, rows in tape.groupby("case_id"):
        assert len(rows) == 31 and rows.history_index.nunique() == 31
        assert pd.to_datetime(rows.history_date).max() < pd.to_datetime(rows.target_date.iloc[0])
        assert rows.history_date.max() == rows.decision_date.iloc[0]
    assert set(metrics.asset_code) <= set(ASSETS)


@needs_data
def test_pig_features_are_sane():
    tape = pd.read_csv(DERIVED / "pig_features.csv", header=None, names=PIG_COLUMNS)
    assert tape.range_pos.between(0, 1).all()
    assert (tape.win_high >= tape.win_low).all()
    metrics = pd.read_csv(DERIVED / "spark_metrics.csv").set_index("case_id")
    assert (metrics.max_drawdown <= 0).all()
    assert (metrics.daily_sigma > 0).all()
