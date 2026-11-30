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
.stApp {background:radial-gradient(ellipse at top right,#132b38,#090e19 56%);color:#edf2f8}
h1,h2,h3,label,p {color:#edf2f8!important}
[data-testid=stMetric] {padding:14px;background:#131f30;border:1px solid #31485b;border-radius:8px}
[data-testid=stCaptionContainer] p {color:#a7bfd2!important}
.block-container {max-width:1100px;padding-top:3rem}
</style>
""", unsafe_allow_html=True)


def assess(guess, actual, last):
    error = abs(guess / actual - 1)
    points = next((score for band, score in [(.005,100),(.01,80),(.02,55),(.04,25)] if error < band), 0)
    hit = (guess - last) * (actual - last) > 0
    return points + 20 * hit, hit


def play():
    st.caption("FINSCOPE / NIGHT MARKET")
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
    st.caption(f"CASE {state.case + 1:02d} OF {len(cases):02d}  /  {state.score} POINTS  /  STREAK {state.streak}")
    st.title(f"Case file {state.case + 1:02d}")
    st.write(f"You’re at the market close. Read the news and forecast the {index_name} close for the next session.")
    with st.container(border=True):
        st.subheader("The news desk")
        for headline in headlines:
            st.markdown(f"- {headline}")
        st.markdown("**Why this matters**")
        st.write(BACKGROUND[case_id])
        lens = st.radio("Try an interpretation", ["Why it could fall", "Why it could rise"], horizontal=True, key=f"lens_{case_id}")
        st.info(downside if lens == "Why it could fall" else upside)
        st.markdown(f"**Investigation prompt:** {QUESTIONS[case_id]}")
    with st.expander("First time? Open the beginner guide", expanded=state.result is None):
        glossary = {**TERMS, term[0]: term[1]}
        topic = st.selectbox("Explain a term", list(glossary), key=f"term_{case_id}")
        st.write(glossary[topic])
        change = st.slider("Try a hypothetical move (%)", -10.0, 10.0, 0.0, 0.5, key=f"move_{case_id}")
        st.write(f"A {change:+.1f}% move from {last:,.2f} would put the index at **{last * (1 + change / 100):,.2f}**.")
    rows = rows.assign(session=rows.history_index - rows.history_index.max())
    a,b,c,d = st.columns(4)
    a.metric("Last close", f"{last:,.2f}")
    b.metric("5-session return", f"{clues.return_5d:+.2%}")
    c.metric("VIX close", "Unavailable" if pd.isna(clues.vix) else f"{clues.vix:.2f}")
    d.metric("Prior fed funds rate", f"{clues.fed_funds:.2f}%")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.73,.27], vertical_spacing=.08)
    fig.add_trace(go.Scatter(x=rows.session,y=rows.sp500,name=f"{index_name} close",line=dict(color="#64dcff",width=3)),row=1,col=1)
    exhibit = st.selectbox("Compare the index with", ["VIX", "10-year Treasury yield", "WTI crude oil"])
    if exhibit == "VIX":
        context = rows.vix
    else:
        code = {"10-year Treasury yield": "DGS10", "WTI crude oil": "DCOILWTICO"}[exhibit]
        path = DATA / f"{code}.csv"
        if path.exists():
            series = pd.read_csv(path).set_index("observation_date")[code]
            context = pd.to_numeric(rows.history_date.map(series), errors="coerce")
        else:
            context = pd.Series(dtype=float)
    if context.notna().any():
        fig.add_trace(go.Scatter(x=rows.session,y=context,name=exhibit,line=dict(color="#eab166")),row=2,col=1)
    else:
        st.caption(f"{exhibit} has no observations for this window.")
    fig.update_xaxes(title_text="Trading sessions relative to the decision close", row=2, col=1)
    if state.result:
        guess, points, hit = state.result
        for label,value,color in [("Actual",clues.target_close,"#7fe1b5"),("Your call",guess,"#f5b67a")]:
            fig.add_trace(go.Scatter(x=[0,1],y=[last,value],name=label,mode="lines+markers",line=dict(color=color,dash="dot")),row=1,col=1)
    fig.update_layout(template="plotly_dark",paper_bgcolor="#101927",plot_bgcolor="#101927",height=380,margin=dict(l=45,r=20,t=45,b=25),hovermode="x unified",legend=dict(orientation="h",y=1.13))
    st.plotly_chart(fig,use_container_width=True)
    with st.expander("Open the analyst notes"):
        st.write(f"Over {int(clues.history_rows)} sessions the index closed between {clues.history_low:,.2f} and {clues.history_high:,.2f}.")
        st.write("VIX reflects expected volatility. A higher reading suggests a wider range of potential moves and gives no direction by itself.")
    if state.result is None:
        with st.form(f"forecast_{state.attempt}"):
            raw = st.text_input("Type the next close in index points",placeholder=f"{last:,.2f}")
            submit = st.form_submit_button("Lock prediction",type="primary")
        if submit:
            try:
                guess = float(raw.strip().replace(",",""))
                if not isfinite(guess) or guess <= 0:
                    raise ValueError
            except ValueError:
                st.error("Enter a positive number in index points.")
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
        st.subheader(f"Next close: {clues.target_close:,.2f} · {points} points")
        st.markdown(f"**Event revealed: {event}**")
        st.caption(f"Decision close: {clues.decision_date} · Actual close: {clues.target_date}")
        for index, source in enumerate(sources, 1):
            st.markdown(f"[Read the original release {index}]({source})")
        st.caption("The briefing gives historical context. The next-session move alone cannot establish what caused it.")
        baseline = abs(last - clues.target_close)
        st.write(f"Your signed error was {guess - clues.target_close:+,.2f} points. Direction bonus: {'+20' if hit else '0'}. A flat forecast would have missed by {baseline:,.2f} points.")
        if not hit or abs(guess / clues.target_close - 1) >= .005:
            assumed_move = guess / last - 1
            typical_move = rows.return_1d.abs().median()
            if abs(assumed_move) > 2 * typical_move:
                hint = f"You called for a {assumed_move:+.1%} move. The median daily swing was {typical_move:.1%}. Look for evidence strong enough to justify a move that large."
            elif not hit:
                hint = "Your direction differed from the outcome. Compare the last two closes and ask whether the headline had already moved prices. Read the opposite interpretation before replaying."
            else:
                hint = "You had the direction. Compare the last five sessions’ swings to see how much room you gave the move."
            st.info(f"Hint for your next forecast: {hint}")
        a,b = st.columns(2)
        if a.button("Next case" if state.case < len(cases)-1 else "Start a new run",type="primary"):
            state.case = (state.case+1) % len(cases)
            if state.case == 0:
                state.score,state.streak,state.played = 0,0,set()
            state.result = None
            state.attempt += 1
            st.rerun()
        if b.button("Replay this case"):
            state.result = None
            state.attempt += 1
            st.rerun()
    st.caption("Historical observations from FRED. Market and macro series are aligned by observation date.")


page = st.sidebar.radio("Explore Night Market", ["Case files", "Finance Academy"])
if page == "Finance Academy":
    render_academy()
else:
    play()
