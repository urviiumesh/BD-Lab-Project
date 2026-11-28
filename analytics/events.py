from __future__ import annotations

import pandas as pd


def align_event_to_session(event_time: str | pd.Timestamp, sessions: pd.DatetimeIndex, close_hour: int = 16) -> pd.Timestamp:
    if len(sessions) == 0:
        raise ValueError("sessions cannot be empty")
    event = pd.Timestamp(event_time)
    if event.tzinfo is None:
        event = event.tz_localize("UTC")
    sessions = pd.DatetimeIndex(pd.to_datetime(sessions, utc=True)).sort_values()
    same_day = sessions.normalize() == event.normalize()
    if same_day.any() and event.hour < close_hour:
        return sessions[same_day][0]
    later = sessions[sessions > event]
    return later[0] if len(later) else sessions[-1]


def event_study(prices: pd.Series, event_time: str | pd.Timestamp, pre: int = 5, post: int = 10, benchmark: pd.Series | None = None) -> pd.DataFrame:
    series = pd.to_numeric(prices, errors="coerce").dropna().sort_index()
    if not isinstance(series.index, pd.DatetimeIndex):
        series.index = pd.to_datetime(series.index, utc=True)
    sessions = pd.DatetimeIndex(series.index)
    event_session = align_event_to_session(event_time, sessions)
    returns = series.pct_change()
    position = sessions.get_loc(event_session)
    lo, hi = max(0, position - pre), min(len(series), position + post + 1)
    result = pd.DataFrame({"price": series.iloc[lo:hi], "return": returns.iloc[lo:hi]})
    result["relative_day"] = range(lo - position, hi - position)
    result["event_session"] = event_session
    if benchmark is not None:
        bench = benchmark.copy()
        bench.index = pd.to_datetime(bench.index, utc=True)
        bench = bench.reindex(result.index).ffill()
        result["abnormal_return"] = result["return"] - bench.pct_change()
    return result
