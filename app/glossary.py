"""A searchable plain-English glossary, grouped by theme."""

import streamlit as st

from app.briefings import CASES

GLOSSARY = {
    "The basics": {
        "Share (stock)": "A small ownership stake in a company. Shareholders participate in profits and losses.",
        "Index": "A basket of shares (or other assets) summarised as one number, such as the S&P 500, Nasdaq Composite or Nikkei 225.",
        "Close": "The last price of a trading session. Daily data in this game are closing prices.",
        "Return": "The change in value as a percentage of the starting value. A move from 100 to 105 is +5%.",
        "Drawdown": "The fall from a previous peak to a later low, as a percentage. A 50% drawdown needs a 100% gain to recover.",
        "Bull and bear market": "A bull market is a sustained rise. A bear market is conventionally a fall of 20% or more from a recent peak.",
        "Correction": "A fall of about 10% from a recent peak, smaller than a bear market.",
        "Dividend": "A cash payment from a company to its shareholders, usually from profits.",
        "Price-to-earnings (P/E) ratio": "Share price divided by earnings per share. A high P/E means investors pay a lot for each dollar of current profit, usually because they expect growth.",
        "Valuation": "An estimate of what an asset is worth given expected cash flows and risk.",
        "Present value / discounting": "Converting future money into today’s terms using a discount rate. Higher rates make future money worth less now.",
        "Compounding": "Earning returns on past returns, so growth accelerates over time. The rule of 72 estimates doubling time: 72 ÷ annual return.",
        "Priced in": "Already reflected in prices because investors expected it. Markets move on surprises relative to expectations.",
        "Sigma (σ) / standard deviation": "A statistical measure of typical variation. A daily return of 2σ is an unusually large day for that asset.",
    },
    "Interest rates and central banks": {
        "Central bank": "An institution that manages a country’s money supply and short-term interest rates, such as the Federal Reserve or the Bank of Japan.",
        "Federal funds rate": "The overnight rate banks charge each other in the US. The Fed targets it to steer the economy.",
        "Discount rate": "The rate a central bank charges commercial banks for short-term loans.",
        "Basis point": "One hundredth of a percentage point. 50 basis points = 0.5%.",
        "Inflation": "A sustained rise in the general price level, so each unit of money buys less.",
        "CPI and core CPI": "The Consumer Price Index tracks a basket of household purchases. Core CPI excludes food and energy to show the underlying trend.",
        "Quantitative easing (QE)": "A central bank creates reserves to buy bonds, lowering longer-term yields and supporting markets.",
        "Bond": "A loan to a government or company that pays interest (the coupon) and returns the face value at maturity.",
        "Yield": "The annual return from a bond at its current price. Yields rise when prices fall.",
        "Yield curve": "Yields plotted across maturities. An inverted curve (short yields above long yields) has often preceded recessions.",
        "Credit rating": "A grade from an agency such as S&P that estimates how likely a borrower is to repay. AAA is the highest.",
        "Tight labour market": "Employers struggle to fill jobs because workers are scarce, which tends to push wages up.",
        "Payrolls": "The net number of jobs added on employer payrolls in a month.",
    },
    "Risk and market plumbing": {
        "Volatility": "How widely prices swing. High volatility means wide ranges of outcomes in either direction.",
        "VIX": "The Cboe Volatility Index. It converts S&P 500 option prices into expected annualised volatility. Divide by about 16 for a typical daily move.",
        "Volatility clustering": "Large moves tend to follow large moves, and calm tends to follow calm.",
        "Fat tails": "Extreme events happen more often than a normal bell curve predicts.",
        "Liquidity": "How easily you can trade without moving the price. It can vanish in a panic.",
        "Leverage": "Borrowing to hold a bigger position. It magnifies gains and losses relative to your own money.",
        "Margin call": "A lender’s demand for more cash because losses have reduced the borrower’s equity.",
        "Short selling": "Selling a borrowed asset in the hope of buying it back cheaper. Losses are theoretically unlimited.",
        "Circuit breaker": "A rule that pauses trading after a very sharp fall to give people time to think.",
        "Gap risk": "The danger that a price jumps from one level to another without trading in between, so stop-loss orders cannot protect you.",
        "Counterparty risk": "The chance the other side of a financial deal cannot pay what it promised.",
        "Moral hazard": "Taking more risk because someone else will bear the loss, for example because of a rescue.",
        "Bank run": "Many depositors withdraw at once. Banks lend out deposits, so they cannot repay everyone simultaneously.",
        "Brier score": "A measure of forecast quality: the squared gap between the probability you gave and what happened. 0 is perfect, 0.25 is a coin-flip forecaster.",
        "Calibration": "Whether events you call 70% likely actually happen about 70% of the time.",
    },
    "Currencies and crises": {
        "Exchange rate": "The price of one currency in another. Always check how it is quoted: 'yen per dollar' falling means the yen is stronger.",
        "Peg": "A policy of fixing an exchange rate or keeping it inside a narrow band. It needs reserves and credibility.",
        "Devaluation": "A deliberate cut in the fixed value of a currency.",
        "Foreign exchange reserves": "A central bank’s holdings of foreign currencies and gold, used to defend its own currency.",
        "Currency mismatch": "Owing debts in one currency while earning in another.",
        "Carry trade": "Borrowing in a low-interest currency to invest in higher-yielding assets. It unwinds violently if the funding currency rises.",
        "Fiat money": "Money backed by government decree and public trust rather than by a physical commodity.",
        "Bretton Woods": "The post-war system that fixed currencies to the dollar and the dollar to gold, until 1971.",
        "Asset bubble": "Prices far above what earnings or rents can justify, sustained by the belief they will keep rising.",
        "Credit freeze": "Lenders sharply restrict lending, so even sound companies struggle to finance operations.",
        "Event risk": "The chance that an election, vote or announcement sharply changes prices.",
        "Safe haven": "An asset investors buy in a crisis, such as US Treasuries, the Swiss franc or gold.",
        "Short volatility": "A strategy that profits when markets are calm and loses heavily in turbulence, like selling insurance.",
        "Counterparty custody risk": "The danger that the firm holding your assets cannot return them, as at FTX.",
    },
}


def render_glossary() -> None:
    st.caption("Plain-English definitions")
    st.title("Glossary")
    case_terms = {}
    for case_id in st.session_state.get("seen_cases", set()):
        case = CASES[case_id]
        case_terms[case["term"][0]] = case["term"][1]
    query = st.text_input("Search terms", placeholder="Try ‘leverage’, ‘peg’ or ‘yield’").strip().lower()
    total = 0
    for group, entries in GLOSSARY.items():
        matches = {k: v for k, v in entries.items() if not query or query in k.lower() or query in v.lower()}
        if not matches:
            continue
        total += len(matches)
        st.subheader(group)
        for term, text in matches.items():
            st.markdown(f"**{term}** — {text}")
    extras = {k: v for k, v in case_terms.items() if k not in {t for g in GLOSSARY.values() for t in g} and (not query or query in k.lower() or query in v.lower())}
    if extras:
        st.subheader("Terms from cases you have played")
        for term, text in sorted(extras.items()):
            st.markdown(f"**{term}** — {text}")
        total += len(extras)
    if not total:
        st.info("No terms match your search.")
