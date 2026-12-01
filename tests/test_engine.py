import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import engine  # noqa: E402


def test_parse_guess_accepts_commas_and_rejects_junk():
    assert engine.parse_guess(" 3,373.23 ") == 3373.23
    for bad in ["", "abc", "-5", "0", "nan", "inf"]:
        with pytest.raises(ValueError):
            engine.parse_guess(bad)


def test_flat_forecast_scores_zero_on_a_shock_day():
    points, ratio = engine.accuracy_points(guess=100, actual=90, last=100, sigma=0.01)
    assert points == 0 and ratio == pytest.approx(1.0)


def test_capturing_the_move_scores_well():
    points, _ = engine.accuracy_points(guess=91, actual=90, last=100, sigma=0.01)
    assert points >= 80
    exact, _ = engine.accuracy_points(guess=90, actual=90, last=100, sigma=0.01)
    assert exact == 100


def test_quiet_day_uses_typical_move_as_yardstick():
    points, _ = engine.accuracy_points(guess=100, actual=100.1, last=100, sigma=0.01)
    assert points >= 80


def test_direction():
    assert engine.direction_hit(105, 103, 100)
    assert not engine.direction_hit(95, 103, 100)
    assert not engine.direction_hit(100, 103, 100)


def test_calibration_rewards_honesty():
    sure_right, _ = engine.calibration_points(1.0, True)
    sure_wrong, _ = engine.calibration_points(1.0, False)
    coin, _ = engine.calibration_points(0.5, False)
    assert sure_right == 25 and sure_wrong == -25 and coin == 0
    _, brier = engine.calibration_points(0.8, False)
    assert brier == pytest.approx(0.64)


def test_assess_total_and_hint_cost():
    result = engine.assess(guess=90, actual=90, last=100, sigma=0.01, confidence=0.75, hints_used=2)
    assert result["accuracy"] == 100 and result["hit"]
    assert result["points"] == 100 + 20 + 19 - 10
    assert result["actual_pct"] == pytest.approx(-0.10)


def test_points_never_negative():
    result = engine.assess(guess=120, actual=90, last=100, sigma=0.01, confidence=1.0, hints_used=3)
    assert result["points"] == 0


@pytest.mark.parametrize("z,pos,size,where", [(0.4, 0.1, 0, 0), (-1.5, 0.5, 1, 1), (2.5, 0.9, 2, 2), (-4.0, 0.0, 3, 0)])
def test_tape_questions(z, pos, size, where):
    q = engine.tape_questions(z, pos)
    assert q[0]["answer"] == size and q[1]["answer"] == where


def test_levels_and_implied_move():
    assert engine.level_for(0)[1] == "Intern"
    assert engine.level_for(10_000)[1] == "Chief investment officer"
    assert engine.implied_daily_move(52, 0.01) == pytest.approx(0.52 / 252 ** 0.5)
    assert engine.implied_daily_move(None, 0.012) == 0.012


def test_archetype_needs_data():
    assert engine.archetype([], [])[0] == "Rookie"
