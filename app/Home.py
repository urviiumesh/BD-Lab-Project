"""Night Market: a finance game about evidence, instinct and pattern recognition.

Run with:  python -m streamlit run app/Home.py
"""

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Night Market", layout="wide")

from app import engine, play, theme  # noqa: E402
from app.academy import render_academy  # noqa: E402
from app.datalab import render_datalab  # noqa: E402
from app.glossary import render_glossary  # noqa: E402
from app.pipeline_page import render_pipeline  # noqa: E402

theme.inject()
play.init_state()
state = st.session_state
state.setdefault("page", "Case files")

PAGES = ["Case files", "Finance Academy", "Data Lab", "Glossary", "Under the hood"]

st.sidebar.markdown('<div class="sidebar-wordmark">Night Market</div>', unsafe_allow_html=True)
with st.sidebar:
    for name in PAGES:
        if st.button(name, use_container_width=True, type="primary" if state.page == name else "secondary", key=f"nav_{name}"):
            state.page = name
            st.rerun()
    st.divider()
    xp = state.profile["xp"]
    level, rank, start, nxt = engine.level_for(xp)
    progress = 1.0 if nxt == start else (xp - start) / (nxt - start)
    st.markdown(f"**{rank}** · level {level}")
    st.markdown(f'<div class="nm-bar"><div style="width:{progress:.0%}"></div></div>', unsafe_allow_html=True)
    st.caption(f"{xp} XP" + (f" · {nxt - xp} to next rank" if nxt != start else " · top rank"))
    st.caption(f"Run score {state.score}  ·  Streak {state.streak}  ·  {len(state.seen_cases)}/28 cases seen")
    if state.badges:
        st.markdown("**Badges**")
        st.markdown("".join(f'<span class="nm-pill on" title="{engine.BADGES[b][1]}">{engine.BADGES[b][0]}</span>' for b in sorted(state.badges)), unsafe_allow_html=True)
    with st.expander("All badges"):
        for key, (name, why) in engine.BADGES.items():
            st.markdown(f"{'🏅' if key in state.badges else '▫️'} **{name}** — {why}")
    st.caption("Historical replay and education, not trading advice.")

if state.page == "Finance Academy":
    render_academy()
elif state.page == "Data Lab":
    render_datalab()
elif state.page == "Glossary":
    render_glossary()
elif state.page == "Under the hood":
    render_pipeline()
else:
    play.render()
