"""Data Lab: explore the real FRED series behind the cases."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from app import theme
from app.briefings import CASES
from app.data import SERIES, available_series, load_metrics, load_series, pipeline_ready


def stats(series: pd.Series, kind: str) -> dict:
    out = {"Start": f"{series.index[0]:%Y-%m-%d}", "End": f"{series.index[-1]:%Y-%m-%d}", "First value": f"{series.iloc[0]:,.2f}", "Last value": f"{series.iloc[-1]:,.2f}"}
    out["High"] = f"{series.max():,.2f} ({series.idxmax():%Y-%m-%d})"
    out["Low"] = f"{series.min():,.2f} ({series.idxmin():%Y-%m-%d})"
    if kind == "level" and (series > 0).all():
        returns = series.pct_change().dropna()
        years = (series.index[-1] - series.index[0]).days / 365.25
        out["Total change"] = f"{series.iloc[-1] / series.iloc[0] - 1:+,.1%}"
        if years >= 1:
            out["Annualised change"] = f"{(series.iloc[-1] / series.iloc[0]) ** (1 / years) - 1:+.1%}"
        drawdown = (series / series.cummax() - 1).min()
        out["Deepest drawdown"] = f"{drawdown:.1%}"
        out["Daily volatility (σ)"] = f"{returns.std():.2%}"
        out["Best day"] = f"{returns.max():+.1%} ({returns.idxmax():%Y-%m-%d})"
        out["Worst day"] = f"{returns.min():+.1%} ({returns.idxmin():%Y-%m-%d})"
    return out


def render_datalab() -> None:
    st.caption("Explore the data behind the cases")
    st.title("Data Lab")
    st.write(
        "Every case is built from real public series from the Federal Reserve Bank of St. Louis (FRED). Pick one or two series, zoom into any period, "
        "and look for the patterns the Academy describes: bubbles, pegs, rate cycles, and crashes."
    )
    options = available_series()
    if not options:
        st.error("No FRED snapshots found. Run the data download (scripts/wsl/download_game_data.sh) first.")
        return
    left, right = st.columns([2, 1])
    first = left.selectbox("Main series", options, index=options.index("Nasdaq Composite") if "Nasdaq Composite" in options else 0)
    second = right.selectbox("Compare with (right axis)", ["None"] + [o for o in options if o != first])
    a = load_series(first)
    lo, hi = a.index.min().year, a.index.max().year
    years = st.slider("Years", lo, hi, (max(lo, hi - 30), hi))
    c1, c2, c3 = st.columns(3)
    log = c1.checkbox("Log scale (equal percentages look equal)", value=SERIES[first][2] == "level")
    rebase = c2.checkbox("Rebase both to 100 at the start", value=False, disabled=second == "None")
    reveal = c3.checkbox("Show every case marker (spoilers!)", value=False)

    def window(series):
        return series[(series.index.year >= years[0]) & (series.index.year <= years[1])]

    a_win = window(a)
    if a_win.empty:
        st.warning("No data in that range.")
        return
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    shown_a = a_win / a_win.iloc[0] * 100 if rebase else a_win
    fig.add_trace(go.Scatter(x=shown_a.index, y=shown_a, name=first, line=dict(color=theme.ACCENT, width=1.8)), secondary_y=False)
    b_win = None
    if second != "None":
        b_win = window(load_series(second))
        if not b_win.empty:
            shown_b = b_win / b_win.iloc[0] * 100 if rebase else b_win
            fig.add_trace(go.Scatter(x=shown_b.index, y=shown_b, name=second, line=dict(color=theme.AMBER, width=1.5)), secondary_y=not rebase)
    fig.update_yaxes(type="log" if log and (shown_a > 0).all() else "linear", secondary_y=False)
    # Case markers: only for cases already played unless the player opts in.
    if pipeline_ready():
        gold = load_metrics()
        seen = st.session_state.get("seen_cases", set())
        for case_id, row in gold.iterrows():
            day = pd.Timestamp(row["decision_date"])
            if (reveal or case_id in seen) and a_win.index.min() <= day <= a_win.index.max():
                fig.add_vline(x=day, line_width=1, line_dash="dot", line_color=theme.GREEN)
                fig.add_annotation(x=day, y=1, yref="paper", text=case_id[-2:], showarrow=False, font=dict(color=theme.GREEN, size=11))
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(theme.style_figure(fig, 460), use_container_width=True, config={"displaylogo": False})
    st.caption(SERIES[first][3] + ((" " + SERIES[second][3]) if second != "None" else "") + " Green markers are case decision dates for cases you have played.")

    cols = st.columns(2 if second != "None" and b_win is not None and not b_win.empty else 1)
    cols[0].markdown(f"#### {first}")
    cols[0].table(pd.Series(stats(a_win, SERIES[first][2])).rename("Value"))
    if len(cols) > 1:
        cols[1].markdown(f"#### {second}")
        cols[1].table(pd.Series(stats(b_win, SERIES[second][2])).rename("Value"))
        joined = pd.concat([a_win.pct_change(), b_win.pct_change()], axis=1, join="inner").dropna()
        if len(joined) > 30 and SERIES[first][2] == "level" and SERIES[second][2] == "level":
            st.metric("Correlation of daily moves", f"{joined.corr().iloc[0, 1]:+.2f}")
    with st.expander("Try this"):
        st.markdown(
            "- Nasdaq Composite, 1995–2005, log scale: find the dot-com peak and the long road back.\n"
            "- Nikkei 225, 1980–2026: how long did Japan’s 1989 peak stand?\n"
            "- Fed funds rate with Inflation: what happened to rates after inflation took off in the 1970s?\n"
            "- Yen per US dollar and Nikkei 225: did the 1985 Plaza Accord yen surge feed the late-1980s boom?\n"
            "- Thai baht per US dollar: spot the peg and the break.\n"
            "- 10-year yield minus 2-year yield below zero: which recessions followed?"
        )
