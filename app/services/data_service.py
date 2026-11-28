from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from analytics.schemas import DataResponse
from ingestion.providers import BLSAdapter, CoinbaseAdapter, TreasuryAdapter


@dataclass
class DataService:
    """Small orchestration layer used by Streamlit; provider failures remain visible."""

    data_dir: Path = Path("data")

    def fetch_bls(self, series: str, start_year: int, end_year: int) -> DataResponse:
        try:
            return BLSAdapter().fetch(series, start_year, end_year)
        except Exception as exc:  # provider boundary: UI must render a truthful empty state
            from analytics.schemas import Provenance
            return DataResponse(pd.DataFrame(), Provenance("BLS", BLSAdapter.url), str(exc))

    def fetch_treasury(self) -> DataResponse:
        try:
            return TreasuryAdapter().fetch_daily()
        except Exception as exc:
            from analytics.schemas import Provenance
            return DataResponse(pd.DataFrame(), Provenance("U.S. Treasury", TreasuryAdapter.url), str(exc))

    def fetch_coinbase(self, product: str) -> DataResponse:
        try:
            return CoinbaseAdapter().fetch_candles(product)
        except Exception as exc:
            from analytics.schemas import Provenance
            url = CoinbaseAdapter.base_url.format(product_id=product)
            return DataResponse(pd.DataFrame(), Provenance("Coinbase Exchange", url), str(exc))

    def load_local(self, name: str) -> DataResponse:
        from analytics.schemas import Provenance
        path = self.data_dir / name
        if not path.exists():
            return DataResponse(pd.DataFrame(), Provenance("local", str(path), mode="offline"), f"File not found: {path}")
        frame = pd.read_csv(path)
        return DataResponse(frame, Provenance("local", str(path), mode="offline", observation_type="historical"))
