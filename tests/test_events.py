import pandas as pd

from analytics.events import align_event_to_session, event_study


def test_after_close_event_moves_to_next_session():
    sessions = pd.date_range("2024-01-02", periods=3, freq="D", tz="UTC")
    assert align_event_to_session("2024-01-02 18:00Z", sessions) == sessions[1]


def test_event_study_has_relative_trading_days():
    index = pd.date_range("2024-01-01", periods=7, freq="D", tz="UTC")
    prices = pd.Series(range(100, 107), index=index)
    result = event_study(prices, "2024-01-04 12:00Z", pre=2, post=2)
    assert result["relative_day"].tolist() == [-2, -1, 0, 1, 2]
    assert result["event_session"].nunique() == 1
