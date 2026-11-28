"""Credential-free public data adapters with explicit demo fallback labels."""
from __future__ import annotations
import io
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import requests

ASSETS = {"SPY": "spy.us", "QQQ": "qqq.us", "GLD": "gld.us", "TLT": "tlt.us", "USO": "uso.us"}


def _demo_prices(symbol: str, days: int = 900) -> pd.DataFrame:
    """Deterministic fixture for offline mode; never presented as live evidence."""
    seed = sum(ord(c) for c in symbol)
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=days)
    drift = {"SPY": .00032, "QQQ": .00042, "GLD": .00018, "TLT": .00004, "USO": .00012, "BTC-USD": .00065}.get(symbol, .0002)
    shock = rng.normal(drift, {"SPY": .009, "QQQ": .012, "GLD": .008, "TLT": .007, "USO": .018, "BTC-USD": .035}.get(symbol, .01), len(dates))
    close = 100 * np.exp(np.cumsum(shock))
    return pd.DataFrame({"date": dates, "symbol": symbol, "close": close, "volume": rng.integers(100_000, 9_000_000, len(dates))})


def fetch_prices(symbol: str, mode: str = "live", days: int = 900) -> tuple[pd.DataFrame, dict]:
    if mode == "demo":
        return _demo_prices(symbol, days), {"mode": "offline demo (intentionally selected)", "source": "deterministic formula fixture", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": True, "is_fallback": False, "origin": "intentional_demo", "reason": "user selected demo mode"}
    if symbol == "BTC-USD":
        url = "https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400"
        try:
            r = requests.get(url, timeout=12, headers={"User-Agent": "FinScope/1.0"})
            r.raise_for_status()
            rows = r.json()
            frame = pd.DataFrame(rows, columns=["epoch", "low", "high", "open", "close", "volume"])
            frame["date"] = pd.to_datetime(frame.epoch, unit="s", utc=True).dt.tz_convert(None)
            frame = frame.sort_values("date").tail(days)
            return frame[["date", "close", "volume"]].assign(symbol=symbol), {"mode": "live", "source": "Coinbase Exchange candles", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "live_provider"}
        except Exception as exc:
            return _demo_prices(symbol, days), {"mode": "offline fallback (provider failure)", "source": f"Coinbase unavailable ({type(exc).__name__})", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": True, "is_fallback": True, "origin": "provider_failure_fallback", "reason": "live provider request failed", "error": str(exc)}
    url = f"https://stooq.com/q/d/l/?s={ASSETS.get(symbol, symbol.lower()+'.us')}&i=d"
    try:
        r = requests.get(url, timeout=12, headers={"User-Agent": "FinScope/1.0"})
        r.raise_for_status()
        frame = pd.read_csv(io.StringIO(r.text))
        if frame.empty or "Close" not in frame:
            raise ValueError("provider returned no close column")
        frame = frame.rename(columns={"Date": "date", "Close": "close", "Volume": "volume"})
        frame["date"] = pd.to_datetime(frame["date"])
        frame["symbol"] = symbol
        return frame.sort_values("date").tail(days)[["date", "symbol", "close", "volume"]], {"mode": "delayed historical", "source": "Stooq daily CSV", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "live_provider"}
    except Exception as exc:
        return _demo_prices(symbol, days), {"mode": "offline fallback (provider failure)", "source": f"Stooq unavailable ({type(exc).__name__})", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": True, "is_fallback": True, "origin": "provider_failure_fallback", "reason": "live provider request failed", "error": str(exc)}


def fetch_bls_series(series_ids: list[str]) -> tuple[pd.DataFrame, dict]:
    payload = {"seriesid": series_ids, "startyear": str(pd.Timestamp.today().year - 5), "endyear": str(pd.Timestamp.today().year)}
    try:
        r = requests.post("https://api.bls.gov/publicAPI/v2/timeseries/data/", json=payload, timeout=15)
        r.raise_for_status()
        rows = []
        for series in r.json().get("Results", {}).get("series", []):
            for obs in series.get("data", []):
                if obs.get("period", "").startswith("M"):
                    rows.append({"series_id": series["seriesID"], "date": pd.to_datetime(f"{obs['year']}-{obs['period'][1:]}-01"), "value": float(obs["value"]), "period": obs["periodName"]})
        frame = pd.DataFrame(rows).sort_values("date")
        return frame, {"source": "U.S. Bureau of Labor Statistics Public API", "mode": "live", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "live_provider"}
    except Exception as exc:
        return pd.DataFrame(), {"source": "BLS Public API", "mode": "unavailable", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "provider_failure_no_fallback", "error": str(exc)}


def fetch_treasury_history(year: int = 2024) -> tuple[pd.DataFrame, dict]:
    """Fetch a dated Treasury history for rate hypotheses; no synthetic substitute."""
    url = f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve&field_tdr_date_value={year}&page&_format=csv"
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "FinScope/1.0"})
        r.raise_for_status()
        raw = pd.read_csv(io.StringIO(r.text))
        date_col = next(c for c in raw.columns if "Date" in c)
        available = [c for c in ["2 Yr", "10 Yr"] if c in raw.columns]
        if not available:
            raise ValueError("Treasury response has no 2 Yr or 10 Yr columns")
        frame = raw.rename(columns={date_col: "date"})[["date"] + available].copy()
        frame["date"] = pd.to_datetime(frame["date"])
        for col in available:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
        frame = frame.dropna(subset=available).sort_values("date")
        frame = frame.rename(columns={"2 Yr": "yield_2y", "10 Yr": "yield_10y"})
        return frame, {"source": "U.S. Treasury daily yield curve history", "mode": "historical", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "live_provider", "year": year}
    except Exception as exc:
        return pd.DataFrame(), {"source": "U.S. Treasury daily yield curve history", "mode": "unavailable", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "provider_failure_no_fallback", "error": str(exc), "year": year}


def fetch_treasury_curve() -> tuple[pd.DataFrame, dict]:
    url = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2024/all?type=daily_treasury_yield_curve&field_tdr_date_value=2024&page&_format=csv"
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "FinScope/1.0"})
        r.raise_for_status()
        frame = pd.read_csv(io.StringIO(r.text))
        date_col = next(c for c in frame.columns if "Date" in c)
        cols = [c for c in ["1 Mo", "3 Mo", "6 Mo", "1 Yr", "2 Yr", "5 Yr", "10 Yr", "30 Yr"] if c in frame.columns]
        latest = frame.iloc[-1]
        out = pd.DataFrame({"maturity": cols, "yield": [pd.to_numeric(latest[c], errors="coerce") for c in cols]})
        return out.dropna(), {"source": "U.S. Treasury daily yield curve", "mode": "historical latest available", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "live_provider", "as_of": str(latest[date_col])}
    except Exception as exc:
        return pd.DataFrame(), {"source": "U.S. Treasury", "mode": "unavailable", "retrieved": datetime.now(timezone.utc).isoformat(), "is_demo": False, "is_fallback": False, "origin": "provider_failure_no_fallback", "error": str(exc)}
