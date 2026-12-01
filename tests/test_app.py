"""Drive the Streamlit app headlessly through the main flows."""
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
pytestmark = pytest.mark.skipif(not (ROOT / "data" / "game" / "derived" / "pig_features.csv").exists(), reason="pipeline outputs not built")
HOME = str(ROOT / "app" / "Home.py")


def fresh() -> AppTest:
    at = AppTest.from_file(HOME, default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def click(at, label):
    next(b for b in at.button if b.label == label).click()
    at.run()
    assert not at.exception, [e.value for e in at.exception]


def test_start_screen_and_case_flow():
    at = fresh()
    assert at.title[0].value == "Night Market"
    click(at, "Start")
    assert at.title[0].value.startswith("Case file 01")
    # blind: the real event name is hidden before the forecast
    assert "Nixon" not in at.title[0].value
    at.text_input[0].set_value("107.00")
    at.slider[-1].set_value(70) if at.slider else None
    next(b for b in at.button if b.label == "Lock prediction").click()
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert "Nixon Shock" in at.title[0].value
    assert at.session_state.score > 0 or at.session_state.results
    click(at, "Next case")
    assert at.title[0].value.startswith("Case file 02")


def test_bad_forecast_is_rejected():
    at = fresh()
    click(at, "Start")
    at.text_input[0].set_value("abc")
    next(b for b in at.button if b.label == "Lock prediction").click()
    at.run()
    assert not at.exception
    assert at.session_state.result is None
    assert any("positive number" in e.value for e in at.error)


def test_every_page_renders():
    at = fresh()
    for page in ["Finance Academy", "Data Lab", "Glossary", "Under the hood", "Case files"]:
        click(at, page)
        assert not at.exception


def test_every_case_can_be_played():
    at = fresh()
    mode = at.radio[0]
    for i in range(28):
        at = AppTest.from_file(HOME, default_timeout=60)
        at.run()
        at.radio[0].set_value("Single case")
        at.run()
        at.selectbox[0].select_index(i)
        at.run()
        click(at, "Start")
        assert not at.exception, f"case {i}"
        last = float(at.metric[0].value.replace(",", ""))
        at.text_input[0].set_value(f"{last * 1.01:.4f}")
        next(b for b in at.button if b.label == "Lock prediction").click()
        at.run()
        assert not at.exception, f"case {i}: {[e.value for e in at.exception]}"
        assert at.session_state.result is not None


def test_academy_lessons_render_and_quiz_awards_xp():
    at = fresh()
    click(at, "Finance Academy")
    from app.academy import LESSONS
    for index, name in enumerate(LESSONS):
        at.selectbox[0].select_index(index)
        at.run()
        assert not at.exception, f"{name}: {[e.value for e in at.exception]}"
    at.selectbox[0].select_index(0)
    at.run()
    quiz = LESSONS[next(iter(LESSONS))]["quiz"]
    for radio, (_, options, answer, _) in zip([r for r in at.radio if r.key and r.key.startswith("lq_")], quiz):
        radio.set_value(options[answer])
    next(b for b in at.button if b.label == "Check answers").click()
    at.run()
    assert not at.exception
    assert at.session_state.profile["xp"] >= 30
