# Working notes for Codex sessions

Run from `D:\FinTech`.

- Launch: `python -m streamlit run app/Home.py`
- Test: `python -m pytest -q`
- Big-data capability check: `powershell -ExecutionPolicy Bypass -File scripts/verify_bigdata.ps1`
- Default mode is deterministic `demo`; live providers must stay explicitly labelled.
- Keep analytics in `analytics/`, adapters in `ingestion/providers/`, and UI code in `app/`.
- Do not claim Hadoop, Pig or Spark execution without terminal evidence from the actual runtime.
