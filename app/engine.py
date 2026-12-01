"""Pure game logic for Night Market: scoring, hints, tape-reading questions,
progression and run analysis. No Streamlit imports so it is fully testable."""

from __future__ import annotations

from math import isfinite, sqrt
from statistics import median

ACCURACY_BANDS = [(0.12, 100), (0.30, 80), (0.55, 55), (0.85, 25)]
HINT_COST = 5
HINT_TITLES = ["Hint 1 · The yardstick", "Hint 2 · The question to ask", "Hint 3 · The plausible range"]

LEVELS = [
    (0, "Intern"), (60, "Junior analyst"), (160, "Analyst"), (320, "Senior analyst"),
    (550, "Strategist"), (850, "Portfolio manager"), (1250, "Chief investment officer"),
]

BADGES = {
    "sharpshooter": ("Sharpshooter", "Scored full accuracy points on a case."),
    "shock_caller": ("Shock caller", "Called the right direction on a day that moved 3+ typical daily moves."),
    "contrarian": ("Contrarian", "Correctly bet against a big (2+ sigma) move the day before."),
    "calibrated": ("Well calibrated", "Played 5+ cases with an average Brier score below 0.20."),
    "tape_reader": ("Tape reader", "Answered 10 tape-reading questions correctly."),
    "scholar": ("Scholar", "Answered 10 concept checks correctly."),
    "student": ("Student", "Finished 3 Academy lessons."),
    "independent": ("Independent thinker", "Finished 5 cases without using a hint."),
    "historian": ("Historian", "Played 10 different cases."),
}


def parse_guess(raw: str) -> float:
    value = float(str(raw).strip().replace(",", ""))
    if not isfinite(value) or value <= 0:
        raise ValueError("forecast must be a positive number")
    return value


def accuracy_points(guess: float, actual: float, last: float, sigma: float) -> tuple[int, float]:
    """Score how large your error is relative to the real move (or to the
    typical daily move on a quiet day). A flat forecast earns nothing on a day
    that moves more than one typical swing, so respecting size matters."""
    sigma = max(sigma, 0.003)
    error = abs(guess - actual) / last
    yardstick = max(abs(actual - last) / last, sigma)
    ratio = error / yardstick
    points = next((score for band, score in ACCURACY_BANDS if ratio < band), 0)
    return points, ratio


def direction_hit(guess: float, actual: float, last: float) -> bool:
    return (guess - last) * (actual - last) > 0


def calibration_points(confidence: float, hit: bool) -> tuple[int, float]:
    """Proper-scoring bonus. Confidence is the probability (0.5-1) that your
    direction is right. Returns (points, Brier score of the up/down call)."""
    brier = (confidence - (1.0 if hit else 0.0)) ** 2
    return max(-25, round(25 * (1 - 4 * brier))), brier


def assess(guess: float, actual: float, last: float, sigma: float, confidence: float, hints_used: int) -> dict:
    accuracy, ratio = accuracy_points(guess, actual, last, sigma)
    hit = direction_hit(guess, actual, last)
    bonus = 20 if hit else 0
    calibration, brier = calibration_points(confidence, hit)
    cost = HINT_COST * hints_used
    return dict(
        guess=guess, actual=actual, last=last, sigma=sigma, confidence=confidence,
        accuracy=accuracy, ratio=ratio, hit=hit, direction_bonus=bonus,
        calibration=calibration, brier=brier, hint_cost=cost,
        points=max(0, accuracy + bonus + calibration - cost),
        call_pct=guess / last - 1, actual_pct=actual / last - 1,
        shock=abs(actual / last - 1) / max(sigma, 0.003),
    )


def hints(last: float, sigma: float, question: str, unit: str, decimals: int) -> list[str]:
    low, high = last * (1 - sigma), last * (1 + sigma)
    return [
        f"A typical daily move in this window is about **{sigma:.2%}**, roughly {last * sigma:,.{decimals}f} {unit}. Moves above {2 * sigma:.1%} are unusual.",
        f"Ask yourself: *{question}*",
        f"About two-thirds of ordinary sessions finish within one typical move of the last close: **{low:,.{decimals}f} to {high:,.{decimals}f}**. News that is truly surprising can break out of that band.",
    ]


def tape_questions(last_move_z: float, range_pos: float) -> list[dict]:
    """Two pattern-recognition questions answered from the Pig-computed features."""
    size = abs(last_move_z)
    size_options = [
        "Smaller than a typical day (under 1 typical move)",
        "A normal-sized move (1 to 2 typical moves)",
        "A large move (2 to 3 typical moves)",
        "An extreme move (3 or more typical moves)",
    ]
    size_answer = 0 if size < 1 else 1 if size < 2 else 2 if size < 3 else 3
    where_options = ["Near the bottom of its 31-session range", "In the middle of the range", "Near the top of the range"]
    where_answer = 0 if range_pos < 1 / 3 else 1 if range_pos < 2 / 3 else 2
    return [
        dict(key="size", question="How big was the latest session’s move compared with a typical day in this window?",
             options=size_options, answer=size_answer,
             explain=f"The last move was {last_move_z:+.1f} typical daily moves (the 'sigma' yardstick). Big moves tend to be followed by big moves, so size matters for your forecast."),
        dict(key="where", question="Where does the last close sit within the highest and lowest closes of the window?",
             options=where_options, answer=where_answer,
             explain=f"The close sits {range_pos:.0%} of the way from the window low to the window high. Markets near a low can be oversold or still falling; near a high they can run on or reverse."),
    ]


def level_for(xp: int) -> tuple[int, str, int, int]:
    """Return (level number, title, xp at level start, xp at next level)."""
    index = max(i for i, (threshold, _) in enumerate(LEVELS) if xp >= threshold)
    start = LEVELS[index][0]
    nxt = LEVELS[index + 1][0] if index + 1 < len(LEVELS) else start
    return index + 1, LEVELS[index][1], start, nxt


def implied_daily_move(vix: float | None, sigma: float) -> float:
    """VIX is an annualised percentage; divide by sqrt(252) for a daily move."""
    if vix is not None and isfinite(vix) and vix > 0:
        return vix / 100 / sqrt(252)
    return sigma


def archetype(results: list[dict], prior_moves: list[float]) -> tuple[str, str]:
    """Describe the player's style from their calls. prior_moves holds the
    signed move of the session before each case."""
    if len(results) < 3:
        return "Rookie", "Play at least three cases to reveal your style."
    follow = [(r["guess"] - r["last"]) * pm > 0 for r, pm in zip(results, prior_moves) if pm]
    share = sum(follow) / len(follow) if follow else 0.5
    size = median(abs(r["call_pct"]) / max(abs(r["actual_pct"]), 1e-9) for r in results)
    if size < 0.3:
        return ("The Anchor",
                "You tend to hug the last close. That is safe on quiet days but costs you when markets gap. "
                "Next time ask: what would have to be true for a move of 2 or 3 typical days?")
    if size > 2:
        return ("The Overreactor",
                "Your calls are often much bigger than the actual move. Most days are ordinary; reserve large forecasts for evidence that the news is a real surprise.")
    if share >= 0.65:
        return ("The Momentum Rider",
                "You usually predicted that the last move would continue. That works in trends and fails at turning points. Look for reasons the news was already priced in.")
    if share <= 0.35:
        return ("The Contrarian",
                "You often bet on a reversal. Reversals do happen after panics, but a trend can run longer than expected. Check whether the underlying problem is solved before fading a move.")
    return ("The Balanced Analyst",
            "You mix continuation and reversal calls and size them sensibly. Keep testing whether your confidence matches your hit rate.")


def calibration_table(results: list[dict]) -> list[dict]:
    """Group results by stated confidence and compare with actual hit rate."""
    buckets = {"50–59%": (0.5, 0.6), "60–79%": (0.6, 0.8), "80–100%": (0.8, 1.01)}
    rows = []
    for label, (lo, hi) in buckets.items():
        group = [r for r in results if lo <= r["confidence"] < hi]
        if group:
            rows.append(dict(bucket=label, cases=len(group), stated=sum(r["confidence"] for r in group) / len(group),
                             actual=sum(r["hit"] for r in group) / len(group)))
    return rows


def earned_badges(history: list[dict], profile: dict) -> set[str]:
    """history holds one result per case played (best attempt per case)."""
    earned = set()
    if any(r["accuracy"] >= 100 for r in history):
        earned.add("sharpshooter")
    if any(r["hit"] and r["shock"] >= 3 for r in history):
        earned.add("shock_caller")
    if any(r["hit"] and r.get("reversal") and abs(r.get("prior_z", 0)) >= 2 for r in history):
        earned.add("contrarian")
    if len(history) >= 5 and sum(r["brier"] for r in history) / len(history) < 0.20:
        earned.add("calibrated")
    if profile.get("tape_correct", 0) >= 10:
        earned.add("tape_reader")
    if profile.get("quiz_correct", 0) >= 10:
        earned.add("scholar")
    if len(profile.get("lessons", ())) >= 3:
        earned.add("student")
    if sum(1 for r in history if r["hint_cost"] == 0) >= 5:
        earned.add("independent")
    if len(history) >= 10:
        earned.add("historian")
    return earned
