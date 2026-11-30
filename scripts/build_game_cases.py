"""Build deterministic Night Market cases from public FRED observations.

The case file contains observations available before the prediction date plus
the hidden target used by the local game engine. This builder intentionally
uses only Python's standard library so WSL setup needs no Python package.
"""

from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "data" / "game"
OUT = GAME / "case_file.csv"

CASE_DATES = {
    "NM-01A": ("1987-10-19", "Feedback loops", "A broad sell-off tests market liquidity."),
    "NM-01B": ("1998-09-23", "Forced selling", "A highly leveraged fund faces distress."),
    "NM-01C": ("2000-04-14", "Growth at any price", "A technology-heavy index falls sharply."),
    "NM-01D": ("2008-09-15", "Funding freeze", "A major broker fails."),
    "NM-01E": ("2008-09-29", "Policy uncertainty", "An emergency rescue bill fails a vote."),
    "NM-01": ("2020-02-20", "The Quiet Break", "A long calm has started to bend. Is the next print continuation or a trap?"),
    "NM-02": ("2020-03-09", "The Convexity Test", "Volatility is no longer whispering. Decide how much of the shock is already priced."),
    "NM-03": ("2020-03-16", "The Air Pocket", "The tape is moving faster than the headline cycle. Your job is to price the next session."),
    "NM-04": ("2022-01-04", "The Rate Repricing", "A new year; a tighter tape; a benchmark that has stopped drifting quietly."),
    "NM-05": ("2022-06-13", "The Risk-Off Echo", "The market has just delivered a sharp down day. Is momentum exhausted or accelerating?"),
    "NM-06": ("2022-09-13", "The Hot Print", "A volatility pulse meets a market that was trying to recover. Read the next move."),
    "NM-07": ("2023-03-13", "The Bank-Run Reflex", "A sudden volatility spike has entered the tape. Separate fear from follow-through."),
    "NM-08": ("2024-08-05", "The Monday Gap", "A risk shock has hit after a quiet stretch. Forecast the first full session after the gap."),
    "NM-09": ("2024-09-19", "The Pivot Afterglow", "Rates have shifted and the index is testing a new regime. Do you chase or fade?"),
}


def read_series(filename: str, column: str) -> dict[str, float]:
    values: dict[str, float] = {}
    with (GAME / filename).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            raw = row.get(column, "")
            if not raw or raw == ".":
                continue
            try:
                values[row["observation_date"]] = float(raw)
            except (KeyError, ValueError):
                continue
    return values


def pct(values: list[float | None], index: int, period: int) -> float | None:
    if index < period or values[index] is None or values[index - period] in (None, 0):
        return None
    return values[index] / values[index - period] - 1.0


def sample_volatility(values: list[float | None], index: int, period: int) -> float | None:
    window = [item for item in values[max(0, index - period + 1) : index + 1] if item is not None]
    return statistics.stdev(window) * math.sqrt(252) if len(window) >= 2 else None


def rounded(value: float | None, digits: int = 10) -> float | str:
    return round(value, digits) if value is not None else ""


def build_series(symbol: str, filename: str, cases: dict) -> list[dict[str, object]]:
    index_levels = read_series(filename, symbol)
    vix = read_series("vix_fred.csv", "VIXCLS")
    fed = read_series("fed_funds_fred.csv", "DFF")
    dates = sorted(index_levels)
    prices = [index_levels[item] for item in dates]
    vix_values: list[float | None] = []
    fed_values: list[float | None] = []
    last_vix: float | None = None
    last_fed: float | None = None
    for item in dates:
        if item in vix:
            last_vix = vix[item]
        vix_values.append(last_vix)
        fed_values.append(last_fed)
        if item in fed:
            last_fed = fed[item]
    returns = [None] + [prices[index] / prices[index - 1] - 1.0 for index in range(1, len(prices))]
    rows: list[dict[str, object]] = []
    for case_id, (decision_text, title, intro) in cases.items():
        if decision_text not in dates:
            raise RuntimeError(f"FRED series does not contain required target date: {decision_text}")
        decision_index = dates.index(decision_text)
        if decision_index < 30 or decision_index + 1 >= len(dates):
            raise RuntimeError(f"Insufficient history around {decision_text}")
        next_index = decision_index + 1
        for offset, index in enumerate(range(decision_index - 30, decision_index + 1)):
            rows.append(
                {
                    "case_id": case_id,
                    "case_title": title,
                    "case_intro": intro,
                    "decision_date": dates[decision_index],
                    "history_date": dates[index],
                    "history_index": offset,
                    "sp500": round(prices[index], 6),
                    "vix": rounded(vix_values[index], 6),
                    "fed_funds": rounded(fed_values[index], 6),
                    "return_1d": rounded(returns[index]),
                    "return_5d": rounded(pct(prices, index, 5)),
                    "return_20d": rounded(pct(prices, index, 20)),
                    "vol_5d": rounded(sample_volatility(returns, index, 5)),
                    "vol_20d": rounded(sample_volatility(returns, index, 20)),
                    "vix_change_5d": rounded(pct(vix_values, index, 5)),
                    "target_date": dates[next_index],
                    "target_close": round(prices[next_index], 6),
                    "target_return": rounded(returns[next_index]),
                    "target_vix": rounded(vix_values[next_index], 6),
                    "target_direction": "UP" if returns[next_index] >= 0 else "DOWN",
                    "source": f"FRED:{symbol} + FRED:VIXCLS + FRED:DFF",
                    "source_url": "https://fred.stlouisfed.org/",
                }
            )
    return rows


def build() -> list[dict[str, object]]:
    older = {key: value for key, value in CASE_DATES.items() if key.startswith("NM-01") and len(key) == 6}
    modern = {key: value for key, value in CASE_DATES.items() if key not in older}
    return build_series("NASDAQCOM", "NASDAQCOM.csv", older) + build_series("SP500", "sp500_fred.csv", modern)


if __name__ == "__main__":
    result = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    print(f"wrote {len(result)} rows across {len(CASE_DATES)} cases to {OUT}")
