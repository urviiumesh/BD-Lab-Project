from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from analytics.metrics import (annualized_return, annualized_volatility, cumulative_returns,
                               correlation, event_window, linear_regression, max_drawdown,
                               portfolio_returns, relative_performance, sharpe_ratio, simple_returns)
from ingestion.providers.public_data import fetch_bls_series, fetch_prices, fetch_treasury_curve, fetch_treasury_history

st.set_page_config(page_title="FinScope", page_icon="◒", layout="wide", initial_sidebar_state="expanded")

COLORS = {"paper": "#F4F0E8", "panel": "#FBFAF7", "ink": "#16211D", "muted": "#5B665F", "forest": "#174B3A", "slate": "#38566B", "amber": "#B06B2A", "line": "#D6D8D1", "soft": "#DDE9E1"}
PLOT_LAYOUT = dict(paper_bgcolor=COLORS["panel"], plot_bgcolor=COLORS["panel"], font=dict(family="Arial", color=COLORS["ink"]), margin=dict(l=12, r=12, t=36, b=12), hovermode="x unified")

st.markdown("""
<style>
:root { --paper:#F4F0E8; --panel:#FBFAF7; --ink:#16211D; --muted:#5B665F; --forest:#174B3A; --slate:#38566B; --amber:#B06B2A; --line:#D6D8D1; }
.stApp { background:var(--paper); color:var(--ink); }
.block-container { padding: 2.2rem 3.4rem 4rem; max-width: 1500px; }
h1,h2,h3 { font-family: Georgia, 'Times New Roman', serif; letter-spacing:-.025em; color:var(--ink); }
h1 { font-size: clamp(2.2rem, 4vw, 4.5rem); line-height:1.02; }
h2 { font-size:2rem; }
[data-testid='stSidebar'] { background:#EDE8DE; border-right:1px solid var(--line); }
[data-testid='stSidebar'] .block-container { padding: 2rem 1.2rem; }
[data-testid='stMetric'] { background:var(--panel); border:1px solid var(--line); padding:1rem 1.1rem; border-radius:2px; }
[data-testid='stMetricLabel'] { font-family:'DM Mono', monospace; text-transform:uppercase; letter-spacing:.08em; font-size:.66rem; color:var(--muted); }
[data-testid='stMetricValue'] { color:var(--forest); font-family:Georgia,serif; }
.eyebrow { font: 500 .68rem 'DM Mono',monospace; letter-spacing:.16em; text-transform:uppercase; color:var(--forest); }
.kicker { font: .75rem 'DM Mono',monospace; text-transform:uppercase; letter-spacing:.12em; color:var(--muted); }
.hero { border-top:3px solid var(--forest); padding-top:1.1rem; margin-bottom:2rem; }
.research-card { background:var(--panel); border:1px solid var(--line); padding:1.3rem; min-height:140px; }
.research-card h4 { font:600 .72rem 'DM Mono',monospace; letter-spacing:.09em; text-transform:uppercase; margin:0 0 .65rem; color:var(--forest); }
.research-card p { margin:0; color:var(--muted); line-height:1.5; }
.source-note { font: .68rem 'DM Mono', monospace; color:var(--muted); border-left:2px solid var(--amber); padding-left:.7rem; margin:.8rem 0 1.3rem; }
.understand { background:#EEF3EF; border-left:3px solid var(--forest); padding:.8rem 1rem; color:#34443B; margin:.5rem 0 1rem; }
.demo-banner { background:#F3E5D6; border:1px solid #DABD9D; padding:.7rem 1rem; color:#75451F; font:.73rem 'DM Mono',monospace; letter-spacing:.02em; }
.sidebar-brand { font:700 1.65rem Georgia,serif; letter-spacing:-.04em; margin-bottom:.2rem; }
.sidebar-copy { color:var(--muted); font-size:.8rem; line-height:1.4; margin-bottom:1.5rem; }
.stButton>button { border-radius:2px; border:1px solid var(--forest); background:var(--forest); color:white; }
div[data-testid='stExpander'] { border-color:var(--line); background:var(--panel); }
@media (max-width: 900px) {
  .block-container { padding: 1.2rem 1rem 2.5rem; }
  h1 { font-size: 2.6rem; }
  h2 { font-size: 1.65rem; }
  .research-card { min-height: unset; padding: 1rem; }
  [data-testid='stMetric'] { padding: .75rem; }
}
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=900, show_spinner=False)
def get_prices(symbols: tuple[str, ...], mode: str, days: int) -> tuple[pd.DataFrame, dict]:
    frames, meta = [], {}
    for symbol in symbols:
        frame, info = fetch_prices(symbol, mode=mode, days=days)
        frames.append(frame)
        meta[symbol] = info
    return pd.concat(frames, ignore_index=True), meta


@st.cache_data(ttl=1800, show_spinner=False)
def get_macro():
    bls, bls_meta = fetch_bls_series(["CUUR0000SA0", "LNS14000000"])
    curve, curve_meta = fetch_treasury_curve()
    rates, rates_meta = fetch_treasury_history()
    return bls, bls_meta, curve, curve_meta, rates, rates_meta


def money(v: float) -> str:
    return "—" if pd.isna(v) else f"{v:,.2f}"


def pct(v: float) -> str:
    return "—" if pd.isna(v) else f"{v * 100:+.1f}%"


def section(title: str, kicker: str = ""):
    if kicker:
        st.markdown(f"<div class='eyebrow'>{kicker}</div>", unsafe_allow_html=True)
    st.header(title)


def market_provenance(meta: dict, symbols: list[str], start=None, end=None, extra: str = ""):
    items=[]
    for symbol in symbols:
        info=meta.get(symbol, {})
        items.append(f"{symbol}: {info.get('mode', 'unknown')} · {info.get('source', 'source unavailable')}")
    period=""
    if start is not None and end is not None:
        period=f" · observations {pd.Timestamp(start).date()} to {pd.Timestamp(end).date()}"
    suffix=f" · {extra}" if extra else ""
    st.markdown(f"<div class='source-note'><b>Provenance:</b> {' | '.join(items)}{period}{suffix}</div>", unsafe_allow_html=True)


def provider_provenance(info: dict, label: str, start=None, end=None, extra: str = ""):
    period=""
    if start is not None and end is not None:
        period=f" · observations {pd.Timestamp(start).date()} to {pd.Timestamp(end).date()}"
    suffix=f" · {extra}" if extra else ""
    st.markdown(f"<div class='source-note'><b>{label}:</b> {info.get('mode', 'unknown')} · {info.get('source', 'source unavailable')}{period}{suffix}</div>", unsafe_allow_html=True)


def go_to_page(page: str):
    st.session_state["page"] = page


def plot_prices(frame: pd.DataFrame, title: str = "Price history"):
    y_col = "normalized" if "normalized" in frame.columns else "close"
    fig = px.line(frame, x="date", y=y_col, color="symbol", title=title, color_discrete_sequence=[COLORS["forest"], COLORS["slate"], COLORS["amber"], "#78917D", "#7B6C5A", "#3C3430"])
    fig.update_layout(**PLOT_LAYOUT, yaxis_title="Price / index level" if y_col == "close" else "Growth of 100", xaxis_title="Trading date")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


def normalized_frame(frame: pd.DataFrame) -> pd.DataFrame:
    out = []
    for symbol, group in frame.groupby("symbol"):
        g = group.sort_values("date").copy()
        g["normalized"] = g.close / g.close.iloc[0] * 100
        g["return"] = simple_returns(g.close).reindex(g.index).fillna(0)
        out.append(g)
    return pd.concat(out, ignore_index=True)


def metric_strip(frame: pd.DataFrame):
    last = frame.sort_values("date").groupby("symbol").tail(1)
    cols = st.columns(len(last)) if len(last) <= 6 else st.columns(6)
    for col, (_, row) in zip(cols, last.iterrows()):
        symbol = row.symbol
        asset = frame[frame.symbol == symbol].sort_values("date")
        ret = simple_returns(asset.close)
        with col:
            st.metric(symbol, money(row.close), pct((asset.close.iloc[-1] / asset.close.iloc[0]) - 1))


def overview(frame: pd.DataFrame, meta: dict):
    st.markdown("<div class='hero'><div class='eyebrow'>FINANCIAL & ECONOMIC INTELLIGENCE LABORATORY</div><h1>See the market<br><i>in context.</i></h1><p style='max-width:680px;color:#5B665F;font-size:1.05rem;line-height:1.6'>FinScope turns public data into an evidence trail: what moved, what changed with it, and what the data can—and cannot—tell you.</p></div>", unsafe_allow_html=True)
    intentional = [s for s, i in meta.items() if i.get("origin") == "intentional_demo"]
    fallback = [s for s, i in meta.items() if i.get("origin") == "provider_failure_fallback"]
    if intentional and not fallback:
        st.markdown(f"<div class='demo-banner'>◒ OFFLINE DEMO SELECTED · You intentionally selected deterministic replay data for {', '.join(intentional)}. It is not live market evidence.</div>", unsafe_allow_html=True)
    elif fallback:
        st.markdown(f"<div class='demo-banner'>⚠ OFFLINE FALLBACK · Live provider failure triggered replay data for {', '.join(fallback)}. The fallback is not evidence of current prices.</div>", unsafe_allow_html=True)
    metric_strip(frame)
    st.markdown("<div class='kicker' style='margin-top:2rem'>MARKET TAPE · DAILY CLOSES</div>", unsafe_allow_html=True)
    plot_prices(normalized_frame(frame), "Normalized performance · first observation = 100")
    st.markdown("<div class='understand'><b>Understand this:</b> Normalization lets you compare assets with very different price levels. A line at 112 means the asset is up 12% from the start of this window, not that it costs $112.</div>", unsafe_allow_html=True)
    bls, bls_meta, curve, curve_meta, rates, rates_meta = get_macro()
    st.markdown("<div class='kicker'>MACRO SIGNALS · CONTEXT, NOT A FORECAST</div>", unsafe_allow_html=True)
    macro_cols = st.columns(3)
    curve_map = dict(zip(curve.get("maturity", []), curve.get("yield", []))) if not curve.empty else {}
    macro_cols[0].metric("10Y Treasury", f"{curve_map.get('10 Yr', float('nan')):.2f}%" if '10 Yr' in curve_map else "—", curve_meta.get("as_of", "no observation"))
    slope = curve_map.get("10 Yr", np.nan) - curve_map.get("2 Yr", np.nan) if curve_map else np.nan
    macro_cols[1].metric("10Y–2Y slope", f"{slope:+.2f} pp" if np.isfinite(slope) else "—", "Treasury curve")
    macro_cols[2].metric("CPI feed", "available" if not bls.empty else "unavailable", "BLS Public API")

    left, right = st.columns([1.1, .9])
    with left:
        st.markdown("<div class='kicker'>HERO ANALYSIS · LEADERS & LAGGARDS</div>", unsafe_allow_html=True)
        snap=[]
        for symbol, group in frame.groupby("symbol"):
            g=group.sort_values("date").tail(min(90, len(group)))
            snap.append({"Asset":symbol,"return_numeric":g.close.iloc[-1]/g.close.iloc[0]-1,"volatility_numeric":annualized_volatility(simple_returns(g.close))})
        snap_frame=pd.DataFrame(snap).sort_values("return_numeric", ascending=False)
        snap_frame["90D return"]=snap_frame["return_numeric"].map(pct)
        snap_frame["Annualised volatility"]=snap_frame["volatility_numeric"].map(pct)
        st.dataframe(snap_frame[["Asset","90D return","Annualised volatility"]].set_index("Asset"), use_container_width=True)
        st.caption("90 observations where available; volatility is annualised. Rows are sorted by the numeric return before display formatting.")
    with right:
        st.markdown("<div class='kicker'>HERO ANALYSIS · RATE CONTEXT</div>", unsafe_allow_html=True)
        if not curve.empty:
            fig=px.line(curve,x="maturity",y="yield",markers=True,title="Latest Treasury curve")
            fig.update_layout(**PLOT_LAYOUT, height=280, yaxis_title="Yield (%)", xaxis_title="Maturity")
            st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
        else:
            st.info("Treasury curve unavailable; no substitute macro series is displayed.")
    st.markdown("<div class='kicker'>RESEARCH PROMPT RAIL</div>", unsafe_allow_html=True)
    prompts = [("01 · Inflation and gold", "Does GLD's relationship with CPI changes persist?", "Hypothesis Lab"), ("02 · Rate sensitivity", "What happens to long-duration bonds when observed yields change?", "Hypothesis Lab"), ("03 · Stress regimes", "Do relationships look different on the worst market days?", "Relationship Explorer")]
    prompt_cols=st.columns(3)
    for idx,(col,(title,copy,dest)) in enumerate(zip(prompt_cols,prompts)):
        with col:
            st.markdown(f"<div class='research-card'><h4>{title}</h4><p>{copy}</p></div>", unsafe_allow_html=True)
            st.button(f"Open {dest}", key=f"prompt_{idx}", on_click=go_to_page, args=(dest,), use_container_width=True)
    st.markdown("<div class='understand'><b>Signal, not certainty:</b> These views describe the loaded sample. Provider dates, revisions, missing observations and the selected data mode are part of the evidence trail.</div>", unsafe_allow_html=True)


def markets(frame: pd.DataFrame):
    section("Markets", "01 / ASSET EXPLORER")
    st.write("Compare broad exposure, defensive assets and a crypto reference using the same return and risk vocabulary.")
    symbols = st.multiselect("Assets", sorted(frame.symbol.unique()), default=list(frame.symbol.unique())[:5])
    selected = frame[frame.symbol.isin(symbols)]
    if selected.empty: st.info("Choose at least one asset."); return
    metric_strip(selected)
    norm = normalized_frame(selected)
    fig = px.line(norm, x="date", y="normalized", color="symbol", title="Total return path", color_discrete_sequence=[COLORS["forest"], COLORS["slate"], COLORS["amber"], "#78917D", "#7B6C5A", "#3C3430"])
    fig.update_layout(**PLOT_LAYOUT, yaxis_title="Growth of 100", xaxis_title="Date")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})
    rows=[]
    for symbol, g in selected.groupby("symbol"):
        r=simple_returns(g.sort_values("date").close)
        rows.append({"Asset":symbol,"Window return":pct(g.close.iloc[-1]/g.close.iloc[0]-1),"Annualised return":pct(annualized_return(r)),"Annualised volatility":pct(annualized_volatility(r)),"Max drawdown":pct(max_drawdown(g.sort_values("date").close)),"Sharpe (4% RF)":money(sharpe_ratio(r))})
    st.dataframe(pd.DataFrame(rows).set_index("Asset"), use_container_width=True)
    st.markdown("<div class='understand'><b>Price vs return:</b> Prices are levels. Returns are the percentage change between observations. Risk metrics summarize historical variation; they are not promises about the future.</div>", unsafe_allow_html=True)


def economics():
    section("Economics", "02 / MACRO SIGNALS")
    st.write("A compact macro monitor powered by public BLS and Treasury endpoints. Provider availability and observation dates stay visible.")
    with st.spinner("Checking public macro sources…"):
        bls, bls_meta, curve, curve_meta, rates, rates_meta = get_macro()
    c1,c2,c3=st.columns(3)
    with c1: st.metric("CPI series", "CUUR0000SA0", "BLS CPI-U")
    with c2: st.metric("Labour series", "LNS14000000", "BLS unemployment")
    with c3: st.metric("Curve", curve_meta.get("as_of", "—"), curve_meta.get("mode", "unknown"))
    if not bls.empty:
        names={"CUUR0000SA0":"CPI-U index","LNS14000000":"Unemployment rate"}
        bls["label"]=bls.series_id.map(names)
        fig=px.line(bls,x="date",y="value",color="label",facet_row="label",title="BLS monthly observations")
        fig.update_layout(**PLOT_LAYOUT, height=500, showlegend=False)
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
    else:
        st.warning(f"BLS data unavailable: {bls_meta.get('error','unknown provider error')}. No substitute series is shown.")
    if not curve.empty:
        fig=px.line(curve,x="maturity",y="yield",markers=True,title=f"Treasury yield curve · as of {curve_meta.get('as_of','latest')}")
        fig.update_layout(**PLOT_LAYOUT,yaxis_title="Yield (%)",xaxis_title="Maturity")
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
    else: st.warning(f"Treasury curve unavailable: {curve_meta.get('error','unknown provider error')}")
    st.markdown(f"<div class='source-note'>Sources: {bls_meta.get('source')} · {curve_meta.get('source')} · retrieved {bls_meta.get('retrieved','—')}</div>", unsafe_allow_html=True)
    st.markdown("<div class='understand'><b>Read a yield curve:</b> It shows the interest rate investors demand for different maturities. An upward slope is common, but the curve's shape alone does not explain the economy.</div>", unsafe_allow_html=True)


def event_impact(frame: pd.DataFrame, meta: dict):
    section("Event Impact", "03 / EVENT WINDOW")
    events={"COVID shock (2020-02-19)":"2020-02-19","Rate-hike cycle proxy (2022-01-03)":"2022-01-03","Oil shock reference (2022-02-24)":"2022-02-24"}
    event_name=st.selectbox("Event template",list(events))
    asset=st.selectbox("Asset",sorted(frame.symbol.unique()),index=0)
    event_date=events[event_name]
    series=frame[frame.symbol==asset].set_index("date").close.sort_index()
    window=event_window(series,event_date,30,45)
    if window.empty:
        market_provenance(meta,[asset],series.index.min(),series.index.max(),extra=f"reference event {event_date}; no overlap")
        st.warning("The event date is outside this dataset window. Choose demo mode or a wider range."); return
    market_provenance(meta,[asset],series.index.min(),series.index.max(),extra=f"event reference {event_date}; descriptive window")
    fig=px.line(window,x="day",y="normalised",title=f"{asset} around {event_name}")
    fig.add_vline(x=0,line_dash="dot",line_color=COLORS["amber"])
    fig.update_layout(**PLOT_LAYOUT,yaxis_title="Cumulative move from event-day close",xaxis_title="Trading days from reference date")
    st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
    st.markdown("<div class='understand'><b>Interpretation guardrail:</b> This is an event-window description, not a causal estimate. Other information arrived at the same time, the reference date may not be a trading day, and this view does not build a counterfactual benchmark.</div>", unsafe_allow_html=True)
    st.dataframe(window.tail(8).style.format({"price":"{:.2f}","return":"{:.2%}","normalised":"{:.2%}"}),use_container_width=True)


def hypothesis_lab(frame: pd.DataFrame, meta: dict):
    section("Hypothesis Lab", "04 / EVIDENCE TEST")
    hypotheses={"When CPI rises, gold has positive returns":"CPI-U proxy","When rates rise, TLT returns are weaker":"Yield proxy","QQQ outperforms SPY in this window":"Relative performance"}
    choice=st.selectbox("Hypothesis",list(hypotheses))
    if "CPI" in choice:
        bls, bls_info, _, _, _, _=get_macro(); asset="GLD" if "GLD" in frame.symbol.unique() else frame.symbol.unique()[0]
        x=bls[bls.series_id=="CUUR0000SA0"].set_index("date").value.pct_change().rename("cpi_change") if not bls.empty else pd.Series(dtype=float)
        y=frame[frame.symbol==asset].set_index("date").close.resample("MS").last().pct_change().rename("asset_return")
        joined=pd.concat([x,y],axis=1).dropna()
        label=f"CPI change vs {asset} monthly return"
    elif "rates" in choice:
        _, _, _, _, rates, rates_meta=get_macro()
        asset="TLT" if "TLT" in frame.symbol.unique() else frame.symbol.unique()[0]
        if rates.empty or "yield_10y" not in rates.columns:
            asset_dates=frame[frame.symbol==asset].date
            market_provenance(meta,[asset],asset_dates.min(),asset_dates.max(),extra=f"Treasury history year={rates_meta.get('year','unknown')}; no aligned rate observations")
            provider_provenance(rates_meta,"Treasury history",extra=f"requested year={rates_meta.get('year','unknown')}")
            st.warning(f"Rate history is inconclusive: {rates_meta.get('error', 'no dated Treasury yield history was returned')}. This hypothesis is not evaluated and no synthetic input is substituted.")
            return
        g=frame[frame.symbol==asset].set_index("date").close.resample("W-FRI").last().pct_change().rename("asset_return")
        x=rates.set_index("date").yield_10y.resample("W-FRI").last().diff().rename("observed_10y_change")
        joined=pd.concat([x,g],axis=1).dropna(); label=f"Observed 10Y yield change vs {asset} weekly return"
    else:
        if not {"QQQ", "SPY"}.issubset(set(frame.symbol.unique())):
            st.warning("QQQ and SPY are both required for a relative-performance test."); return
        prices=frame.pivot_table(index="date",columns="symbol",values="close")[["QQQ","SPY"]]
        comparison=relative_performance(prices,"QQQ","SPY")
        if comparison["n"] == 0:
            st.warning("No aligned QQQ/SPY observations are available."); return
        relative_curve=cumulative_returns(comparison["relative_series"])
        market_provenance(meta,["QQQ","SPY"],prices.index.min(),prices.index.max(),extra="relative-return direction test")
        st.markdown("<div class='understand'><b>Direction test:</b> “QQQ outperforms SPY” is evaluated using total return difference and the share of trading days with positive excess return—not correlation alone.</div>", unsafe_allow_html=True)
        c1,c2,c3,c4=st.columns(4)
        c1.metric("QQQ total return",pct(comparison["asset_return"]))
        c2.metric("SPY total return",pct(comparison["benchmark_return"]))
        c3.metric("QQQ excess return",pct(comparison["relative_return"]))
        c4.metric("Days QQQ ahead",pct(comparison["positive_day_share"]))
        fig=go.Figure(go.Scatter(x=relative_curve.index,y=relative_curve.values,mode="lines",line=dict(color=COLORS["forest"])))
        fig.update_layout(**PLOT_LAYOUT,title="Cumulative QQQ excess return over SPY",yaxis_title="Relative cumulative return",xaxis_title="Trading day")
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
        verdict="supports" if comparison["relative_return"] > 0 else "does not support"
        st.markdown(f"<div class='understand'><b>Conservative verdict:</b> The loaded sample {verdict} the stated direction: QQQ excess return was {pct(comparison['relative_return'])}. This is historical relative performance, not a forecast or causal explanation.</div>", unsafe_allow_html=True)
        return
    if joined.empty:
        if "CPI" in choice:
            provider_provenance(bls_info,"BLS CPI",x.index.min() if not x.empty else None,x.index.max() if not x.empty else None)
            asset_dates=frame[frame.symbol==asset].date
            market_provenance(meta,[asset],asset_dates.min(),asset_dates.max(),extra="no aligned CPI/asset observations")
        else:
            provider_provenance(rates_meta,"Treasury history",rates.date.min() if not rates.empty else None,rates.date.max() if not rates.empty else None,extra="no aligned Treasury/asset observations")
            asset_dates=frame[frame.symbol==asset].date
            market_provenance(meta,[asset],asset_dates.min(),asset_dates.max(),extra="no aligned Treasury/asset observations")
        st.warning("The selected source series has no aligned observations, so this hypothesis is inconclusive and not evaluated."); return
    if "CPI" in choice:
        provider_provenance(bls_info,"BLS CPI",x.index.min(),x.index.max())
        asset_dates=frame[frame.symbol==asset].date
        market_provenance(meta,[asset],asset_dates.min(),asset_dates.max(),extra="monthly aligned sample")
    else:
        provider_provenance(rates_meta,"Treasury history",rates.date.min(),rates.date.max(),extra=f"year={rates_meta.get('year','unknown')}")
        asset_dates=frame[frame.symbol==asset].date
        market_provenance(meta,[asset],asset_dates.min(),asset_dates.max(),extra="weekly aligned sample")
    result=linear_regression(joined.iloc[:,1],joined.iloc[:,0])
    c1,c2,c3=st.columns(3); c1.metric("Observations",result["n"]); c2.metric("Correlation",money(result["corr"])); c3.metric("R²",money(result["r2"]))
    fig=px.scatter(joined,x=joined.columns[0],y=joined.columns[1],title=label,opacity=.65)
    if np.isfinite(result["slope"]):
        x_values=np.sort(joined.iloc[:,0].unique())
        fig.add_trace(go.Scatter(x=x_values,y=result["slope"]*x_values+result["intercept"],mode="lines",name="OLS fit",line=dict(color=COLORS["amber"])))
    fig.update_layout(**PLOT_LAYOUT)
    st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
    strength="weak" if pd.isna(result["corr"]) or abs(result["corr"])<.3 else "moderate" if abs(result["corr"])<.6 else "strong"
    st.markdown(f"<div class='understand'><b>Conservative verdict:</b> The loaded sample shows a <b>{strength}</b> linear association (r = {result['corr']:.2f}). This is evidence about co-movement in the selected window, not proof of causation, persistence, or a trading rule.</div>", unsafe_allow_html=True)
    with st.expander("Methodology and caveats"):
        st.write("Observations are aligned at the available frequency and rows with missing values are removed. The slope is ordinary least squares on the displayed sample. Economic releases may be revised, and this exploratory view does not claim point-in-time information availability.")


def replay_and_relationship(frame: pd.DataFrame, relationship=False, meta: dict | None = None):
    section("Relationship Explorer" if relationship else "Historical Replay", "06 / MARKET REGIMES" if relationship else "05 / DISTRIBUTED PIPELINE STORY")
    if relationship:
        symbols=[s for s in ["SPY","QQQ","GLD","TLT","USO","BTC-USD"] if s in frame.symbol.unique()]
        returns=frame.pivot_table(index="date",columns="symbol",values="close")[symbols].pct_change().dropna(how="all")
        market_return=returns.mean(axis=1,skipna=True)
        stress_cutoff=market_return.quantile(.10)
        stress=returns[market_return <= stress_cutoff]
        normal=returns[market_return > stress_cutoff]
        market_provenance(meta or {}, symbols, returns.index.min(), returns.index.max(), extra="normal/stress split computed from loaded market window")
        st.caption(f"Stress period = the worst 10% of equal-weighted available asset-return days (threshold {stress_cutoff:.2%}). Normal = all other aligned days. This is computed from the loaded window.")
        left,right=st.columns(2)
        for col,subset,title in [(left,normal,"Normal-day correlations"),(right,stress,"Stress-day correlations")]:
            with col:
                matrix=subset.corr()
                fig=px.imshow(matrix,text_auto=".2f",color_continuous_scale=[[0,"#E5EDF2"],[.5,"#FBFAF7"],[1,"#174B3A"]],zmin=-1,zmax=1,title=f"{title} · n={len(subset)}")
                fig.update_layout(**PLOT_LAYOUT,height=420)
                st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
        normal_corr=normal.corr(); stress_corr=stress.corr()
        delta=stress_corr-normal_corr
        st.markdown("<div class='understand'><b>Stress lens:</b> The delta table shows how pairwise return correlations changed in the computed stress subset. It is descriptive, sample-sensitive and not diversification insurance.</div>",unsafe_allow_html=True)
        st.dataframe(delta.style.format("{:+.2f}"),use_container_width=True)
    else:
        st.markdown("<div class='research-card'><h4>From raw record to research note</h4><p>Public market rows enter the provider adapter, get normalized into a shared date/symbol/close schema, then feed the same analytics used by the UI. The lightweight local demo records the stage boundaries without claiming Hadoop, Pig or Spark ran when they did not.</p></div>",unsafe_allow_html=True)
        symbols=sorted(frame.symbol.unique())
        asset=st.selectbox("Replay asset",symbols)
        asset_frame=frame[frame.symbol==asset].sort_values("date")
        min_date=asset_frame.date.min().date(); max_date=asset_frame.date.max().date()
        end_date=st.date_input("Replay as of",value=max_date,min_value=min_date,max_value=max_date)
        replay=asset_frame[asset_frame.date.dt.date <= end_date]
        context_frame=frame[frame.date.dt.date <= end_date]
        market_provenance(meta or {},[asset],asset_frame.date.min(),replay.date.max(),extra=f"selected replay cutoff {end_date}")
        fig=px.line(replay,x="date",y="close",title=f"{asset} historical replay through {end_date}")
        fig.update_layout(**PLOT_LAYOUT,yaxis_title="Close",xaxis_title="Trading date")
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
        st.caption(f"Replay uses {len(replay):,} rows from {min_date} to {end_date}. All counts and rows below are filtered to the same cutoff; replay is historical exploration, not point-in-time advice.")
        cols=st.columns(4)
        for col, num, title, copy in zip(cols,[len(context_frame),context_frame.symbol.nunique(),context_frame.date.nunique(),"ready"],["rows at cutoff","assets at cutoff","sessions at cutoff","analysis"],["provider adapter","shared schema","aligned dates","research views"]):
            col.metric(title,num); col.caption(copy)
        st.dataframe(context_frame.sort_values("date",ascending=False).head(15),use_container_width=True)


def portfolio_lab(frame: pd.DataFrame):
    section("Portfolio Lab", "07 / ALLOCATION EXPERIMENT")
    assets=[s for s in ["SPY","QQQ","GLD","TLT","USO","BTC-USD"] if s in frame.symbol.unique()]
    selected=st.multiselect("Choose holdings",assets,default=assets[:4])
    if not selected: st.info("Choose at least one holding."); return
    weights={s:st.slider(f"{s} weight",0,100,100//len(selected),5) for s in selected}
    prices=frame.pivot_table(index="date",columns="symbol",values="close")[selected].dropna()
    port=portfolio_returns(prices,weights)
    c1,c2,c3=st.columns(3); c1.metric("Portfolio return",pct((1+port).prod()-1)); c2.metric("Annualised volatility",pct(annualized_volatility(port))); c3.metric("Max drawdown",pct(max_drawdown((1+port).cumprod())))
    curve=cumulative_returns(port)
    fig=px.area(x=curve.index,y=curve.values,title="Hypothetical portfolio growth")
    fig.update_layout(**PLOT_LAYOUT,yaxis_title="Cumulative return",xaxis_title="Observation")
    st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
    st.caption("Illustrative historical backtest; weights are normalized to their sum and do not include fees, taxes, slippage or rebalancing dates.")


def fundamentals():
    section("Company Fundamentals", "08 / BUSINESS LENS")
    st.info("The MVP keeps company fundamentals intentionally source-first. Enter a ticker to inspect what the app can validate from a public endpoint.")
    ticker=st.text_input("Ticker", "AAPL").upper().strip()
    st.markdown(f"<div class='research-card'><h4>{ticker} · research checklist</h4><p>Revenue growth · operating margin · free cash flow · balance sheet leverage · valuation assumptions.</p><br><span class='kicker'>Status</span><br>Provider adapter not configured for fundamentals yet. No unsupported figures are shown.</div>",unsafe_allow_html=True)


def learn():
    section("Learn Finance", "09 / PROGRESSIVE GLOSSARY")
    level=st.radio("Explanation level",["Beginner","Advanced"],horizontal=True)
    concepts=[("Return","The percentage change in value over a period.","r_t = P_t / P_(t-1) − 1"),("Volatility","A measure of how widely returns have varied.","σ_annual = σ_period × √periods_per_year"),("Drawdown","The fall from a previous peak to a later low.","DD_t = P_t / max(P) − 1"),("Correlation","How two series moved together in the sample.","ρ = cov(X,Y) / (σ_X σ_Y)"),("Yield curve","Interest rates across different borrowing maturities.","term structure of rates")]
    cols=st.columns(2)
    for i,(name,basic,advanced) in enumerate(concepts):
        with cols[i%2]:
            st.markdown(f"<div class='research-card' style='margin-bottom:.8rem'><h4>{name}</h4><p>{basic}</p><br><code>{advanced if level=='Advanced' else 'Plain English first · switch to Advanced for the formula.'}</code></div>",unsafe_allow_html=True)
    st.subheader("Mini calculator · compound growth")
    a,b,c=st.columns(3); principal=a.number_input("Starting amount",1000.0,step=100.0); rate=b.number_input("Annual return (%)",7.0,step=.5); years=c.slider("Years",1,40,10)
    st.metric("Ending value",f"{principal*((1+rate/100)**years):,.2f}",f"{principal*((1+rate/100)**years)-principal:,.2f} growth")


def pipeline(meta: dict, rows: int):
    section("Data & Pipeline Monitor", "10 / PROVENANCE")
    st.markdown("This page reports what this local MVP actually knows. Infrastructure statuses are not fabricated.")
    st.warning("HDFS / Pig / Spark are documented as optional academic extensions. This Windows MVP does not claim they are running unless a verified local command has produced evidence.")
    statuses=[("Provider adapters","ready","Stooq · Coinbase · BLS · Treasury"),("Normalized schema","ready",f"{rows:,} market rows loaded"),("Offline replay","ready","deterministic fixtures, explicitly labelled"),("HDFS","not verified","run scripts/verify_bigdata.ps1"),("Pig MapReduce","not verified","run scripts/verify_bigdata.ps1"),("Spark","not verified","run scripts/verify_bigdata.ps1")]
    st.dataframe(pd.DataFrame(statuses,columns=["Stage","Status","Evidence"]).set_index("Stage"),use_container_width=True)
    with st.expander("Source metadata"):
        for symbol,info in meta.items(): st.write(symbol,info)
    st.download_button("Download current source manifest",pd.DataFrame([{"asset":k,**v} for k,v in meta.items()]).to_csv(index=False),"finscope-source-manifest.csv","text/csv")


def main():
    if "mode" not in st.session_state: st.session_state.mode="demo"
    pages=["Overview","Markets","Economics","Event Impact","Hypothesis Lab","Historical Replay","Relationship Explorer","Portfolio Lab","Company Fundamentals","Learn Finance","Data & Pipeline"]
    if "page" not in st.session_state: st.session_state.page="Overview"
    with st.sidebar:
        st.markdown("<div class='sidebar-brand'>FinScope ◒</div><div class='sidebar-copy'>Financial & economic intelligence laboratory.<br>Learn by investigating.</div>",unsafe_allow_html=True)
        mode=st.radio("Data mode",["demo","live"],index=0,help="Demo uses deterministic offline fixtures. Live attempts public endpoints and falls back visibly when unavailable.")
        st.session_state.mode=mode
        days=st.slider("History (trading days)",180,900,540,30)
        st.markdown("<div class='kicker' style='margin-top:1rem'>RESEARCH DESK</div>",unsafe_allow_html=True)
        page=st.radio("Navigate",pages,index=pages.index(st.session_state.page),label_visibility="collapsed")
        st.session_state.page=page
        st.markdown("<div class='source-note'>Educational research tool. Not investment advice.</div>",unsafe_allow_html=True)
    symbols=("SPY","QQQ","GLD","TLT","USO","BTC-USD")
    with st.spinner("Loading market tape…"):
        frame,meta=get_prices(symbols,mode,days)
    if page=="Overview": overview(frame,meta)
    elif page=="Markets": markets(frame)
    elif page=="Economics": economics()
    elif page=="Event Impact": event_impact(frame,meta)
    elif page=="Hypothesis Lab": hypothesis_lab(frame,meta)
    elif page=="Historical Replay": replay_and_relationship(frame,False,meta)
    elif page=="Relationship Explorer": replay_and_relationship(frame,True,meta)
    elif page=="Portfolio Lab": portfolio_lab(frame)
    elif page=="Company Fundamentals": fundamentals()
    elif page=="Learn Finance": learn()
    else: pipeline(meta,len(frame))


if __name__ == "__main__": main()
