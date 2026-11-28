from __future__ import annotations

import os
from typing import Any

import pandas as pd
import requests

from analytics.schemas import DataResponse, Provenance


class ProviderError(RuntimeError):
    """A public provider failed or returned an unusable response."""


def _request_json(url: str, params: dict[str, Any] | None = None, headers: dict[str, str] | None = None, timeout: int = 20) -> Any:
    try:
        response = requests.get(url, params=params, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        raise ProviderError(str(exc)) from exc


class BLSAdapter:
    name = "BLS"
    url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

    def fetch(self, series_id: str, start_year: int, end_year: int) -> DataResponse:
        payload = _request_json(self.url, {"seriesid": [series_id], "startyear": start_year, "endyear": end_year})
        rows = []
        for series in payload.get("Results", {}).get("series", []):
            for item in series.get("data", []):
                if item.get("period", "").startswith("M"):
                    rows.append({"date": f"{item['year']}-{item['period'][1:]}-01", "value": float(item["value"]), "series": series_id, "period_name": item.get("periodName")})
        frame = pd.DataFrame(rows).sort_values("date") if rows else pd.DataFrame(columns=["date", "value", "series", "period_name"])
        return DataResponse(frame, Provenance(self.name, self.url, note="BLS monthly observations"))


class TreasuryAdapter:
    name = "U.S. Treasury"
    url = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv"

    def fetch_daily(self, start_date: str | None = None, end_date: str | None = None) -> DataResponse:
        params = {"field_tdr_date_value": pd.Timestamp.today().year, "type": "daily_treasury_yield_curve", "page": "0"}
        try:
            response = requests.get(self.url, params=params, timeout=20)
            response.raise_for_status()
            frame = pd.read_csv(pd.io.common.BytesIO(response.content))
        except (requests.RequestException, pd.errors.ParserError, ValueError) as exc:
            raise ProviderError(str(exc)) from exc
        date_column = next((c for c in frame.columns if "Date" in c), None)
        if date_column is None:
            raise ProviderError("Treasury response has no date column")
        frame = frame.rename(columns={date_column: "date"})
        frame["date"] = pd.to_datetime(frame["date"], utc=True, errors="coerce")
        if start_date:
            frame = frame[frame["date"] >= pd.Timestamp(start_date, tz="UTC")]
        if end_date:
            frame = frame[frame["date"] <= pd.Timestamp(end_date, tz="UTC")]
        return DataResponse(frame.reset_index(drop=True), Provenance(self.name, self.url, note="Treasury published daily curve"))


class CoinbaseAdapter:
    name = "Coinbase Exchange"
    base_url = "https://api.exchange.coinbase.com/products/{product_id}/candles"

    def fetch_candles(self, product_id: str = "BTC-USD", start: str | None = None, end: str | None = None, granularity: int = 86400) -> DataResponse:
        url = self.base_url.format(product_id=product_id)
        params = {k: v for k, v in {"start": start, "end": end, "granularity": granularity}.items() if v}
        payload = _request_json(url, params=params)
        frame = pd.DataFrame(payload, columns=["time", "low", "high", "open", "close", "volume"])
        if not frame.empty:
            frame["date"] = pd.to_datetime(frame.pop("time"), unit="s", utc=True)
            frame = frame.sort_values("date")
        return DataResponse(frame, Provenance(self.name, url, note="Public Coinbase candles"))


class WorldBankAdapter:
    name = "World Bank"
    base_url = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"

    def fetch(self, country: str, indicator: str, per_page: int = 100) -> DataResponse:
        url = self.base_url.format(country=country, indicator=indicator)
        payload = _request_json(url, {"format": "json", "per_page": per_page})
        rows = [{"date": f"{row['date']}-01-01", "value": row.get("value"), "country": country, "indicator": indicator} for row in (payload[1] if len(payload) > 1 else []) if row.get("value") is not None]
        return DataResponse(pd.DataFrame(rows), Provenance(self.name, url, observation_type="annual", note="Annual World Bank observation"))


class EIAAdapter:
    name = "EIA"
    url = "https://api.eia.gov/v2/petroleum/pri/spt/data/"

    def fetch_wti(self, start: str | None = None, end: str | None = None) -> DataResponse:
        api_key = os.getenv("EIA_API_KEY")
        params = {"api_key": api_key, "frequency": "daily", "data[0]": "value", "facets[seriesId][]": "RWTC", "sort[0][column]": "period", "sort[0][direction]": "desc", "offset": 0, "length": 5000}
        payload = _request_json(self.url, {k: v for k, v in params.items() if v})
        rows = payload.get("response", {}).get("data", [])
        frame = pd.DataFrame(rows).rename(columns={"period": "date", "value": "value"})
        if not frame.empty:
            frame["date"] = pd.to_datetime(frame["date"], utc=True)
            frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
        return DataResponse(frame, Provenance(self.name, self.url, note="WTI spot price"))


class SECAdapter:
    name = "SEC EDGAR"
    base_url = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

    def fetch_company_facts(self, cik: str) -> DataResponse:
        normalized = str(cik).zfill(10)
        url = self.base_url.format(cik=normalized)
        user_agent = os.getenv("SEC_USER_AGENT", "FinScope research contact@example.com")
        payload = _request_json(url, headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
        rows = []
        facts = payload.get("facts", {}).get("us-gaap", {})
        tags = {"Revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"], "NetIncome": ["NetIncomeLoss"], "Assets": ["Assets"], "Liabilities": ["Liabilities"]}
        for label, candidates in tags.items():
            for tag in candidates:
                units = facts.get(tag, {}).get("units", {})
                values = next(iter(units.values()), [])
                for item in values:
                    if item.get("form") in {"10-K", "10-Q"}:
                        rows.append({"metric": label, "tag": tag, "date": item.get("end"), "value": item.get("val"), "form": item.get("form"), "fy": item.get("fy")})
                if values:
                    break
        return DataResponse(pd.DataFrame(rows), Provenance(self.name, url, note="SEC XBRL company facts; tags may vary"))


class GDELTAdapter:
    name = "GDELT"
    url = "https://api.gdeltproject.org/api/v2/doc/doc"

    def search(self, query: str, start_datetime: str, end_datetime: str, maxrecords: int = 100) -> DataResponse:
        params = {"query": query, "mode": "artlist", "format": "json", "maxrecords": maxrecords, "startdatetime": start_datetime, "enddatetime": end_datetime}
        payload = _request_json(self.url, params)
        articles = payload.get("articles", [])
        rows = [{"event_date": item.get("seendate"), "title": item.get("title"), "url": item.get("url"), "domain": item.get("domain"), "language": item.get("language")} for item in articles]
        return DataResponse(pd.DataFrame(rows), Provenance(self.name, self.url, note="Metadata only; article bodies are not stored"))
