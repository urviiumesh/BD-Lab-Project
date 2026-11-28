import json

from ingestion.store import evidence_snapshot


def test_pipeline_monitor_reads_actual_evidence(tmp_path):
    evidence = tmp_path / "spark"
    evidence.mkdir()
    (evidence / "run.json").write_text(json.dumps({"component": "spark", "status": "success", "records": 12, "message": "completed"}), encoding="utf-8")
    snapshot = evidence_snapshot(tmp_path)
    assert len(snapshot) == 1
    assert snapshot.iloc[0]["status"] == "success"
    assert snapshot.iloc[0]["records"] == 12


def test_pipeline_monitor_empty_state(tmp_path):
    assert evidence_snapshot(tmp_path).empty
