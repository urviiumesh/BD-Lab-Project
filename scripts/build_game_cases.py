"""Build deterministic Night Market cases from public FRED observations.

Each case is 31 observed sessions of one asset (equity index, currency or
crypto) ending at the decision close, plus the hidden next-session target.
Market and macro context (VIX, fed funds, 10-year yield, 2s10s curve, WTI,
inflation, unemployment) is aligned to each observation date using only data
that was plausibly public by then (monthly releases are lagged).

Only Python's standard library is used so WSL setup needs no extra package.
CSV text fields must not contain commas or quotes: the downstream Hadoop and
Pig stages split on raw commas.
"""

from __future__ import annotations

import bisect
import csv
import math
import statistics
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "data" / "game"
OUT = GAME / "case_file.csv"

# code -> (file, FRED column, label)
ASSETS = {
    "SP500": ("sp500_fred.csv", "SP500", "S&P 500"),
    "NASDAQCOM": ("NASDAQCOM.csv", "NASDAQCOM", "Nasdaq Composite"),
    "NIKKEI225": ("NIKKEI225.csv", "NIKKEI225", "Nikkei 225"),
    "DEXJPUS": ("DEXJPUS.csv", "DEXJPUS", "Japanese yen per US dollar"),
    "DEXUSUK": ("DEXUSUK.csv", "DEXUSUK", "US dollars per British pound"),
    "DEXSZUS": ("DEXSZUS.csv", "DEXSZUS", "Swiss francs per US dollar"),
    "DEXTHUS": ("DEXTHUS.csv", "DEXTHUS", "Thai baht per US dollar"),
    "CBBTCUSD": ("CBBTCUSD.csv", "CBBTCUSD", "Bitcoin in US dollars"),
}

# case_id, decision date (last close before the forecast session), asset,
# blind code name, blind teaser. The spoiler-free names are what players see
# until they lock a forecast.
CASES = [
    ("NM-01", "1971-08-13", "NASDAQCOM", "The Sunday Night Address", "A weekend announcement is about to reach a market that has not heard it yet."),
    ("NM-02", "1979-10-05", "NASDAQCOM", "The Saturday Meeting", "Officials met on a weekend and changed how they steer the economy."),
    ("NM-03", "1985-09-20", "DEXJPUS", "The Hotel Agreement", "Five governments met at a hotel. Currency traders have the weekend to digest it."),
    ("NM-04", "1987-10-19", "NASDAQCOM", "Feedback Loops", "A broad sell-off tests whether anyone is left to buy."),
    ("NM-05", "1990-04-02", "NIKKEI225", "The Cracked Mirror", "An asset boom of historic scale shows its first deep crack."),
    ("NM-06", "1992-09-15", "DEXUSUK", "The Fixed Line", "A currency is held inside a band by policy. Speculators are testing it."),
    ("NM-07", "1997-07-01", "DEXTHUS", "The Quiet Peg", "A currency has barely moved for years while reserves quietly drain."),
    ("NM-08", "1998-09-23", "NASDAQCOM", "Forced Selling", "A highly leveraged fund faces distress."),
    ("NM-09", "2000-04-14", "NASDAQCOM", "Growth at Any Price", "A technology-heavy index falls sharply."),
    ("NM-10", "2001-09-10", "NASDAQCOM", "The Long Closure", "Markets are about to be shut for days. What happens when they reopen?"),
    ("NM-11", "2008-09-15", "NASDAQCOM", "Funding Freeze", "A major broker fails."),
    ("NM-12", "2008-09-29", "NASDAQCOM", "Policy Uncertainty", "An emergency rescue bill fails a vote."),
    ("NM-13", "2011-08-05", "NASDAQCOM", "The Grade Change", "A rating decision lands after the close on a Friday."),
    ("NM-14", "2015-01-14", "DEXSZUS", "The Promise Kept", "A central bank has promised something for years. Everyone believes it."),
    ("NM-15", "2016-06-23", "DEXUSUK", "The Night Count", "A national vote is being counted overnight. Polls said one thing."),
    ("NM-16", "2018-02-02", "SP500", "The Calm Trade", "Years of quiet have made a popular strategy look like free money."),
    ("NM-17", "2020-02-20", "SP500", "The Quiet Break", "A long calm has started to bend. Is the next print continuation or a trap?"),
    ("NM-18", "2020-03-09", "SP500", "The Convexity Test", "Volatility is no longer whispering. Decide how much of the shock is already priced."),
    ("NM-19", "2020-03-16", "SP500", "The Air Pocket", "The tape is moving faster than the headline cycle."),
    ("NM-20", "2022-01-04", "SP500", "The Rate Repricing", "A new year; a tighter tape; a benchmark that has stopped drifting quietly."),
    ("NM-21", "2022-02-23", "SP500", "The Overnight Border", "Tension has built for weeks. Something happens while Wall Street sleeps."),
    ("NM-22", "2022-06-13", "SP500", "The Risk-Off Echo", "A sharp down day. Is momentum exhausted or accelerating?"),
    ("NM-23", "2022-09-13", "SP500", "The Hot Print", "A volatility pulse meets a market that was trying to recover."),
    ("NM-24", "2022-11-08", "CBBTCUSD", "The Withdrawal Gate", "A major platform has stopped letting customers withdraw. Rumours are racing."),
    ("NM-25", "2023-03-13", "SP500", "The Bank-Run Reflex", "A sudden volatility spike has entered the tape. Separate fear from follow-through."),
    ("NM-26", "2024-08-05", "SP500", "The Monday Gap", "A risk shock has hit after a quiet stretch. Forecast the first full session after the gap."),
    ("NM-27", "2024-09-19", "SP500", "The Pivot Afterglow", "Rates have shifted and the index is testing a new regime. Do you chase or fade?"),
    ("NM-28", "2025-04-08", "SP500", "The Deadline", "A trade deadline arrives at midnight. The tape has been brutal."),
]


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


class AsOf:
    """Last observation available on or before a date, after a release lag."""

    def __init__(self, series: dict[str, float], lag_days: int = 0):
        self.dates = []
        self.values = []
        pairs = sorted(
            (date.fromisoformat(d) + timedelta(days=lag_days), v) for d, v in series.items()
        )
        for available, value in pairs:
            self.dates.append(available.isoformat())
            self.values.append(value)

    def get(self, day: str) -> float | None:
        position = bisect.bisect_right(self.dates, day) - 1
        return self.values[position] if position >= 0 else None


def yoy(series: dict[str, float]) -> dict[str, float]:
    out = {}
    for d, value in series.items():
        year, month, dd = d.split("-")
        prior = series.get(f"{int(year) - 1:04d}-{month}-{dd}")
        if prior:
            out[d] = (value / prior - 1.0) * 100.0
    return out


def pct(values: list[float | None], index: int, period: int) -> float | None:
    if index < period or values[index] is None or values[index - period] in (None, 0):
        return None
    return values[index] / values[index - period] - 1.0


def sample_volatility(values: list[float | None], index: int, period: int) -> float | None:
    window = [item for item in values[max(0, index - period + 1) : index + 1] if item is not None]
    return statistics.stdev(window) * math.sqrt(252) if len(window) >= 2 else None


def rounded(value: float | None, digits: int = 10) -> float | str:
    return round(value, digits) if value is not None else ""


def build() -> list[dict[str, object]]:
    vix = read_series("vix_fred.csv", "VIXCLS")
    fed = read_series("fed_funds_fred.csv", "DFF")
    ust10 = AsOf(read_series("DGS10.csv", "DGS10"))
    curve = AsOf(read_series("T10Y2Y.csv", "T10Y2Y"))
    wti = AsOf(read_series("DCOILWTICO.csv", "DCOILWTICO"))
    # Monthly releases: CPI arrives roughly 40 days after the month starts (approximate), jobs data early next month.
    inflation = AsOf(yoy(read_series("CPIAUCSL.csv", "CPIAUCSL")), lag_days=40)
    unemployment = AsOf(read_series("UNRATE.csv", "UNRATE"), lag_days=38)
    cache: dict[str, tuple[list[str], list[float]]] = {}
    rows: list[dict[str, object]] = []
    for case_id, decision_text, code, title, intro in CASES:
        filename, column, label = ASSETS[code]
        if code not in cache:
            levels = read_series(filename, column)
            dates = sorted(levels)
            cache[code] = (dates, [levels[d] for d in dates])
        dates, prices = cache[code]
        if decision_text not in dates:
            raise RuntimeError(f"{code} has no observation on {decision_text} ({case_id})")
        decision_index = dates.index(decision_text)
        if decision_index < 30 or decision_index + 1 >= len(dates):
            raise RuntimeError(f"Insufficient history around {decision_text} ({case_id})")
        returns = [None] + [prices[i] / prices[i - 1] - 1.0 for i in range(1, len(prices))]
        # VIX and fed funds are aligned like before: the last known VIX, and
        # the funds rate in force before the observation date.
        vix_dates = sorted(vix)
        fed_dates = sorted(fed)
        vix_asof = AsOf(vix)
        vix_values = [vix_asof.get(d) for d in dates[decision_index - 30 : decision_index + 2]]
        fed_asof = AsOf({d: fed[d] for d in fed_dates})
        window_start = decision_index - 30
        next_index = decision_index + 1
        for offset, index in enumerate(range(window_start, decision_index + 1)):
            day = dates[index]
            prior_day = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
            vix_now = vix_asof.get(day)
            five_back = dates[index - 5]
            vix_then = vix_asof.get(five_back)
            vix_change = (vix_now / vix_then - 1.0) if vix_now and vix_then else None
            rows.append(
                {
                    "case_id": case_id,
                    "case_title": title,
                    "case_intro": intro,
                    "decision_date": dates[decision_index],
                    "history_date": day,
                    "history_index": offset,
                    "sp500": round(prices[index], 6),
                    "vix": rounded(vix_now, 6),
                    "fed_funds": rounded(fed_asof.get(prior_day), 6),
                    "return_1d": rounded(returns[index]),
                    "return_5d": rounded(pct(prices, index, 5)),
                    "return_20d": rounded(pct(prices, index, 20)),
                    "vol_5d": rounded(sample_volatility(returns, index, 5)),
                    "vol_20d": rounded(sample_volatility(returns, index, 20)),
                    "vix_change_5d": rounded(vix_change),
                    "target_date": dates[next_index],
                    "target_close": round(prices[next_index], 6),
                    "target_return": rounded(returns[next_index]),
                    "target_vix": rounded(vix_asof.get(dates[next_index]), 6),
                    "target_direction": "UP" if returns[next_index] >= 0 else "DOWN",
                    "source": f"FRED:{code} + FRED:VIXCLS + FRED:DFF",
                    "source_url": f"https://fred.stlouisfed.org/series/{code}",
                    "asset_code": code,
                    "asset_label": label,
                    "ust10y": rounded(ust10.get(day), 4),
                    "curve_2s10s": rounded(curve.get(day), 4),
                    "wti": rounded(wti.get(day), 4),
                    "cpi_yoy": rounded(inflation.get(day), 4),
                    "unemployment": rounded(unemployment.get(day), 4),
                }
            )
    for row in rows:
        for key, value in row.items():
            if isinstance(value, str) and ("," in value or '"' in value):
                raise RuntimeError(f"Field {key} of {row['case_id']} contains a comma or quote: {value!r}")
    return rows


if __name__ == "__main__":
    result = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    print(f"wrote {len(result)} rows across {len(CASES)} cases to {OUT}")
