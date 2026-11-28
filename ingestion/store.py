from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def evidence_snapshot(root: str | Path = "data/evidence") -> pd.DataFrame:
    path = Path(root)
    search_roots = [path]
    # Runtime wrappers write compact, machine-readable evidence next to the
    # processed outputs. Include it in the monitor without requiring users to
    # copy files by hand into a second directory.
    processed = path.parent / "processed" if path.name == "evidence" else None
    if processed and processed.exists():
        search_roots.append(processed)
    rows: list[dict[str, Any]] = []
    if not any(candidate.exists() for candidate in search_roots):
        return pd.DataFrame(columns=["component", "status", "records", "path", "updated_at", "message"])
    seen: set[Path] = set()
    for base in search_roots:
        for file in base.rglob("*"):
            if not file.is_file() or file in seen:
                continue
            seen.add(file)
            row = {"component": file.stem, "status": "present", "records": None, "path": str(file), "updated_at": pd.Timestamp(file.stat().st_mtime, unit="s", tz="UTC"), "message": "evidence file present"}
            if file.suffix == ".json":
                try:
                    payload = json.loads(file.read_text(encoding="utf-8"))
                    row.update({k: payload[k] for k in ["component", "status", "records", "message"] if k in payload})
                except (OSError, json.JSONDecodeError, UnicodeDecodeError):
                    row.update(status="error", message="invalid evidence JSON")
            rows.append(row)
    return pd.DataFrame(rows)
