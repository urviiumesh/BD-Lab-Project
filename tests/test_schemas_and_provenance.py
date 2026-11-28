import pandas as pd
import pytest

from analytics.schemas import DataResponse, Provenance, validate_observations


def test_schema_validation_and_provenance():
    validate_observations(pd.DataFrame({"date": ["2024-01-01"], "value": [1.0]}))
    response = DataResponse(pd.DataFrame(), Provenance("test", "https://example.test", mode="offline"))
    assert response.ok
    assert response.provenance.as_dict()["mode"] == "offline"


def test_schema_rejects_invalid_date():
    with pytest.raises(ValueError, match="invalid timestamps"):
        validate_observations(pd.DataFrame({"date": ["not-a-date"], "value": [1.0]}))
