"""The Night Market case room: start screen, case play, debrief and run summary."""

from __future__ import annotations

import random
from math import isnan

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from app import engine, theme
from app.briefings import ASSETS, CASES, QUESTIONS, TERMS
from app.data import load_metrics, load_tape, pipeline_ready

EXHIBITS = {
    "VIX (expected volatility)": "vix",
    "10-year Treasury yield (%)": "ust10y",
    "Yield curve, 10y minus 2y (%)": "curve_2s10s",
    "WTI crude oil ($ a barrel)": "wti",
    "Fed funds rate (%)": "fed_funds",
    "Inflation, CPI year on year (%)": "cpi_yoy",
    "Unemployment rate (%)": "unemployment",
}
EXHIBIT_NOTES = {
    "vix": "The VIX is the market’s own estimate of near-term swings. High readings mean wide ranges of outcomes, with no direction implied.",
    "ust10y": "The 10-year yield is what the government pays to borrow for a decade. It moves opposite to bond prices and drives mortgage and corporate borrowing costs.",
    "curve_2s10s": "The gap between 10-year and 2-year yields. Below zero the curve is inverted, which has often come before recessions.",
    "wti": "US benchmark crude. Oil feeds into fuel, transport and inflation, and affects energy companies and their lenders.",
    "fed_funds": "The central bank’s overnight policy rate. Higher rates make borrowing dearer and tend to cool spending.",
    "cpi_yoy": "Annual consumer price inflation as known at that date. Monthly releases arrive with a lag.",
    "unemployment": "Share of people looking for work who cannot find it, as known at that date.",
}


# ───────────────────────── state ─────────────────────────

def init_state() -> None:
    defaults = dict(
        run=None, results={}, score=0, streak=0, result=None, attempt=0, hints=0, quiz={},
        tape={}, badges=set(), seen_cases=set(),
        profile=dict(xp=0, tape_correct=0, quiz_correct=0, lessons=set(), lesson_quiz={}),
    )
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def add_xp(amount: int) -> None:
    st.session_state.profile["xp"] += amount


def refresh_badges() -> None:
    state = st.session_state
    earned = engine.earned_badges(list(state.results.values()), state.profile)
    for key in sorted(earned - state.badges):
        name, why = engine.BADGES[key]
        st.toast(f"Badge unlocked: {name}", icon="🏅")
    state.badges |= earned


def start_run(order: list[str], mode: str) -> None:
    state = st.session_state
    state.run = dict(order=order, pos=0, mode=mode)
    state.results, state.score, state.streak = {}, 0, 0
    state.result, state.hints, state.attempt = None, 0, state.attempt + 1


def fmt(value: float, decimals: int) -> str:
    return f"{value:,.{decimals}f}"


# ───────────────────────── start screen ─────────────────────────

def start_screen(gold: pd.DataFrame) -> None:
    state = st.session_state
    st.caption("A game of financial instinct, evidence and pattern recognition")
    st.title("Night Market")
    st.write(
        "You are an analyst on the night desk. Each case file gives you 31 real market closes, the news that was public at the time, "
        "and a question: **where will the next close be?** The dates and the event are hidden until you lock your forecast. "
        "Afterwards you get the real story, why prices moved, and a concept check, so you learn the finance behind the headline."
    )
    cases = gold.index.tolist()
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        st.subheader("Choose a run")
        mode = st.radio(
            "Mode",
            ["Campaign: all 28 cases in chronological order", "Quick run: 8 random cases", "Chapter: one era of financial history", "Single case"],
            label_visibility="collapsed",
        )
        order = list(cases)
        if mode.startswith("Quick"):
            seed = st.session_state.get("quick_seed", 0)
            order = random.Random(seed).sample(cases, 8)
            if st.button("Reshuffle"):
                st.session_state.quick_seed = seed + 1
                st.rerun()
            st.caption("Eight randomly chosen cases, shown in the order of play. Dates stay hidden.")
        elif mode.startswith("Chapter"):
            eras = list(dict.fromkeys(CASES[c]["era"] for c in cases))
            era = st.selectbox("Chapter", eras)
            order = [c for c in cases if CASES[c]["era"] == era]
            st.caption(f"{len(order)} cases in this chapter.")
        elif mode.startswith("Single"):
            labels = {f"{c[-2:]} · {gold.loc[c, 'case_title']} ({gold.loc[c, 'asset_label']})": c for c in cases}
            order = [labels[st.selectbox("Case", list(labels))]]
        if st.button("Start", type="primary", use_container_width=True):
            start_run(order, mode.split(":")[0])
            st.rerun()
        with st.expander("How scoring works"):
            st.markdown(
                "- **Accuracy (0–100):** your error compared with the real move. If the market moved 5% and you were off by 0.5%, you captured 90% of it. "
                "On quiet days the yardstick is the typical daily move, so a flat forecast is fine when nothing happens and worth nothing when something does.\n"
                "- **Direction (+20):** your number was on the right side of the last close.\n"
                "- **Calibration (−25 to +25):** you state how sure you are of the direction. Being confident and right earns the most. Being confident and wrong costs. "
                "Choosing 50% is the safe way to say you do not know.\n"
                "- **Hints:** each costs 5 points. They teach rather than reveal the answer.\n"
                "- **XP:** tape-reading questions, concept checks and Academy quizzes earn experience that raises your rank."
            )
    with right:
        st.subheader("The case library")
        eras = list(dict.fromkeys(CASES[c]["era"] for c in cases))
        for era in eras:
            numeral, name = era.split(" · ", 1)
            members = [c for c in cases if CASES[c]["era"] == era]
            played = [c for c in members if c in state.seen_cases]
            pills = "".join(
                f'<span class="nm-pill{" on" if c in state.seen_cases else ""}">{c[-2:]} · {ASSETS[gold.loc[c, "asset_code"]]["label"].split(" per ")[0]}</span>'
                for c in members
            )
            heading = name if played else "Hidden until you play a case"
            st.markdown(
                f'<div class="nm-card"><div class="nm-kicker">Chapter {numeral}</div><h4>{heading}</h4>{pills}'
                f'<div style="color:#adaebd;font-size:.85rem;margin-top:.35rem">{len(played)} of {len(members)} played</div></div>',
                unsafe_allow_html=True,
            )


# ───────────────────────── chart ─────────────────────────

def padded_range(values):
    values = [v for v in values if v == v]
    if not values:
        return None
    lower, upper = min(values), max(values)
    padding = max((upper - lower) * 0.12, abs(upper) * 0.001, 0.01)
    return [lower - padding, upper + padding]


def build_chart(rows: pd.DataFrame, exhibit_label: str, window_len: int, meta: dict, last: float, sigma: float, result: dict | None, target_close: float):
    rows = rows.assign(session=rows.history_index - rows.history_index.max())
    visible = rows.session >= 1 - window_len
    column = EXHIBITS[exhibit_label]
    context = rows[column]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.73, 0.27], vertical_spacing=0.08)
    fig.add_trace(go.Scatter(x=rows.session, y=rows.sp500, name=meta["label"], line=dict(color=theme.ACCENT, width=2.5)), row=1, col=1)
    if context.notna().any():
        fig.add_trace(go.Scatter(x=rows.session, y=context, name=exhibit_label, line=dict(color=theme.AMBER)), row=2, col=1)
        fig.update_yaxes(range=padded_range(context[visible].dropna()), row=2, col=1)
    ys = list(rows.loc[visible, "sp500"])
    if result:
        for label, value, color in [("Actual", target_close, theme.GREEN), ("Your call", result["guess"], "#f5b67a")]:
            fig.add_trace(go.Scatter(x=[0, 1], y=[last, value], name=label, mode="lines+markers", line=dict(color=color, dash="dot")), row=1, col=1)
        for k, opacity, name in [(2, 0.18, "±2 typical moves"), (1, 0.4, "±1 typical move")]:
            fig.add_trace(go.Scatter(x=[1, 1], y=[last * (1 - k * sigma), last * (1 + k * sigma)], mode="lines", name=name,
                                     line=dict(color=theme.INK, width=7 if k == 1 else 3), opacity=opacity), row=1, col=1)
        ys += [target_close, result["guess"], last * (1 - 2 * sigma), last * (1 + 2 * sigma)]
    fig.update_yaxes(range=padded_range(ys), row=1, col=1)
    fig.update_xaxes(range=[1 - window_len - 0.25, 1.25 if result else 0.25])
    fig.update_xaxes(title_text="Sessions from the decision close", row=2, col=1)
    return theme.style_figure(fig)


# ───────────────────────── case room ─────────────────────────

def case_room(gold: pd.DataFrame, tape: pd.DataFrame) -> None:
    state = st.session_state
    run = state.run
    case_id = run["order"][run["pos"]]
    content = CASES[case_id]
    clues = gold.loc[case_id]
    rows = tape[tape.case_id == case_id]
    meta = ASSETS[clues.asset_code]
    dec = meta["decimals"]
    last, sigma = float(clues.sp500), float(clues.daily_sigma)
    target = float(clues.target_close)
    revealed = state.result is not None
    level, rank, _, _ = engine.level_for(state.profile["xp"])

    st.caption(f"Case {run['pos'] + 1} of {len(run['order'])}  ·  {state.score} points  ·  Streak {state.streak}  ·  {rank}")
    st.progress(run["pos"] / len(run["order"]))
    st.title(f"Case file {case_id[-2:]}" + (f" · {content['title']}" if revealed else f" · {clues.case_title}"))
    if revealed:
        st.caption(f"{content['era']}  ·  Decision close {clues.decision_date}  ·  Forecast session {clues.target_date}")
    else:
        st.write(clues.case_intro)
    st.markdown(f"**Asset:** {meta['label']}  ·  **Forecast unit:** {meta['unit']}")

    chart_col, forecast_col = st.columns([2.15, 1], gap="large")

    # chart
    chart_col.subheader("Market tape")
    exhibit_options = [label for label, col in EXHIBITS.items() if rows[col].notna().any()]
    exhibit_col, range_col = chart_col.columns(2)
    exhibit = exhibit_col.selectbox("Compare the price with", exhibit_options, key=f"exhibit_{case_id}")
    windows = {"5 sessions": 5, "15 sessions": 15, "Full window": len(rows)}
    window = range_col.radio("Chart range", list(windows), index=2, horizontal=True, key=f"win_{case_id}")
    fig = build_chart(rows, exhibit, windows[window], meta, last, sigma, state.result, target)
    chart_col.plotly_chart(fig, use_container_width=True, config={"displaylogo": False, "scrollZoom": False})
    chart_col.caption(EXHIBIT_NOTES[EXHIBITS[exhibit]])

    m1, m2, m3, m4 = chart_col.columns(4)
    m1.metric("Last close", fmt(last, dec))
    m2.metric("5-session return", f"{clues.return_5d:+.2%}")
    m3.metric("Typical daily move", f"{sigma:.2%}")
    m4.metric("Last move vs typical", f"{clues.move_z:+.1f}×")

    # forecast column
    if not revealed:
        forecast_col.subheader("Your forecast")
        forecast_col.write("Use the news, the tape and the context to estimate the next close.")
        revealed_hints = engine.hints(last, sigma, content["question"], meta["unit"], dec)
        for index in range(state.hints):
            forecast_col.info(f"**{engine.HINT_TITLES[index]}**\n\n{revealed_hints[index]}")
        if state.hints < 3 and forecast_col.button(f"Reveal a hint (−{engine.HINT_COST} points)", key=f"hint_{state.attempt}"):
            state.hints += 1
            st.rerun()
        with forecast_col.form(f"forecast_{state.attempt}"):
            raw = st.text_input(f"Type the next close ({meta['unit']})", placeholder=fmt(last, dec))
            confidence = st.slider("How sure are you of the direction (up or down)?", 50, 100, 60, 5, format="%d%%",
                                   help="50% means a coin flip. Confidence that proves wrong costs points.")
            submit = st.form_submit_button("Lock prediction", type="primary")
        if submit:
            try:
                guess = engine.parse_guess(raw)
            except ValueError:
                forecast_col.error(f"Enter a positive number in {meta['unit']}.")
            else:
                result = engine.assess(guess, target, last, sigma, confidence / 100, state.hints)
                prior = float(clues.return_1d)
                result.update(case_id=case_id, prior_move=prior, prior_z=float(clues.move_z),
                              reversal=(guess - last) * prior < 0)
                if case_id not in state.results:
                    state.results[case_id] = result
                    state.score += result["points"]
                    state.streak = state.streak + 1 if result["accuracy"] >= 55 else 0
                    add_xp(round(result["points"] / 5))
                state.seen_cases.add(case_id)
                state.result = result
                refresh_badges()
                st.rerun()
    else:
        outcome(forecast_col, state.result, clues, content, meta, case_id, gold, run)

    # briefing / debrief
    st.divider()
    if not revealed:
        briefing_tabs(clues, content, meta, last, case_id, rows)
    else:
        debrief_tabs(clues, content, meta, case_id, state.result)


def outcome(col, result: dict, clues, content: dict, meta: dict, case_id: str, gold: pd.DataFrame, run: dict) -> None:
    state = st.session_state
    dec = meta["decimals"]
    col.subheader("Outcome")
    col.metric("Next close", fmt(result["actual"], dec), f"{result['actual_pct']:+.2%} from the last close", delta_color="off")
    col.metric("Your forecast", fmt(result["guess"], dec), f"{result['call_pct']:+.2%}", delta_color="off")
    col.markdown(
        f"| Component | Points |\n|---|---|\n| Accuracy | {result['accuracy']} |\n| Direction | {result['direction_bonus']} |\n"
        f"| Calibration ({result['confidence']:.0%} sure) | {result['calibration']:+d} |\n| Hints | −{result['hint_cost']} |\n| **Total** | **{result['points']}** |"
    )
    sigma_text = f"This was a **{result['shock']:.1f}× typical** daily move."
    flat = abs(result["last"] - result["actual"])
    col.write(
        f"{sigma_text} Your signed error was {result['guess'] - result['actual']:+,.{dec}f}. A flat forecast would have missed by {flat:,.{dec}f}."
    )
    col.caption(f"Error was {result['ratio']:.0%} of the size of the real move (or of a typical move on a quiet day). Lower is better.")
    coach(col, result)
    last_case = run["pos"] + 1 >= len(run["order"])
    if col.button("See run summary" if last_case else "Next case", type="primary", use_container_width=True):
        run["pos"] += 1
        state.result, state.hints, state.attempt = None, 0, state.attempt + 1
        st.rerun()
    if col.button("Replay this case", use_container_width=True):
        state.result, state.hints, state.attempt = None, 0, state.attempt + 1
        st.rerun()


def coach(col, result: dict) -> None:
    if result["accuracy"] >= 80:
        col.success("Strong call. Check the debrief to see whether you were right for the right reasons.")
    elif result["call_pct"] and abs(result["call_pct"]) < 0.3 * abs(result["actual_pct"]):
        col.info("Coach: your forecast stayed close to the last close, but the market moved much further. When the news is a genuine shock, give the move room.")
    elif abs(result["call_pct"]) > 2 * abs(result["actual_pct"]) and abs(result["call_pct"]) > result["sigma"]:
        col.info("Coach: you forecast a bigger move than occurred. Ask how much was already priced in before sizing up.")
    elif not result["hit"]:
        col.info("Coach: you had the wrong direction. Reread the opposing interpretation and ask which side the market was already positioned for.")
    else:
        col.info("Coach: right direction. Fine-tune size by comparing the news with the typical daily move.")
    if result["confidence"] >= 0.8 and not result["hit"]:
        col.warning("High confidence plus a wrong direction is the most expensive mistake. Use 50–60% unless you can name your evidence.")


def briefing_tabs(clues, content: dict, meta: dict, last: float, case_id: str, rows: pd.DataFrame) -> None:
    state = st.session_state
    news, views, tape_tab, toolkit, context = st.tabs(["Briefing", "Two readings", "Read the tape", "Toolkit", "Macro context"])
    with news:
        st.markdown("#### News known before the forecast session")
        for headline in content["headlines"]:
            st.markdown(f'<div class="nm-news">{headline}</div>', unsafe_allow_html=True)
        st.markdown("#### Why it matters")
        st.write(content["background"])
        st.markdown(f"**Investigation prompt:** {content['question']}")
    with views:
        st.write("Good analysts argue both sides before choosing. Read each case, then decide which one the market is more likely to favour **given what is already in the price**.")
        down, up = st.columns(2)
        down.markdown("##### Why the number could fall")
        down.write(content["bear"])
        up.markdown("##### Why the number could rise")
        up.write(content["bull"])
    with tape_tab:
        st.write("Before you forecast, check that you can read the evidence. Each correct answer earns 10 XP.")
        for q in engine.tape_questions(float(clues.move_z), float(clues.range_pos)):
            key = f"{case_id}:{q['key']}"
            answer = st.radio(q["question"], ["— choose —"] + q["options"], key=f"tape_{key}")
            if answer != "— choose —":
                correct = q["options"].index(answer) == q["answer"]
                if correct:
                    st.success(f"Correct. {q['explain']}")
                    if key not in state.tape:
                        state.tape[key] = True
                        state.profile["tape_correct"] += 1
                        add_xp(10)
                        refresh_badges()
                else:
                    st.error(f"Not quite. {q['explain']}")
                    state.tape.setdefault(key, False)
    with toolkit:
        glossary = {**TERMS, content["term"][0]: content["term"][1]}
        topic = st.selectbox("Explain a term", list(glossary), key=f"term_{case_id}")
        st.write(glossary[topic])
        change = st.slider("Try a hypothetical move (%)", -25.0, 25.0, 0.0, 0.5, key=f"move_{case_id}")
        st.write(f"A {change:+.1f}% move from {fmt(last, meta['decimals'])} would put the price at **{fmt(last * (1 + change / 100), meta['decimals'])}**. "
                 f"That is {abs(change) / 100 / float(clues.daily_sigma):.1f}× a typical daily move for this window.")
        st.caption("Tip: forecasts are easiest to think about as a percentage move first, then converted into a price.")
    with context:
        st.write("Numbers a news desk would have had on the screen at the decision close. Blank means the series did not exist yet.")
        cols = st.columns(5)
        items = [("VIX", clues.vix, "{:.1f}"), ("10-year yield", clues.ust10y, "{:.2f}%"), ("Yield curve 10y–2y", clues.curve_2s10s, "{:+.2f}"),
                 ("WTI oil", clues.wti, "${:.1f}"), ("Fed funds", clues.fed_funds, "{:.2f}%"), ("Inflation (CPI y/y)", clues.cpi_yoy, "{:.1f}%"),
                 ("Unemployment", clues.unemployment, "{:.1f}%")]
        for i, (label, value, pattern) in enumerate(items):
            cols[i % 5].metric(label, "n/a" if pd.isna(value) else pattern.format(value))
        st.caption(
            f"In this window the asset ranged from {fmt(clues.history_low, meta['decimals'])} to {fmt(clues.history_high, meta['decimals'])} "
            f"and its deepest drawdown from a running peak was {clues.max_drawdown:.1%}. It rose on {int(clues.up_days)} of 30 days."
        )


def debrief_tabs(clues, content: dict, meta: dict, case_id: str, result: dict) -> None:
    state = st.session_state
    story, why, after, lesson, sources = st.tabs(["What happened", "Why prices moved", "What came next", "Lesson and concept check", "Sources"])
    with story:
        st.markdown(f"### {content['title']}")
        st.write(content["story"])
        view = "downside" if result["actual"] < result["last"] else "upside"
        st.markdown(f'<div class="nm-quote">The actual close was <b>{fmt(result["actual"], meta["decimals"])}</b>, '
                    f'a {result["actual_pct"]:+.2%} move, which is {result["shock"]:.1f}× a typical daily move for this window. '
                    f'The {view} reading of the news was the one the market chose that day.</div>', unsafe_allow_html=True)
        st.markdown("**What was known beforehand**")
        for headline in content["headlines"]:
            st.markdown(f"- {headline}")
    with why:
        st.write(content["mechanism"])
        st.markdown(f"**Opposing reading you may have overlooked:** {content['bull'] if result['actual'] < result['last'] else content['bear']}")
    with after:
        st.write(content["aftermath"])
    with lesson:
        st.markdown(f"**Takeaway:** {content['lesson']}")
        q, options, answer, explain = content["quiz"]
        done = state.quiz.get(case_id)
        with st.form(f"quiz_{case_id}"):
            pick = st.radio(q, options, index=done["pick"] if done else None, disabled=bool(done))
            check = st.form_submit_button("Check answer", disabled=bool(done))
        if check and pick is not None:
            correct = options.index(pick) == answer
            state.quiz[case_id] = dict(pick=options.index(pick), correct=correct)
            if correct:
                state.profile["quiz_correct"] += 1
                add_xp(25)
                refresh_badges()
            st.rerun()
        if done:
            (st.success if done["correct"] else st.error)(("Correct. " if done["correct"] else "Not quite. ") + explain + (" (+25 XP)" if done["correct"] else ""))
    with sources:
        for url in content["sources"]:
            st.markdown(f"- [{url}]({url})")
        st.caption("One day’s move cannot prove what caused it. Treat the explanations as the best-supported reading, and check the sources.")


# ───────────────────────── summary ─────────────────────────

def summary(gold: pd.DataFrame) -> None:
    state = st.session_state
    run = state.run
    played = [state.results[c] for c in run["order"] if c in state.results]
    st.caption("Run complete")
    st.title("Run summary")
    if not played:
        st.write("You did not lock any forecasts in this run.")
    else:
        max_points = 145 * len(played)
        a, b, c, d = st.columns(4)
        a.metric("Score", f"{state.score}", f"of {max_points} possible", delta_color="off")
        b.metric("Direction hit rate", f"{sum(r['hit'] for r in played) / len(played):.0%}")
        c.metric("Avg Brier score", f"{sum(r['brier'] for r in played) / len(played):.2f}", "0.25 = coin flip", delta_color="off")
        d.metric("Best streak", f"{state.streak}")
        name, text = engine.archetype(played, [r["prior_move"] for r in played])
        st.markdown(f'<div class="nm-card"><div class="nm-kicker">Your style</div><h4>{name}</h4>{text}</div>', unsafe_allow_html=True)

        left, right = st.columns(2)
        table = pd.DataFrame([
            dict(Case=f"{r['case_id'][-2:]} · {CASES[r['case_id']]['title'].split(':')[0]}", Called=f"{r['call_pct']:+.1%}",
                 Actual=f"{r['actual_pct']:+.1%}", Direction="✓" if r["hit"] else "✗", Points=r["points"], Confidence=f"{r['confidence']:.0%}")
            for r in played
        ])
        left.markdown("#### Your calls against reality")
        left.dataframe(table, hide_index=True, use_container_width=True)
        fig = go.Figure()
        xs = [r["actual_pct"] * 100 for r in played]
        ys = [r["call_pct"] * 100 for r in played]
        lim = max(1, max(abs(v) for v in xs + ys)) * 1.1
        fig.add_trace(go.Scatter(x=[-lim, lim], y=[-lim, lim], mode="lines", name="Perfect forecast", line=dict(color=theme.MUTED, dash="dash")))
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers+text", text=[r["case_id"][-2:] for r in played], textposition="top center",
                                 name="Your cases", marker=dict(size=11, color=theme.ACCENT)))
        fig.update_xaxes(title_text="Actual move (%)")
        fig.update_yaxes(title_text="Your forecast move (%)")
        right.markdown("#### Did you size the moves?")
        right.plotly_chart(theme.style_figure(fig, 330), use_container_width=True, config={"displaylogo": False})
        right.caption("Points on the dashed line are perfect. Points hugging the horizontal axis mean you forecast small moves on days that moved a lot.")

        cal = engine.calibration_table(played)
        if cal:
            st.markdown("#### Calibration: does your confidence match your hit rate?")
            st.dataframe(pd.DataFrame([dict(Confidence=r["bucket"], Cases=r["cases"], **{"You said": f"{r['stated']:.0%}", "Actual hit rate": f"{r['actual']:.0%}"}) for r in cal]),
                         hide_index=True, use_container_width=True)
            st.caption("A well-calibrated forecaster who says 70% should be right about 70% of the time. Small samples are noisy, so play more cases to find out.")
        wrong = [c for c in run["order"] if c in state.quiz and not state.quiz[c]["correct"]]
        if wrong:
            st.markdown("#### Concepts to review")
            for c in wrong:
                st.markdown(f"- **{CASES[c]['title']}** — {CASES[c]['term'][0]}: {CASES[c]['term'][1]}")
        st.markdown("#### Cases you played")
        for r in played:
            st.markdown(f"- **{CASES[r['case_id']]['era'].split(' · ')[1]}** · {CASES[r['case_id']]['title']} — {CASES[r['case_id']]['lesson']}")
    if st.button("Back to the start", type="primary"):
        state.run = None
        st.rerun()


# ───────────────────────── entry ─────────────────────────

def render() -> None:
    init_state()
    if not pipeline_ready():
        st.error("Build the historical case deck with scripts/run_game_pipeline_wsl.ps1 (Hadoop, Pig and Spark), then reload.")
        return
    gold, tape = load_metrics(), load_tape()
    run = st.session_state.run
    if run is None:
        start_screen(gold)
    elif run["pos"] >= len(run["order"]):
        summary(gold)
    else:
        case_room(gold, tape)
