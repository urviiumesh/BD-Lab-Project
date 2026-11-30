import streamlit as st


LESSONS = {
    "1. Markets and returns": (
        "A share is a small ownership stake in a company. An index summarizes a basket of shares using a weighting rule. In many indexes, larger companies have more influence. The close is the index’s final level for a session. A change in points measures distance, while a return measures that distance relative to where you started.",
        "A close that rises from 100 to 110 gains 10%. If it then falls back to 100, it loses about 9.1%. Percent changes use different starting values. A price index usually excludes dividends, which matter for an investor’s total return.",
        "A case closes at 4,000. Translate your percentage forecast into points before entering it."
    ),
    "2. Inflation, jobs and the central bank": (
        "Inflation measures how quickly the general price level changes. CPI tracks a basket of household purchases. Monthly and annual readings answer different questions. Slower inflation usually means prices are rising more slowly. Job gains measure jobs added, while the unemployment rate measures people in the labor force who are out of work and looking.",
        "Central banks shift short-term rates to influence borrowing and spending. Strong hiring can support company sales and also increase expectations of tighter policy. The market reacts to how the report compares with what investors expected.",
        "When a jobs report surprises, follow two channels separately. What could happen to company sales? What could happen to the cost of borrowing?"
    ),
    "3. Bonds, interest rates and valuation": (
        "A bond promises payments over time. Its price and yield generally move in opposite directions. A ten-year Treasury yield reflects longer-term borrowing conditions and can move differently from an overnight policy rate.",
        "An investor usually values a dollar today more than a dollar years from now. Discounting converts future money into its present value. A higher discount rate lowers that value, especially when the expected profits are far in the future.",
        "Stocks can fall while Treasury prices rise if investors seek safety. A falling Treasury yield is consistent with that story, though it can also reflect expectations of weaker growth."
    ),
    "4. Volatility, leverage and liquidity": (
        "Volatility measures the size of swings. VIX reflects expected volatility from S&P 500 options over roughly 30 days. A rise suggests wider possible moves in both directions. Liquidity describes how easily you can trade without shifting the price.",
        "Leverage uses borrowed money to enlarge a position. Losses can force a borrower to raise cash or sell. If many firms hold similar positions, those sales can pressure prices and spread losses.",
        "Compare the latest daily return with the preceding month’s typical move. Ask whether your forecast matches the scale of recent moves or assumes an exceptional session."
    ),
    "5. Evidence and forecasting": (
        "Momentum is the idea that moves sometimes continue. Mean reversion describes moves back toward a recent level. Either interpretation can fit the same chart. Write down what would make you change your mind before looking at the answer.",
        "Start with a flat forecast as a baseline. Then choose a direction and size separately. A correct direction can still give a larger error than the baseline if the forecast overshoots. Cases selected for teaching cannot establish a repeatable edge.",
        "Choose one market clue and one news clue, then explain where they agree or conflict. Compare the revealed result with the baseline and with your initial reasoning."
    ),
}


def render_academy():
    st.title("Finance Academy")
    st.write("Work through five lessons, then apply them to a case. Switch lessons without losing your forecast progress.")
    reading, practice = st.columns([2.15, 1], gap="large")
    lesson = reading.selectbox("Choose a lesson", list(LESSONS))
    foundation, intermediate, exercise = LESSONS[lesson]
    reading.subheader("Start here")
    reading.write(foundation)
    reading.subheader("Build on it")
    reading.write(intermediate)
    practice.subheader("Try it")
    practice.write(exercise)
    if lesson.startswith("1"):
        move = practice.slider("Test a market move (%)", -20, 20, 5)
        practice.metric("Next close from 4,000", f"{4000 * (1 + move / 100):,.0f}", f"{move:+d}%")
    if lesson.startswith("3"):
        rate = practice.slider("Annual discount rate (%)", 1, 15, 5)
        practice.metric("What $100 in 10 years is worth today", f"${100 / (1 + rate / 100)**10:.2f}")
