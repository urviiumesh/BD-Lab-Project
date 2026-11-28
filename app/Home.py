from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics.education import CONCEPTS
from analytics.events import event_study
from analytics.hypotheses import HypothesisDefinition, run_hypothesis
from analytics.metrics import cumulative_returns, simple_returns
from ingestion.store import evidence_snapshot
from ingestion.providers import SECAdapter
from app.services.data_service import DataService


st.set_page_config(page_title="FinScope", page_icon="◈", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
:root { --ink:#192322; --muted:#64736d; --forest:#1f5c4d; --paper:#f7f6f1; --line:#dce3de; }
.stApp { background: var(--paper); color: var(--ink); }
[data-testid="stSidebar"] { background:#eef2ed; border-right:1px solid var(--line); }
.hero { padding: 1.2rem 0 1.8rem; border-bottom:1px solid var(--line); margin-bottom:1.5rem; }
.kicker { color:var(--forest); letter-spacing:.14em; text-transform:uppercase; font-size:.72rem; font-weight:700; }
.hero h1 { font-size:3rem; line-height:1; margin:.35rem 0; color:var(--ink); }
.muted { color:var(--muted); }
.source { font-size:.75rem; color:var(--muted); border-top:1px solid var(--line); padding-top:.5rem; }
.empty { border:1px dashed #aebdb5; padding:1rem; border-radius:.5rem; background:#fbfbf7; }
</style>
""", unsafe_allow_html=True)

service = DataService()


def title(name: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><div class="kicker">Financial & economic intelligence laboratory</div><h1>{name}</h1><div class="muted">{subtitle}</div></div>', unsafe_allow_html=True)


def empty(message: str) -> None:
    st.markdown(f'<div class="empty">{message}</div>', unsafe_allow_html=True)


def provenance(response) -> None:
    p = response.provenance
    text = f"Source: {p.provider} · mode: {p.mode} · observation: {p.observation_type} · retrieved: {p.retrieved_at.strftime('%Y-%m-%d %H:%M UTC')}"
    if response.error:
        text += f" · provider error: {response.error}"
    st.markdown(f'<div class="source">{text}<br>{p.source_url}</div>', unsafe_allow_html=True)


def overview() -> None:
    title("Overview", "A calm workspace for learning how economic observations and market prices interact.")
    a, b, c = st.columns(3)
    a.metric("Data posture", "Public + attributable")
    b.metric("Trading", "Research only")
    c.metric("Fabricated values", "Never")
    st.subheader("Latest available evidence")
    response = service.fetch_treasury()
    if response.ok and not response.data.empty:
        frame = response.data
        latest = frame.iloc[-1]
        st.dataframe(frame.tail(5), use_container_width=True, hide_index=True)
        st.caption(f"Latest curve observation: {latest.get('date', 'unknown')}")
    else:
        empty("Treasury data is not available right now. Use Markets to retry; no placeholder rates are shown.")
    provenance(response)
    st.info("Understand this: an observed market move and an economic explanation are different claims. FinScope keeps source facts separate from interpretation.")


def markets() -> None:
    title("Markets", "Explore a public crypto market feed or import legally obtained CSV history for other assets.")
    product = st.selectbox("Public instrument", ["BTC-USD", "ETH-USD"])
    response = service.fetch_coinbase(product)
    if response.ok and not response.data.empty:
        frame = response.data.copy()
        frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
        frame = frame.dropna(subset=["close"])
        frame["return"] = simple_returns(frame["close"]).reindex(frame.index)
        frame["cumulative_return"] = cumulative_returns(frame["return"].fillna(0)).values
        st.plotly_chart(px.line(frame, x="date", y="close", title=f"{product} price (USD)"), use_container_width=True)
        st.plotly_chart(px.line(frame, x="date", y="cumulative_return", title="Cumulative return"), use_container_width=True)
        st.dataframe(frame.tail(10), use_container_width=True, hide_index=True)
    else:
        empty("No Coinbase candles were returned. This is a provider failure or an unavailable network, not a synthetic demo series.")
    provenance(response)


def economics() -> None:
    title("Economics", "Definitions and historical observations retain their source, unit and publication frequency.")
    series = st.selectbox("BLS series", ["CUUR0000SA0", "CUUR0000SA0L1E", "LNS14000000", "CES0000000001"])
    response = service.fetch_bls(series, st.slider("Start year", 1990, 2025, 2015), 2025)
    if response.ok and not response.data.empty:
        frame = response.data
        st.plotly_chart(px.line(frame, x="date", y="value", title=f"BLS {series}"), use_container_width=True)
        st.dataframe(frame.tail(12), use_container_width=True, hide_index=True)
    else:
        empty("BLS returned no observations. Check the provider status or retry later.")
    provenance(response)
    st.info("Understand this: CPI is an index, unemployment is a percentage, and payroll employment is a level. Comparing them requires respecting units and frequency.")


def event_impact() -> None:
    title("Event Impact", "Align a dated event to actual sessions and show observed price behavior without claiming causation.")
    uploaded = st.file_uploader("Upload a CSV with date and price columns", type="csv")
    event = st.date_input("Event date")
    if uploaded is None:
        empty("Upload a real price history to run an event study. The app does not invent event or price records.")
        return
    frame = pd.read_csv(uploaded)
    if not {"date", "price"}.issubset(frame.columns):
        st.error("CSV must contain date and price columns.")
        return
    prices = frame.assign(date=pd.to_datetime(frame["date"], utc=True)).set_index("date")["price"]
    result = event_study(prices, pd.Timestamp(event, tz="UTC"), pre=st.slider("Pre-event sessions", 1, 60, 5), post=st.slider("Post-event sessions", 1, 60, 10))
    st.plotly_chart(px.line(result.reset_index(), x="relative_day", y="price", markers=True, title="Observed price around event session"), use_container_width=True)
    st.dataframe(result, use_container_width=True)
    st.warning("Observed alignment is not proof of causation. Consider other events, benchmarks and the selected window.")


def hypothesis_lab() -> None:
    title("Hypothesis Lab", "Run transparent association tests on aligned historical variables.")
    st.caption("Upload a CSV with two numeric columns. These tests do not forward-fill monthly observations into independent daily samples.")
    left, right = st.columns(2)
    x = left.text_input("Independent variable", "inflation")
    y = right.text_input("Dependent variable", "asset_return")
    method = st.selectbox("Method", ["pearson", "spearman"])
    uploaded = st.file_uploader("Aligned research dataset", type="csv", key="hypothesis")
    if uploaded is None:
        empty("No dataset selected. Select a real aligned dataset to produce a classified result.")
        return
    frame = pd.read_csv(uploaded)
    if x not in frame or y not in frame:
        st.error(f"Dataset must contain {x!r} and {y!r}.")
        return
    definition = HypothesisDefinition("custom", f"Does {x} relate to {y}?", x, y, st.selectbox("Expected direction", ["positive", "negative"]), method, st.number_input("Minimum observations", 2, 1000, 12))
    result = run_hypothesis(definition, frame)
    a, b, c = st.columns(3)
    a.metric("Classification", result.classification)
    b.metric("Observations", result.n)
    c.metric("p-value", "n/a" if result.p_value is None else f"{result.p_value:.4f}")
    st.write(result.warning)


def replay() -> None:
    title("Historical Replay", "Inspect a locally supplied historical market file as a point-in-time-limited replay.")
    response = service.load_local(st.text_input("CSV filename under data/", "raw/market_observations.csv"))
    if response.ok:
        st.dataframe(response.data.head(100), use_container_width=True, hide_index=True)
    else:
        empty(response.error or "No replay file loaded.")
    provenance(response)


def relationships() -> None:
    title("Relationship Explorer", "Compare co-movement without confusing trending price levels with returns.")
    uploaded = st.file_uploader("CSV with date plus numeric columns", type="csv", key="relationships")
    if uploaded is None:
        empty("Upload real observations to calculate correlations.")
        return
    frame = pd.read_csv(uploaded)
    numeric = frame.select_dtypes("number")
    if numeric.shape[1] < 2:
        empty("At least two numeric columns are required.")
        return
    st.dataframe(numeric.corr(), use_container_width=True)
    st.plotly_chart(px.imshow(numeric.corr(), text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1), use_container_width=True)


def portfolio() -> None:
    title("Portfolio Lab", "Construct a hypothetical portfolio from uploaded return observations.")
    uploaded = st.file_uploader("CSV of aligned returns (one column per asset)", type="csv", key="portfolio")
    if uploaded is None:
        empty("Upload returns to calculate portfolio behavior. No asset prices are assumed.")
        return
    frame = pd.read_csv(uploaded)
    numeric = frame.select_dtypes("number")
    weights = {col: st.number_input(f"Weight: {col}", 0.0, 1.0, 1 / len(numeric.columns)) for col in numeric.columns}
    selected = numeric[list(weights)]
    result = selected.mul(pd.Series(weights)).sum(axis=1)
    st.line_chart((1 + result).cumprod() - 1)
    st.write({"observations": len(result), "final cumulative return": float((1 + result).prod() - 1) if len(result) else None})


def fundamentals() -> None:
    title("Company Fundamentals", "SEC XBRL facts vary by issuer and tag; missing facts remain missing.")
    company = st.selectbox("Company", {"Apple": "0000320193", "Microsoft": "0000789019", "JPMorgan Chase": "0000019617"})
    if st.button("Fetch SEC company facts"):
        try:
            response = SECAdapter().fetch_company_facts(company)
        except Exception as exc:
            st.error(f"SEC provider error: {exc}")
            return
        if response.ok and not response.data.empty:
            st.dataframe(response.data.sort_values("date").tail(100), use_container_width=True, hide_index=True)
        else:
            empty("SEC returned no supported XBRL facts for this issuer. Missing tags are not substituted.")
        provenance(response)
    st.caption("Values are reported facts, not a valuation recommendation. XBRL tags, fiscal periods and restatements can differ across issuers.")


def learn() -> None:
    title("Learn Finance", "Progress from foundational concepts to evidence-aware research language.")
    concept = st.selectbox("Concept", list(CONCEPTS))
    level = st.radio("Explanation level", ["Beginner", "Intermediate", "Advanced"], horizontal=True)
    text, _ = CONCEPTS[concept]
    st.subheader(concept)
    st.write(text)
    st.info(f"Selected explanation level: {level}. The key habit is to name the data source, unit and limitation.")
    if concept == "Returns and compounding":
        principal = st.number_input("Starting amount", 1.0, 1_000_000.0, 1000.0)
        rate = st.number_input("Annual return", -0.99, 10.0, 0.08)
        years = st.number_input("Years", 1, 100, 10)
        st.metric("Compounded value", f"{principal * (1 + rate) ** years:,.2f}")


def pipeline() -> None:
    title("Data & Pipeline", "Evidence first: this monitor reads files that actually exist under data/evidence or data/processed.")
    snapshot = evidence_snapshot()
    if snapshot.empty:
        empty("No pipeline evidence files found. Provider availability and processing status are not inferred.")
    else:
        st.dataframe(snapshot, use_container_width=True, hide_index=True)
        st.metric("Evidence files", len(snapshot))
    st.caption("Expected evidence fields: component, status, records, updated_at and a message. Hadoop/Spark/Pig status is shown only when an evidence file is present.")


PAGES = {"Overview": overview, "Markets": markets, "Economics": economics, "Event Impact": event_impact, "Hypothesis Lab": hypothesis_lab, "Historical Replay": replay, "Relationship Explorer": relationships, "Portfolio Lab": portfolio, "Company Fundamentals": fundamentals, "Learn Finance": learn, "Data & Pipeline": pipeline}
with st.sidebar:
    st.markdown("## ◈ FinScope")
    st.caption("Research before narrative")
    selected = st.radio("Navigate", list(PAGES))
    st.divider()
    st.caption("Data mode")
    st.selectbox("Mode", ["Live public data", "Offline local files"], label_visibility="collapsed")
PAGES[selected]()
