"""Case narratives and asset metadata for Night Market.

The numerical pipeline (Hadoop -> Pig -> Spark) produces the data. This module
holds the human context: what was known, why it mattered and what to learn.
"""

from app.briefings_a import CASES_A
from app.briefings_b import CASES_B

CASES = {**CASES_A, **CASES_B}

# code -> label, unit used when quoting the forecast, decimals to display
ASSETS = {
    "SP500": dict(label="S&P 500", unit="index points", decimals=2, kind="equity index"),
    "NASDAQCOM": dict(label="Nasdaq Composite", unit="index points", decimals=2, kind="equity index"),
    "NIKKEI225": dict(label="Nikkei 225", unit="index points", decimals=2, kind="equity index"),
    "DEXJPUS": dict(label="Japanese yen per US dollar", unit="yen per dollar", decimals=2, kind="currency"),
    "DEXUSUK": dict(label="US dollars per British pound", unit="dollars per pound", decimals=4, kind="currency"),
    "DEXSZUS": dict(label="Swiss francs per US dollar", unit="francs per dollar", decimals=4, kind="currency"),
    "DEXTHUS": dict(label="Thai baht per US dollar", unit="baht per dollar", decimals=2, kind="currency"),
    "CBBTCUSD": dict(label="Bitcoin in US dollars", unit="US dollars", decimals=2, kind="crypto"),
}

TERMS = {
    "Close": "The final price of a trading session. This game asks you to forecast the next close.",
    "Five-session return": "The percentage change from five trading sessions earlier. A move from 100 to 105 is a 5% return.",
    "VIX and volatility": "Volatility describes how widely prices swing. The VIX reflects expected swings in the S&P 500 inferred from options prices over roughly the next month. A higher VIX tells you about size, while direction remains uncertain.",
    "Federal funds rate": "The rate banks charge each other for overnight loans. The central bank sets a target range. Changes ripple into mortgages, business loans and company valuations.",
    "Priced in": "Investors can trade on expectations before the news arrives. A market reaction often depends on what surprised them.",
    "Sigma (typical daily move)": "The usual size of a daily move, measured by the standard deviation of recent returns. A move of 2 sigma or more is unusual. Night Market uses it as a yardstick for scoring.",
}

QUESTIONS = {key: value["question"] for key, value in CASES.items()}
