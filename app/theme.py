"""Shared look and feel."""

import streamlit as st

INK = "#FAF4C8"
MUTED = "#adaebd"
BG = "#171921"
PANEL = "#21242e"
LINE = "#454858"
ACCENT = "#bdb2ed"
AMBER = "#eab166"
GREEN = "#7fe1b5"
RED = "#f08a8a"

CSS = f"""
<style>
.block-container {{max-width:1280px;padding-top:2.65rem;font-variant-numeric:tabular-nums}}
.stApp, [data-testid=stHeader] {{background:{BG}}}
[data-testid=stSidebar] {{background:{PANEL}}}
html, body, [data-testid=stAppViewContainer], [data-testid=stSidebar] {{color:{INK}}}
h1 {{font-family:Georgia,serif!important;font-size:clamp(2rem,3.5vw,2.85rem)!important;font-weight:400!important;letter-spacing:-.035em;padding-block:.15rem .35rem!important}}
h2, h3 {{font-family:Georgia,serif!important;font-weight:400!important;letter-spacing:-.02em}}
.sidebar-wordmark {{font-family:Georgia,serif;font-size:1.45rem;line-height:1.15;white-space:nowrap}}
[data-testid=stCaptionContainer] p {{color:{MUTED}}}
[data-testid=stMetric] {{border-top:1px solid {LINE};padding-top:.65rem}}
[data-testid=stMetricValue] {{font-size:clamp(1rem,2vw,1.45rem)}}
[data-testid=stForm] {{background:{PANEL};border-radius:6px}}
button[kind=primary], button[kind=primaryFormSubmit] {{color:{BG}}}
:focus-visible {{outline:2px solid {ACCENT};outline-offset:3px}}
.nm-card {{background:{PANEL};border:1px solid {LINE};border-radius:8px;padding:1rem 1.15rem;margin-bottom:.75rem}}
.nm-card h4 {{margin:.1rem 0 .35rem;font-family:Georgia,serif;font-weight:400;font-size:1.15rem}}
.nm-kicker {{color:{AMBER};font-size:.78rem;letter-spacing:.09em;text-transform:uppercase}}
.nm-pill {{display:inline-block;border:1px solid {LINE};border-radius:999px;padding:.12rem .6rem;margin:.1rem .25rem .1rem 0;font-size:.82rem;color:{INK}}}
.nm-pill.on {{border-color:{ACCENT};color:{ACCENT}}}
.nm-quote {{border-left:3px solid {AMBER};padding:.15rem 0 .15rem .9rem;margin:.6rem 0;color:{INK}}}
.nm-news {{border-left:2px solid {LINE};padding:.1rem 0 .1rem .8rem;margin:.55rem 0}}
.nm-bar {{height:6px;background:{LINE};border-radius:3px;overflow:hidden;margin:.25rem 0 .6rem}}
.nm-bar > div {{height:100%;background:{ACCENT}}}
.nm-stage {{border-left:3px solid {ACCENT};padding-left:.9rem;margin:.7rem 0}}
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def style_figure(fig, height=370):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor=BG, plot_bgcolor=BG, font_color=INK, height=height,
        margin=dict(l=12, r=12, t=52, b=10), hovermode="x unified",
        legend=dict(orientation="h", y=1.16),
    )
    fig.update_xaxes(gridcolor="#303340", zerolinecolor="#535669")
    fig.update_yaxes(gridcolor="#303340", zerolinecolor="#535669")
    return fig
