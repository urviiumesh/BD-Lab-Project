from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class Provenance:
    provider: str
    source_url: str
    mode: str = "live"
    retrieved_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    observation_type: str = "observed"
    note: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "source_url": self.source_url,
            "mode": self.mode,
            "retrieved_at": self.retrieved_at.isoformat(),
            "observation_type": self.observation_type,
            "note": self.note,
        }


@dataclass
class DataResponse:
    data: pd.DataFrame
    provenance: Provenance
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


def validate_observations(frame: pd.DataFrame, required: tuple[str, ...] = ("date",)) -> None:
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    if "date" in frame.columns:
        parsed = pd.to_datetime(frame["date"], errors="coerce", utc=True)
        if parsed.isna().any():
            raise ValueError("date contains invalid timestamps")
    if "value" in frame.columns and frame["value"].isna().all():
        raise ValueError("value contains no usable observations")
