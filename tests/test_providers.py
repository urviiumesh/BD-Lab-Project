import pandas as pd
import pytest

from ingestion.providers.public_data import BLSAdapter, ProviderError, WorldBankAdapter, _request_json


def test_provider_errors_are_explicit(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr("ingestion.providers.public_data.requests.get", fail)
    with pytest.raises(ProviderError):
        _request_json("https://example.test")


def test_bls_adapter_parses_monthly_records(monkeypatch):
    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"Results": {"series": [{"seriesID": "LNS14000000", "data": [{"year": "2024", "period": "M01", "periodName": "January", "value": "3.7"}]}]}}

    monkeypatch.setattr("ingestion.providers.public_data.requests.get", lambda *a, **k: Response())
    result = BLSAdapter().fetch("LNS14000000", 2024, 2024)
    assert result.ok
    assert len(result.data) == 1
    assert result.provenance.provider == "BLS"


def test_world_bank_provenance_is_annual(monkeypatch):
    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return [{"page": 1}, [{"date": "2023", "value": 4.2}]]

    monkeypatch.setattr("ingestion.providers.public_data.requests.get", lambda *a, **k: Response())
    result = WorldBankAdapter().fetch("IND", "NY.GDP.MKTP.KD.ZG")
    assert result.provenance.observation_type == "annual"
    assert result.data.iloc[0]["value"] == 4.2
