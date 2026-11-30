from pathlib import Path
from math import isfinite
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.briefings import BACKGROUND, CASES, QUESTIONS, TERMS
from app.academy import render_academy

DATA = ROOT / "data" / "game"
st.set_page_config(page_title="Night Market", layout="wide")
st.markdown("""
<style>
.block-container {max-width:1280px;padding-top:2.65rem;font-variant-numeric:tabular-nums}
.stApp, [data-testid=stHeader] {background:#171921}
[data-testid=stSidebar] {background:#21242e}
h1 {font-family:Georgia,serif!important;font-size:clamp(2rem,3.5vw,2.85rem)!important;font-weight:400!important;letter-spacing:-.035em;padding-block:.15rem .35rem!important}
.sidebar-wordmark {font-family:Georgia,serif;font-size:1.45rem;line-height:1.15;white-space:nowrap}
[data-testid=stCaptionContainer] p {color:#adaebd}
[data-testid=stMetric] {border-top:1px solid #454858;padding-top:.65rem}
[data-testid=stMetricValue] {font-size:clamp(1rem,2vw,1.45rem)}
[data-testid=stForm] {background:#21242e;border-radius:6px}
button[kind=primary], button[kind=primaryFormSubmit] {color:#171921}
:focus-visible {outline:2px solid #bdb2ed;outline-offset:3px}
</style>
""", unsafe_allow_html=True)


def padded_range(values):
    values = list(values)
    if not values:
        return None
    lower, upper = min(values), max(values)
    padding = max((upper - lower) * .12, abs(upper) * .001, .01)
    return [lower - padding, upper + padding]


def assess(guess, actual, last):
    error = abs(guess / actual - 1)
    points = next((score for band, score in [(.005,100),(.01,80),(.02,55),(.04,25)] if error < band), 0)
    hit = (guess - last) * (actual - last) > 0
    return points + 20 * hit, hit


def play():
    try:
        tape = pd.read_csv(DATA / "case_file.csv")
        gold = pd.read_csv(DATA / "derived" / "spark_metrics.csv").set_index("case_id")
    except FileNotFoundError:
        st.error("Build the historical case deck with scripts/run_game_pipeline_wsl.ps1, then reload.")
        return
    cases = gold.sort_values("decision_date").index.tolist()
    state = st.session_state
    for key, default in dict(case=0, attempt=0, score=0, streak=0, result=None, played=set()).items():
        state.setdefault(key, default)
    case_id = cases[state.case]
    rows = tape[tape.case_id == case_id].sort_values("history_index")
    clues = gold.loc[case_id]
    index_name = "Nasdaq Composite" if "NASDAQCOM" in clues.source else "S&P 500"
    event, headlines, downside, upside, term, sources = CASES[case_id]
    last = float(clues.sp500)
    st.caption(f"Case {state.case + 1} of {len(cases)}  ·  {state.score} points  ·  Streak {state.streak}")
    st.title(f"Case file {state.case + 1:02d}")
    st.write(f"You’re at the market close. Read the news and forecast the {index_name} close for the next session.")
    chart, forecast = st.columns([2.15, 1], gap="large")
    st.subheader("Case briefing")
    with st.expander("News available at the decision close", expanded=True):
        for headline in headlines:
            st.markdown(f"- {headline}")
        st.markdown("**Why this matters**")
        st.write(BACKGROUND[case_id])
        st.markdown(f"**Investigation prompt:** {QUESTIONS[case_id]}")
    with st.expander("Weigh the opposing interpretations"):
        lens = st.radio("Read an interpretation", ["Why it could fall", "Why it could rise"], horizontal=True, key=f"lens_{case_id}")
        st.write(downside if lens == "Why it could fall" else upside)
    with st.expander("Beginner notes and move calculator"):
        glossary = {**TERMS, term[0]: term[1]}
        topic = st.selectbox("Explain a term", list(glossary), key=f"term_{case_id}")
        st.write(glossary[topic])
        change = st.slider("Try a hypothetical move (%)", -10.0, 10.0, 0.0, 0.5, key=f"move_{case_id}")
        st.write(f"A {change:+.1f}% move from {last:,.2f} would put the index at **{last * (1 + change / 100):,.2f}**.")
    rows = rows.assign(session=rows.history_index - rows.history_index.max())
    chart.subheader("Market tape")
    plot = chart.container()
    comparison, timeframe = chart.columns(2)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.73,.27], vertical_spacing=.08)
    fig.add_trace(go.Scatter(x=rows.session,y=rows.sp500,name=f"{index_name} close",line=dict(color="#bdb2ed",width=2.5)),row=1,col=1)
    exhibit = comparison.selectbox(
        "Compare the index with", ["VIX", "10-year Treasury yield", "WTI crude oil"],
        index=int(rows.vix.isna().all()), key=f"exhibit_{case_id}",
    )
    windows = {"5 sessions": 5, "15 sessions": 15, "Full window": len(rows)}
    window = timeframe.radio("Chart range", list(windows), index=2, horizontal=True)
    visible = rows.session >= 1 - windows[window]
    fig.update_yaxes(range=padded_range(rows.loc[visible, "sp500"]), row=1, col=1)
    if exhibit == "VIX":
        context = rows.vix
    else:
        code = {"10-year Treasury yield": "DGS10", "WTI crude oil": "DCOILWTICO"}[exhibit]
        path = DATA / f"{code}.csv"
        if path.exists():
            series = pd.read_csv(path).set_index("observation_date")[code]
            context = pd.to_numeric(rows.history_date.map(series), errors="coerce")
        else:
            context = pd.Series(index=rows.index, dtype=float)
    if context.notna().any():
        fig.add_trace(go.Scatter(x=rows.session,y=context,name=exhibit,line=dict(color="#eab166")),row=2,col=1)
        fig.update_yaxes(range=padded_range(context[visible].dropna()), row=2, col=1)
    else:
        chart.caption(f"{exhibit} has no observations for this case.")
    fig.update_xaxes(range=[1 - windows[window] - .25, 1.25 if state.result else .25])
    fig.update_xaxes(title_text="Trading sessions from the decision close", row=2, col=1)
    if state.result:
        guess, points, hit = state.result
        fig.update_yaxes(range=padded_range([*rows.loc[visible, "sp500"], clues.target_close, guess]), row=1, col=1)
        for label,value,color in [("Actual",clues.target_close,"#7fe1b5"),("Your call",guess,"#f5b67a")]:
            fig.add_trace(go.Scatter(x=[0,1],y=[last,value],name=label,mode="lines+markers",line=dict(color=color,dash="dot")),row=1,col=1)
    fig.update_layout(template="plotly_dark",paper_bgcolor="#171921",plot_bgcolor="#171921",font_color="#f2eff5",height=370,margin=dict(l=12,r=12,t=52,b=10),hovermode="x unified",legend=dict(orientation="h",y=1.16))
    fig.update_xaxes(gridcolor="#303340", zerolinecolor="#535669")
    fig.update_yaxes(gridcolor="#303340", zerolinecolor="#535669")
    plot.plotly_chart(fig,use_container_width=True,config={"displaylogo": False, "scrollZoom": False})
    a, b = chart.columns(2)
    c, d = chart.columns(2)
    a.metric("Last close", f"{last:,.2f}")
    b.metric("5-session return", f"{clues.return_5d:+.2%}")
    c.metric("VIX close", "Unavailable" if pd.isna(clues.vix) else f"{clues.vix:.2f}")
    d.metric("Prior fed funds rate", f"{clues.fed_funds:.2f}%")
    with chart.expander("Analyst notes"):
        st.write(f"Over {int(clues.history_rows)} sessions the index closed between {clues.history_low:,.2f} and {clues.history_high:,.2f}.")
        st.write("VIX reflects expected volatility. A higher reading suggests a wider range of potential moves and gives no direction by itself.")
    if state.result is None:
        forecast.subheader("Your forecast")
        forecast.write("Use the news and the recent trading range to estimate the next close.")
        with forecast.form(f"forecast_{state.attempt}"):
            raw = st.text_input("Type the next close in index points",placeholder=f"{last:,.2f}")
            submit = st.form_submit_button("Lock prediction",type="primary")
        if submit:
            try:
                guess = float(raw.strip().replace(",",""))
                if not isfinite(guess) or guess <= 0:
                    raise ValueError
            except ValueError:
                forecast.error("Enter a positive number in index points.")
            else:
                points,hit = assess(guess,clues.target_close,last)
                if case_id not in state.played:
                    state.score += points
                    state.streak = state.streak + 1 if points >= 55 else 0
                    state.played.add(case_id)
                state.result = guess,points,hit
                st.rerun()
    else:
        guess,points,hit = state.result
        forecast.subheader("Outcome")
        forecast.metric("Next close", f"{clues.target_close:,.2f}", f"{points} points", delta_color="off")
        forecast.markdown(f"**{event}**")
        forecast.caption(f"Decision close: {clues.decision_date} · Actual close: {clues.target_date}")
        for index, source in enumerate(sources, 1):
            forecast.markdown(f"[Read original release {index}]({source})")
        forecast.caption("The next-session move alone cannot establish what caused it.")
        baseline = abs(last - clues.target_close)
        forecast.write(f"Your signed error was {guess - clues.target_close:+,.2f} points. Direction bonus: {'+20' if hit else '0'}. A flat forecast would have missed by {baseline:,.2f} points.")
        if not hit or abs(guess / clues.target_close - 1) >= .005:
            assumed_move = guess / last - 1
            typical_move = rows.return_1d.abs().median()
            if abs(assumed_move) > 2 * typical_move:
                hint = f"You called for a {assumed_move:+.1%} move. The median daily swing was {typical_move:.1%}. Look for evidence strong enough to justify a move that large."
            elif not hit:
                hint = "Your direction differed from the outcome. Compare the last two closes and ask whether the headline had already moved prices. Read the opposite interpretation before replaying."
            else:
                hint = "You had the direction. Compare the last five sessions’ swings to see how much room you gave the move."
            forecast.info(f"Hint for your next forecast: {hint}")
        if forecast.button("Next case" if state.case < len(cases)-1 else "Start a new run",type="primary",use_container_width=True):
            state.case = (state.case+1) % len(cases)
            if state.case == 0:
                state.score,state.streak,state.played = 0,0,set()
            state.result = None
            state.attempt += 1
            st.rerun()
        if forecast.button("Replay this case",use_container_width=True):
            state.result = None
            state.attempt += 1
            st.rerun()
    st.caption("Historical observations from FRED. Market and macro series are aligned by observation date.")


st.sidebar.markdown('<div class="sidebar-wordmark">Night Market</div>', unsafe_allow_html=True)
page = st.sidebar.radio("Explore Night Market", ["Case files", "Finance Academy"], label_visibility="collapsed")
if page == "Finance Academy":
    render_academy()
else:
    play()
