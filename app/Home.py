from pathlib import Path
from math import isfinite

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

DATA = Path(__file__).resolve().parents[1] / "data" / "game"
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
    cases = sorted(gold.index.unique())
    state = st.session_state
    for key, default in dict(case=0, attempt=0, score=0, streak=0, result=None, played=set()).items():
        state.setdefault(key, default)
    case_id = cases[state.case]
    rows = tape[tape.case_id == case_id].sort_values("history_index")
    clues = gold.loc[case_id]
    last = float(clues.sp500)
    st.caption(f"CASE {state.case + 1:02d} OF {len(cases):02d}  /  {state.score} POINTS  /  STREAK {state.streak}")
    st.title(clues.case_title)
    st.write(clues.case_intro)
    st.caption(f"Evidence through {clues.decision_date} · Forecast the next trading session’s S&P 500 close.")
    a,b,c,d = st.columns(4)
    a.metric("Last close", f"{last:,.2f}")
    b.metric("5-session return", f"{clues.return_5d:+.2%}")
    c.metric("VIX close", f"{clues.vix:.2f}")
    d.metric("Fed funds rate", f"{clues.fed_funds:.2f}%")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.73,.27], vertical_spacing=.08)
    fig.add_trace(go.Scatter(x=rows.history_date,y=rows.sp500,name="S&P 500 close",line=dict(color="#64dcff",width=3)),row=1,col=1)
    fig.add_trace(go.Bar(x=rows.history_date,y=rows.vix,name="VIX",marker_color="#eab166"),row=2,col=1)
    if state.result:
        guess, points, hit = state.result
        for label,value,color in [("Actual",clues.target_close,"#7fe1b5"),("Your call",guess,"#f5b67a")]:
            fig.add_trace(go.Scatter(x=[clues.decision_date,clues.target_date],y=[last,value],name=label,mode="lines+markers",line=dict(color=color,dash="dot")),row=1,col=1)
    fig.update_layout(template="plotly_dark",paper_bgcolor="#101927",plot_bgcolor="#101927",height=380,margin=dict(l=45,r=20,t=45,b=25),hovermode="x unified",legend=dict(orientation="h",y=1.13))
    st.plotly_chart(fig,use_container_width=True)
    with st.expander("Open the analyst notes"):
        st.write(f"Over {int(clues.history_rows)} sessions the index traded between {clues.history_low:,.2f} and {clues.history_high:,.2f}. Average VIX was {clues.average_vix:.2f}.")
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
        baseline = abs(last - clues.target_close)
        st.write(f"Your signed error was {guess - clues.target_close:+,.2f} points. Direction bonus: {'+20' if hit else '0'}. A flat forecast would have missed by {baseline:,.2f} points.")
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
    st.caption("Historical data from [FRED](https://fred.stlouisfed.org/series/SP500) · S&P 500, VIX and effective federal funds rate")


play()
