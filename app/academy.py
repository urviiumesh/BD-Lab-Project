"""Finance Academy: ten lessons from first principles to market crises, each
with an interactive lab (several use the real FRED data) and a short quiz."""

from __future__ import annotations

from math import erfc, sqrt

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app import theme
from app.data import GAME, available_series, load_series

# ───────────────────────── labs ─────────────────────────


def lab_returns() -> None:
    st.markdown("##### Recovery calculator")
    loss = st.slider("Your investment falls by (%)", 1, 95, 50, key="lab1_loss")
    needed = (1 / (1 - loss / 100) - 1) * 100
    c1, c2 = st.columns(2)
    c1.metric("Loss", f"−{loss}%")
    c2.metric("Gain needed to get back to even", f"+{needed:,.0f}%")
    xs = np.arange(1, 96)
    fig = go.Figure(go.Scatter(x=xs, y=(1 / (1 - xs / 100) - 1) * 100, line=dict(color=theme.ACCENT), name="Gain needed"))
    fig.add_trace(go.Scatter(x=[loss], y=[needed], mode="markers", marker=dict(size=12, color=theme.AMBER), name="Your loss"))
    fig.update_xaxes(title_text="Loss (%)")
    fig.update_yaxes(title_text="Gain needed (%)", type="log")
    st.plotly_chart(theme.style_figure(fig, 300), use_container_width=True, config={"displaylogo": False})
    st.caption("This asymmetry is why the dot-com crash (−78%) needed a gain of about 355% to recover, and why avoiding big losses matters.")


def lab_compounding() -> None:
    st.markdown("##### Compound growth and the real cost of inflation")
    a, b, c, d = st.columns(4)
    start = a.number_input("Starting amount ($)", 100, 1_000_000, 1000, step=100, key="lab2_start")
    rate = b.slider("Annual return (%)", 0.0, 15.0, 6.0, 0.5, key="lab2_rate")
    inflation = c.slider("Inflation (%)", 0.0, 12.0, 3.0, 0.5, key="lab2_inf")
    years = d.slider("Years", 1, 50, 25, key="lab2_years")
    t = np.arange(0, years + 1)
    nominal = start * (1 + rate / 100) ** t
    real = nominal / (1 + inflation / 100) ** t
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=nominal, name="Nominal value", line=dict(color=theme.ACCENT)))
    fig.add_trace(go.Scatter(x=t, y=real, name="Value in today’s money", line=dict(color=theme.AMBER)))
    fig.update_xaxes(title_text="Years")
    fig.update_yaxes(title_text="Dollars")
    st.plotly_chart(theme.style_figure(fig, 310), use_container_width=True, config={"displaylogo": False})
    doubling = 72 / rate if rate else float("inf")
    st.write(
        f"After {years} years, ${start:,.0f} becomes **${nominal[-1]:,.0f}**, but buys only **${real[-1]:,.0f}** worth of today’s goods. "
        f"Rule of 72: at {rate:.1f}% money doubles in about **{doubling:.1f} years**."
    )
    if "Inflation, CPI year-on-year (%)" in available_series():
        st.markdown("##### Real data: what has a dollar lost since the year you pick?")
        cpi = pd.read_csv(GAME / "CPIAUCSL.csv")
        cpi["observation_date"] = pd.to_datetime(cpi["observation_date"])
        cpi = cpi.set_index("observation_date")["CPIAUCSL"]
        year = st.slider("Starting year", 1950, 2020, 1971, key="lab2_year")
        first = cpi[cpi.index.year == year].mean()
        latest = cpi.iloc[-1]
        st.write(f"Consumer prices are about **{latest / first:,.1f}×** their {year} level. A basket that cost $100 in {year} costs about **${100 * latest / first:,.0f}** now. "
                 f"Equivalently, $100 saved in {year} and left in cash buys only **${100 * first / latest:,.0f}** worth today.")


def lab_policy() -> None:
    st.markdown("##### Policy rate, inflation and jobs, 1954 to today")
    labels = ["Fed funds rate (%)", "Inflation, CPI year-on-year (%)", "Unemployment rate (%)"]
    if not all(label in available_series() for label in labels):
        st.info("Run the data download to enable this lab.")
        return
    frame = pd.concat({label: load_series(label).resample("MS").last() for label in labels}, axis=1).dropna(how="all")
    start, end = st.slider("Years", 1955, 2026, (1965, 2026), key="lab3_years")
    frame = frame[(frame.index.year >= start) & (frame.index.year <= end)]
    fig = go.Figure()
    for label, color in zip(labels, [theme.ACCENT, theme.AMBER, theme.GREEN]):
        fig.add_trace(go.Scatter(x=frame.index, y=frame[label], name=label, line=dict(color=color, width=1.8)))
    fig.update_yaxes(title_text="Percent")
    st.plotly_chart(theme.style_figure(fig, 380), use_container_width=True, config={"displaylogo": False})
    st.caption("Try 1972–1983: inflation climbs through the 1970s and the Fed finally raises rates above 15% in 1980–81, at the cost of unemployment above 10%. "
               "Compare 2021–2023 for the most recent echo.")


def bond_price(face: float, coupon: float, years: int, yld: float) -> float:
    t = np.arange(1, years + 1)
    return float(np.sum(coupon / (1 + yld) ** t) + face / (1 + yld) ** years)


def lab_bonds() -> None:
    st.markdown("##### Bond price calculator")
    a, b, c = st.columns(3)
    coupon = a.slider("Coupon (% of face value)", 0.0, 10.0, 4.0, 0.25, key="lab4_coupon")
    years = b.slider("Years to maturity", 1, 30, 10, key="lab4_years")
    yld = c.slider("Market yield (%)", 0.25, 12.0, 4.0, 0.25, key="lab4_yield")
    price = bond_price(100, coupon, years, yld / 100)
    yields = np.arange(0.5, 12.01, 0.25)
    prices = [bond_price(100, coupon, years, y / 100) for y in yields]
    fig = go.Figure(go.Scatter(x=yields, y=prices, line=dict(color=theme.ACCENT), name="Bond price"))
    fig.add_trace(go.Scatter(x=[yld], y=[price], mode="markers", marker=dict(size=12, color=theme.AMBER), name="Selected"))
    fig.update_xaxes(title_text="Market yield (%)")
    fig.update_yaxes(title_text="Price per $100 of face value")
    st.plotly_chart(theme.style_figure(fig, 300), use_container_width=True, config={"displaylogo": False})
    up = bond_price(100, coupon, years, (yld + 1) / 100) / price - 1
    st.write(f"At a {yld:.2f}% yield this bond is worth **${price:,.2f}**. If yields rise one percentage point, its price changes by **{up:+.1%}**. Longer bonds swing more, which is what sank banks holding long bonds when rates jumped in 2022–23.")
    if "Yield curve 10y minus 2y (%)" in available_series():
        st.markdown("##### Real data: the yield curve (10-year minus 2-year)")
        curve = load_series("Yield curve 10y minus 2y (%)")
        fig2 = go.Figure(go.Scatter(x=curve.index, y=curve, line=dict(color=theme.AMBER, width=1.3), name="10y − 2y"))
        fig2.add_hline(y=0, line_dash="dash", line_color=theme.MUTED)
        fig2.update_yaxes(title_text="Percentage points")
        st.plotly_chart(theme.style_figure(fig2, 300), use_container_width=True, config={"displaylogo": False})
        st.caption("Dips below the dashed line are inversions: short-term yields above long-term yields. They preceded most US recessions since the 1970s, though timing varies and 2022–2024 was a long inversion.")


def lab_valuation() -> None:
    st.markdown("##### Present value: why distant profits are fragile")
    a, b = st.columns(2)
    rate = a.slider("Discount rate (%)", 1.0, 15.0, 5.0, 0.5, key="lab5_rate")
    payoff = b.number_input("Future payment ($)", 10, 10_000, 100, key="lab5_pay")
    years = np.arange(1, 31)
    pv = payoff / (1 + rate / 100) ** years
    fig = go.Figure(go.Scatter(x=years, y=pv, line=dict(color=theme.ACCENT), name="Present value"))
    fig.update_xaxes(title_text="Years until you receive it")
    fig.update_yaxes(title_text="Worth today ($)")
    st.plotly_chart(theme.style_figure(fig, 290), use_container_width=True, config={"displaylogo": False})
    near, far = payoff / (1 + rate / 100) ** 5, payoff / (1 + rate / 100) ** 20
    up_near, up_far = payoff / (1 + (rate + 2) / 100) ** 5, payoff / (1 + (rate + 2) / 100) ** 20
    st.write(
        f"At {rate:.1f}%: a payment in 5 years is worth **${near:,.2f}**, in 20 years **${far:,.2f}**. If the rate rises two points, the 5-year payment falls {up_near / near - 1:.1%} "
        f"but the 20-year payment falls **{up_far / far - 1:.1%}**. That is why growth stocks fell hardest when rates rose in 2022."
    )
    st.markdown("##### Price-to-earnings in one line")
    p, e = st.columns(2)
    price = p.number_input("Share price ($)", 1.0, 5000.0, 100.0, key="lab5_price")
    earnings = e.number_input("Earnings per share, last 12 months ($)", 0.1, 500.0, 5.0, key="lab5_eps")
    st.write(f"P/E ratio: **{price / earnings:.1f}**. Earnings yield: **{earnings / price:.1%}**, which you can compare with a bond’s yield. At the peak of the 1989 Japanese bubble the Nikkei traded above 60 times earnings, an earnings yield under 1.7%.")


def lab_risk() -> None:
    st.markdown("##### Turn the VIX into a daily move")
    vix = st.slider("VIX level", 10, 90, 20, key="lab6_vix")
    daily = vix / sqrt(252)
    st.write(f"A VIX of **{vix}** implies the S&P 500 might typically move about **{daily:.2f}%** a day (VIX ÷ √252) and **{vix / sqrt(12):.1f}%** over a month, in either direction.")
    st.markdown("##### Real data: how rare are 'impossible' days?")
    if "Nasdaq Composite" not in available_series():
        return
    prices = load_series("Nasdaq Composite")
    returns = prices.pct_change().dropna()
    sigma = returns.std()
    k = st.slider("Threshold (in standard deviations)", 2.0, 8.0, 4.0, 0.5, key="lab6_k")
    expected = erfc(k / sqrt(2))
    observed = (returns.abs() >= k * sigma).mean()
    c1, c2, c3 = st.columns(3)
    c1.metric("Daily standard deviation", f"{sigma:.2%}")
    c2.metric(f"Days ≥ {k:g}σ if returns were normal", f"{expected * len(returns):,.1f}")
    c3.metric(f"Actual Nasdaq days ≥ {k:g}σ", f"{int((returns.abs() >= k * sigma).sum()):,}")
    st.caption(f"Across {len(returns):,} Nasdaq sessions since 1971, extreme days occur far more often than a bell curve predicts. These fat tails are why risk models that assume normality fail in crises, and why this game scores moves in units of typical daily swings.")
    st.write(f"Observed share of days beyond {k:g}σ: **{observed:.3%}**, versus {expected:.4%} for a normal distribution.")


def lab_leverage() -> None:
    st.markdown("##### Leverage simulator")
    a, b, c = st.columns(3)
    equity = a.number_input("Your own money ($)", 100, 100_000, 1000, key="lab7_eq")
    lev = b.slider("Leverage (assets per $1 of your money)", 1, 30, 10, key="lab7_lev")
    move = c.slider("Asset price move (%)", -30.0, 30.0, -5.0, 0.5, key="lab7_move")
    assets = equity * lev
    pnl = assets * move / 100
    remaining = max(equity + pnl, 0)
    st.write(f"You control **${assets:,.0f}** of assets. A {move:+.1f}% move changes your equity by **${pnl:+,.0f}**, leaving **${remaining:,.0f}** ({(remaining / equity - 1):+.0%}).")
    wipe = 100 / lev
    st.markdown(f"**Wipeout level:** a fall of just **{wipe:.1f}%** erases all your equity. LTCM, Lehman, the 2018 volatility funds and FX brokers in 2015 all learned this arithmetic.")
    moves = np.linspace(-30, 30, 121)
    fig = go.Figure()
    for lv, color in [(1, theme.MUTED), (5, theme.GREEN), (lev, theme.ACCENT)]:
        fig.add_trace(go.Scatter(x=moves, y=np.maximum(-100, moves * lv), name=f"{lv}× leverage", line=dict(color=color)))
    fig.update_xaxes(title_text="Asset move (%)")
    fig.update_yaxes(title_text="Change in your equity (%)", range=[-105, 300])
    st.plotly_chart(theme.style_figure(fig, 300), use_container_width=True, config={"displaylogo": False})


def lab_fx() -> None:
    st.markdown("##### Reading an exchange-rate quote")
    base = st.number_input("Yen per US dollar", 50.0, 400.0, 240.0, key="lab8_rate")
    new = st.number_input("New yen per US dollar", 50.0, 400.0, 232.0, key="lab8_new")
    dollar = new / base - 1
    yen = base / new - 1
    c1, c2 = st.columns(2)
    c1.metric("Dollar vs yen", f"{dollar:+.2%}")
    c2.metric("Yen vs dollar", f"{yen:+.2%}")
    st.caption("When the quote is 'yen per dollar', a lower number means a stronger yen. The dollar's fall and the yen's rise are different percentages because the base is different.")
    options = [l for l in ["Yen per US dollar", "US dollars per British pound", "Swiss francs per US dollar", "Thai baht per US dollar"] if l in available_series()]
    if options:
        label = st.selectbox("Real data: exchange rate history", options, key="lab8_series")
        series = load_series(label)
        fig = go.Figure(go.Scatter(x=series.index, y=series, line=dict(color=theme.ACCENT), name=label))
        st.plotly_chart(theme.style_figure(fig, 300), use_container_width=True, config={"displaylogo": False})
        st.caption("Look for pegs: flat stretches that end in a jump. Thai baht before July 1997, sterling before September 1992 and the Swiss franc before January 2015 are textbook examples.")


def lab_diversification() -> None:
    st.markdown("##### Do two assets move together?")
    options = [l for l in ["S&P 500", "Nasdaq Composite", "Nikkei 225", "WTI crude oil ($/barrel)", "Bitcoin (US dollars)", "Yen per US dollar", "10-year Treasury yield (%)"] if l in available_series()]
    if len(options) < 2:
        st.info("Run the data download to enable this lab.")
        return
    a, b = st.columns(2)
    first = a.selectbox("Asset A", options, index=0, key="lab9_a")
    second = b.selectbox("Asset B", options, index=min(2, len(options) - 1), key="lab9_b")
    if first == second:
        st.warning("Choose two different assets.")
        return
    df = pd.concat([load_series(first).pct_change(), load_series(second).pct_change()], axis=1, join="inner").dropna()
    df = df[(df.abs() < 5).all(axis=1)]
    df.columns = ["A", "B"]
    corr = df.corr().iloc[0, 1]
    weight = st.slider(f"Weight in {first} (rest in {second}) %", 0, 100, 50, key="lab9_w") / 100
    port = weight * df["A"] + (1 - weight) * df["B"]
    ann = lambda s: s.std() * sqrt(252)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Correlation of daily moves", f"{corr:+.2f}")
    c2.metric(f"Volatility of {first.split(' (')[0]}", f"{ann(df['A']):.0%}")
    c3.metric(f"Volatility of {second.split(' (')[0]}", f"{ann(df['B']):.0%}")
    c4.metric("Volatility of the mix", f"{ann(port):.0%}")
    rolling = df["A"].rolling(252).corr(df["B"]).dropna()
    fig = go.Figure(go.Scatter(x=rolling.index, y=rolling, line=dict(color=theme.AMBER), name="One-year rolling correlation"))
    fig.add_hline(y=0, line_dash="dash", line_color=theme.MUTED)
    fig.update_yaxes(range=[-1, 1])
    st.plotly_chart(theme.style_figure(fig, 280), use_container_width=True, config={"displaylogo": False})
    st.caption(f"Based on {len(df):,} overlapping days. A mix is less volatile than its parts only when correlation is below 1, and correlations tend to jump toward 1 in crises, exactly when you want diversification most. Yield 'returns' here are percentage changes in the yield itself.")


def lab_forecasting() -> None:
    st.markdown("##### How a calibration score works")
    a, b = st.columns(2)
    conf = a.slider("You said you were this sure of the direction (%)", 50, 100, 80, 5, key="lab10_conf")
    right = b.radio("The direction was", ["Right", "Wrong"], horizontal=True, key="lab10_right") == "Right"
    from app.engine import calibration_points
    points, brier = calibration_points(conf / 100, right)
    st.metric("Calibration points", f"{points:+d}", f"Brier score {brier:.2f}", delta_color="off")
    st.caption("The Brier score is the squared gap between your stated probability and what happened. 0 is perfect, 0.25 is what a 50% guess earns every time, and 1 is certain and wrong.")
    if "Nasdaq Composite" in available_series():
        r = load_series("Nasdaq Composite").pct_change().dropna()
        st.markdown("##### Base rates: what does 'no information' look like?")
        c1, c2, c3 = st.columns(3)
        c1.metric("Share of Nasdaq days that were up", f"{(r > 0).mean():.1%}")
        c2.metric("Typical absolute daily move", f"{r.abs().median():.2%}")
        c3.metric("Days moving more than 3%", f"{(r.abs() > 0.03).mean():.1%}")
        st.caption("A fair forecaster starts from the base rate (slightly more up days than down) and the typical size, then adjusts for evidence. Beating that baseline consistently is hard, which is the honest point of the game.")


LESSONS = {
    "1 · Markets, indexes and returns": dict(
        start=[
            "A **share** is a small ownership stake in a company. When you buy one you share in its profits and losses. A **market** is a place, usually electronic, where buyers and sellers agree on prices.",
            "An **index** such as the S&P 500, Nasdaq Composite or Nikkei 225 tracks a basket of shares to summarise a whole market. Most indexes give bigger companies more weight. The **close** is the index level at the end of a session. A **return** measures the change as a percentage of where you started, so it works for any starting price.",
        ],
        build=[
            "Percent changes are not symmetrical. A fall from 100 to 50 is −50%, but getting back needs +100%. The bigger the fall, the more disproportionate the climb back. That is why large drawdowns, like −78% on the Nasdaq after 2000, took over fifteen years to repair.",
            "A **price index** excludes dividends, the cash companies pay shareholders. A **total return** counts them. Over decades dividends reinvested make a large difference. Also keep in mind that some quotes are not prices of stocks: exchange rates, bond yields and crypto all have their own conventions, which you will meet in the case files.",
        ],
        links="Case 04 (a −11% and then −9% sequence) and case 09 (the dot-com plunge) show how large moves are measured in percent, not points.",
        lab=lab_returns,
        quiz=[("An index falls 20%. Roughly what gain is needed to return to its previous level?", ["20%", "25%", "40%", "50%"], 1, "1 ÷ 0.8 = 1.25, so you need +25%."),
              ("What does a return measure?", ["The change in points", "The change as a percentage of the starting value", "The company’s profit", "The number of shares traded"], 1, "Percent returns let you compare a 100-point index with a 25,000-point one.")],
    ),
    "2 · Compounding and inflation": dict(
        start=[
            "**Compounding** means earning returns on your earlier returns. A balance growing 7% a year doubles in about ten years and quadruples in twenty. The **rule of 72** estimates doubling time: divide 72 by the annual return.",
            "**Inflation** is a general rise in prices: the same money buys less. If prices rise 3% a year, a $100 note buys only about $74 of today’s goods in ten years. Measured by CPI, the consumer price index, which tracks the cost of a typical household basket.",
        ],
        build=[
            "What matters for your wealth is the **real return**: the return after inflation. Cash earning 1% in a year with 3% inflation loses purchasing power. Savers and borrowers are affected in opposite ways: inflation helps people who owe fixed amounts and hurts those who hold cash.",
            "This explains why central banks care so much about inflation expectations. If people believe prices will keep jumping, they demand higher wages and raise prices, making it self-fulfilling. The 1970s (cases 01 and 02) and 2021–22 (cases 20–23) are the great modern examples.",
        ],
        links="Cases 01, 02, 20 and 22 are all about inflation in different decades.",
        lab=lab_compounding,
        quiz=[("At 6% a year, about how long does money take to double?", ["6 years", "12 years", "24 years", "36 years"], 1, "72 ÷ 6 = 12 years."),
              ("You earn 2% while inflation runs at 4%. Your real return is…", ["+6%", "+2%", "about −2%", "0%"], 2, "Real return ≈ nominal minus inflation: 2 − 4 = −2%.")],
    ),
    "3 · Central banks, rates and jobs": dict(
        start=[
            "A **central bank**, such as the US Federal Reserve, manages the money supply and short-term interest rates. Its two usual goals are stable prices and maximum employment. Its main tool is the policy rate (the **federal funds rate** in the US), which influences what banks charge everyone else to borrow.",
            "**Raising** rates makes loans more expensive, cooling spending and inflation. **Cutting** rates makes borrowing cheaper and can stimulate growth. Unusual situations lead central banks to use **quantitative easing**: buying bonds to push longer-term rates down.",
        ],
        build=[
            "Markets trade on **expectations** of policy, not just on decisions. If investors expect a quarter-point rise and the bank delivers it, prices barely move. If it delivers half a point, that surprise matters. That is why the same headline can move prices up one day and down the next.",
            "Employment data matter because strong hiring supports spending but may lead to tighter policy. The **unemployment rate** counts people out of work who are looking. **Payrolls** count jobs added. A weak jobs report can mean slower growth (bad for profits) or more rate cuts (good for valuations), so context decides.",
        ],
        links="Cases 02 (Volcker), 20 (rate repricing), 22 and 23 (inflation reports), 27 (a Fed cut).",
        lab=lab_policy,
        quiz=[("Why can a rate rise that was fully expected barely move the market?", ["Because rates never matter", "Because expectations were already in prices", "Because markets are closed", "Because banks ignore it"], 1, "Prices reflect expectations. Only the surprise part is new information."),
              ("Quantitative easing is…", ["A tax cut", "Central bank purchases of bonds", "A cap on bank profits", "A rise in the policy rate"], 1, "QE injects money by buying bonds, lowering longer-term yields.")],
    ),
    "4 · Bonds, yields and the yield curve": dict(
        start=[
            "A **bond** is a loan you make to a government or company. It pays regular interest (the **coupon**) and returns the **face value** at maturity. The **yield** is the return you earn at the current price.",
            "Bond prices and yields move in **opposite directions**. If new bonds pay 5%, an older bond paying 3% is less attractive, so its price falls until its yield matches. Longer bonds are more sensitive to rate changes than shorter ones.",
        ],
        build=[
            "The **yield curve** plots yields across maturities. Normally longer bonds pay more. When short-term yields exceed long-term yields, the curve is **inverted**, which has often signalled expected economic weakness or rate cuts. The gap between the 10-year and 2-year yields is a standard gauge.",
            "Government bonds are called **safe** because the government can create its own currency, but they are not riskless: rising rates hurt their prices. In 2023 this exact mechanism, long bonds losing value as rates rose, undermined Silicon Valley Bank (case 25). In fear, investors often buy Treasuries even when the US itself is the source of fear, as in case 13.",
        ],
        links="Cases 13 (downgrade yet a Treasury rally), 20 (yields rising), 25 (bond losses cause a bank run), 27 (the Fed cuts yet long yields rise).",
        lab=lab_bonds,
        quiz=[("Market yields rise. What happens to the price of an existing fixed-rate bond?", ["It rises", "It falls", "It stays the same", "It doubles"], 1, "Its fixed coupon is now less attractive, so buyers pay less."),
              ("An inverted yield curve means…", ["Long yields exceed short yields", "Short yields exceed long yields", "All yields are zero", "Bonds are free"], 1, "Short-term rates higher than long-term ones are an inversion.")],
    ),
    "5 · Valuation: what is a share worth?": dict(
        start=[
            "A share’s fair value is, in theory, the **present value** of all the cash it will pay you in the future. Money today is worth more than the same money later because you can invest it or because inflation erodes it. **Discounting** converts future payments into today’s money using a **discount rate**.",
            "A common shortcut is the **price-to-earnings (P/E) ratio**: price divided by annual earnings per share. A P/E of 20 means you pay $20 for each $1 of yearly profit. Its inverse is the **earnings yield**, which you can compare to a bond’s yield.",
        ],
        build=[
            "Higher discount rates reduce all future values, but they cut distant ones much more. A company expected to earn most of its profits 15 years from now is much more vulnerable to rising rates than one earning cash today. That is what happened in 2000 and again in 2022 to the most expensive growth stocks.",
            "**Bubbles** appear when prices are justified only by the hope of selling to someone else at an even higher price. Warning signs include extreme P/E ratios, borrowing to buy, and stories that say 'this time is different'. Japan in 1989 (case 05) and the dot-com era (case 09) are textbook cases.",
        ],
        links="Cases 05 (Japan), 09 (dot-com) and 20 (rate repricing).",
        lab=lab_valuation,
        quiz=[("Which is most hurt when the discount rate rises?", ["A company paying large dividends today", "A company whose profits are expected far in the future", "Cash", "A short-term bill"], 1, "Distant cash flows are divided by a larger compounded factor."),
              ("A share trades at $60 with $3 of earnings per share. The P/E is…", ["3", "20", "60", "180"], 1, "60 ÷ 3 = 20.")],
    ),
    "6 · Risk, volatility and the VIX": dict(
        start=[
            "**Volatility** is the size of price swings. It is measured with the **standard deviation** of returns, often called **sigma (σ)**. A day moving 2σ is unusual, 3σ is rare. The **VIX** reports the volatility that options traders expect for the S&P 500 over the next month, in annualised percent. Divide by about 16 (√252) to get a typical daily move.",
            "Volatility is **not** direction. A high VIX says wide outcomes in both directions are priced, and it tends to jump when markets fall because investors pay up for protection. It is often called the fear gauge.",
        ],
        build=[
            "Real markets have **fat tails**: extreme moves occur far more often than a bell curve suggests. The Black Monday fall of 1987 was over 20σ by some models, an event that should never happen in the age of the universe. Models were wrong, not the world. That is why prudent investors ask 'what if the worst case is much worse?'.",
            "Volatility **clusters**: calm periods tend to continue until they do not, and turbulent periods persist. This is why Night Market measures every case in units of its own typical daily move, and why scoring rewards respecting size.",
        ],
        links="Cases 04 (Black Monday), 16 (volatility products), 17–19 (the 2020 crash), 28 (VIX above 50).",
        lab=lab_risk,
        quiz=[("The VIX is 32. About how big is the implied daily move?", ["0.2%", "2%", "32%", "0.5%"], 1, "32 ÷ √252 ≈ 2.0%."),
              ("What are 'fat tails'?", ["Large moves happen more often than a normal curve predicts", "Prices always rise", "Stocks pay big dividends", "Volatility is zero"], 0, "Real return distributions have more extreme observations than bell-curve models imply.")],
    ),
    "7 · Leverage, liquidity and runs": dict(
        start=[
            "**Leverage** means using borrowed money to hold a larger position than your own cash would allow. A 10× leveraged position earns ten times the return of your own money on the way up and loses ten times as much on the way down. A 10% fall wipes out the equity.",
            "**Liquidity** is how easily you can sell an asset without moving its price. Cash is very liquid; a house is not. Liquidity can disappear exactly when everyone wants to sell, which is why crashes feel so violent.",
        ],
        build=[
            "Banks are a leveraged and illiquid business: they borrow short (deposits) and lend long (mortgages, bonds). That works as long as depositors do not all ask for their money at once. A **bank run** happens when they do, often triggered by a fear that others will. Deposit insurance and central bank lending exist to stop runs, and the weakness of crypto exchanges is that they have neither (case 24).",
            "In a **forced sale**, a leveraged investor sells not because they want to but because lenders demand cash. Their selling pushes prices down, which forces others to sell. Cases 04, 08, 11, 25 and 26 are variations of this feedback loop.",
        ],
        links="Cases 04, 08, 11, 14, 16, 24, 25 and 26.",
        lab=lab_leverage,
        quiz=[("With 20× leverage, a fall of how much erases your equity?", ["20%", "10%", "5%", "1%"], 2, "100 ÷ 20 = 5%."),
              ("What is a bank run?", ["Many depositors withdraw at once", "A race", "A bank paying high interest", "A merger"], 0, "Because banks lend out most deposits, they cannot repay everyone simultaneously.")],
    ),
    "8 · Currencies, pegs and crises": dict(
        start=[
            "An **exchange rate** is the price of one currency in another. It is always quoted as a pair, so be careful about which way it goes: '240 yen per dollar' falling to '232' means the yen got **stronger**. Currencies reflect interest rates, inflation, trade and confidence.",
            "Some countries try to fix their rate with a **peg** or a band. To defend it they need foreign **reserves** to buy their own currency and willingness to raise rates, even in a recession. When traders doubt either, they attack the peg.",
        ],
        build=[
            "Pegs end in sudden jumps rather than gradual slides, so they are risky for anyone who borrowed in a foreign currency. A **currency mismatch**, earning baht while owing dollars, turned the 1997 Thai devaluation into a regional crisis (case 07). Pegs are not only for poor countries: Britain left the ERM in 1992 (case 06) and Switzerland abandoned its floor in 2015 (case 14).",
            "Governments can also **intervene together** to move rates deliberately, as in the 1985 Plaza Accord (case 03), or lose control of the system, as in 1971 when the dollar’s link to gold ended (case 01) and floating rates emerged.",
        ],
        links="Cases 01, 03, 06, 07, 14 and 15.",
        lab=lab_fx,
        quiz=[("The quote 'dollars per pound' falls from 1.48 to 1.36. The pound is…", ["Stronger", "Weaker", "Unchanged", "Pegged"], 1, "Each pound now buys fewer dollars."),
              ("Why do pegs often fail suddenly?", ["Because speculators sell once they doubt the government can keep defending it", "Because pegs are illegal", "Because inflation is zero", "Because they are too cheap"], 0, "Credibility breaks quickly, and defending the peg gets more expensive as people sell.")],
    ),
    "9 · Diversification and correlation": dict(
        start=[
            "**Diversification** means spreading money across assets that do not move perfectly together, so one setback does not sink the whole portfolio. **Correlation** measures how closely two assets move, from −1 (opposite) through 0 (unrelated) to +1 (identical).",
            "If two assets with the same volatility have a correlation below 1, a portfolio of both is less volatile than either alone. That is a rare free lunch in finance: you reduce risk without reducing the average return.",
        ],
        build=[
            "The catch is that correlations are not constant. In crises, many assets fall together because investors sell whatever they can to raise cash, which is exactly when diversification is needed. In March 2020 stocks, corporate bonds and even gold fell at the same time before central banks intervened (case 19).",
            "Different sources of risk can still help. Government bonds often rise when stocks fall in a growth scare, but in 2022, when inflation was the problem, both stocks and bonds fell together (case 20). Diversification works best when you understand what each asset depends on.",
        ],
        links="Cases 13 (bonds rally when stocks fall), 19 and 20.",
        lab=lab_diversification,
        quiz=[("A correlation of +1 means…", ["The assets move exactly together", "They move in opposite directions", "They are unrelated", "They are the same price"], 0, "Perfect positive correlation gives no diversification."),
              ("When does diversification most often disappoint?", ["In calm markets", "In crises when correlations jump", "On weekends", "Never"], 1, "Stress makes many assets sell off together.")],
    ),
    "10 · Behaviour, bubbles and forecasting well": dict(
        start=[
            "Markets are made of people, so psychology matters. **Herding** means copying others. **Anchoring** means being stuck on a reference number such as the price you paid. **Loss aversion** means feeling losses more than equal gains. **Overconfidence** means believing your estimates are more accurate than they are.",
            "A **bubble** is a feedback loop of rising prices, rising stories, and rising borrowing. A **panic** is the reverse. Both appear in the case files: 1987, 1989, 2000, 2008, 2018, 2022 and 2025.",
        ],
        build=[
            "Good forecasting is a skill that can be measured. Start from the **base rate**, such as how often markets rise on an ordinary day, and then adjust for evidence. State your **confidence** as a probability, then check later whether things you called 70% likely happened about 70% of the time. That is **calibration**, and it is what the confidence slider trains.",
            "Beware of **hindsight bias**: after the answer is known, it always looks obvious. That is why this game hides the event, forces a number, and makes you rate your confidence before the reveal. After each case, ask what you knew, what you weighed, and what surprised you.",
        ],
        links="Every case. The summary at the end of a run shows your calibration and style.",
        lab=lab_forecasting,
        quiz=[("What does being well calibrated mean?", ["Always being right", "Events you call 70% likely happen about 70% of the time", "Never changing your mind", "Predicting only large moves"], 1, "Calibration compares stated confidence with actual frequency."),
              ("What is hindsight bias?", ["Believing after the fact that an outcome was obvious", "Looking at charts", "A type of tax", "Selling early"], 0, "Once you know what happened, the signals seem clearer than they were at the time.")],
    ),
}


def render_academy() -> None:
    state = st.session_state
    profile = state.profile
    st.caption("Learn the ideas behind the cases")
    st.title("Finance Academy")
    st.write(
        "Ten short lessons take you from what a share is to how crises spread. Each has a hands-on lab (several use the real market data behind the game) and a two-question check. "
        "Passing a check earns 30 XP and counts toward the Student badge. Lessons can be read in any order."
    )
    done = profile["lessons"]
    st.markdown(f'<div class="nm-bar"><div style="width:{len(done) / len(LESSONS):.0%}"></div></div>', unsafe_allow_html=True)
    st.caption(f"{len(done)} of {len(LESSONS)} lessons completed")
    names = list(LESSONS)
    lesson = st.selectbox("Choose a lesson", names, format_func=lambda n: ("✓ " if n in done else "") + n)
    spec = LESSONS[lesson]
    reading, practice = st.columns([1.1, 1.25], gap="large")
    with reading:
        st.subheader("Start here")
        for paragraph in spec["start"]:
            st.write(paragraph)
        st.subheader("Build on it")
        for paragraph in spec["build"]:
            st.write(paragraph)
        st.markdown(f'<div class="nm-quote"><b>See it in the cases:</b> {spec["links"]}</div>', unsafe_allow_html=True)
    with practice:
        st.subheader("Try it")
        spec["lab"]()
    st.divider()
    st.subheader("Check yourself")
    with st.form(f"lesson_quiz_{lesson}"):
        picks = [st.radio(q, options, index=None, key=f"lq_{lesson}_{i}") for i, (q, options, _, _) in enumerate(spec["quiz"])]
        submitted = st.form_submit_button("Check answers", type="primary")
    if submitted:
        if any(p is None for p in picks):
            st.warning("Answer both questions first.")
        else:
            correct = [options.index(p) == ans for p, (_, options, ans, _) in zip(picks, spec["quiz"])]
            for ok, (q, options, ans, why) in zip(correct, spec["quiz"]):
                (st.success if ok else st.error)(("Correct. " if ok else "Not quite. ") + why)
            if all(correct) and lesson not in done:
                done.add(lesson)
                profile["xp"] += 30
                st.toast("Lesson complete: +30 XP", icon="🎓")
                st.balloons()
            elif not all(correct):
                st.info("Review the lesson and try again. You can resubmit as often as you like.")
