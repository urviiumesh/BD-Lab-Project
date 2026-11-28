# FinScope implementation status

Updated: 2026-11-29 (Asia/Calcutta)

## Completed

- Rebuilt the project as a local-only Windows + WSL2 application. Docker is not required or used by the documented workflow.
- Added pinned local Hadoop 3.5.0, Pig 0.18.0, Spark 3.5.6 and Java 17 setup scripts.
- Added single-node HDFS, YARN and MapReduce JobHistory configuration and start/stop/health wrappers.
- Added public market and Treasury ingestion with provenance plus labelled sample data and provider adapters.
- Added Pig MapReduce cleaning and market-event join scripts with YARN execution.
- Added Spark SQL batch processing that consumes the latest Pig-cleaned market records.
- Added Spark Structured Streaming replay, watermark, deduplication, aggregation and HDFS checkpoint flow.
- Added the Streamlit UI with the four core research capabilities: Event Impact, Hypothesis Lab, Relationship Explorer and Portfolio Lab.
- Added provider-aware Overview, Markets, Economics, Company Fundamentals, Learn Finance, Historical Replay and Data & Pipeline pages.
- Added unit tests, application compile checks, evidence artifacts, architecture and method documentation.
- Verified local HDFS/YARN, Pig, Spark batch, Spark streaming and Streamlit behavior. The rebuild is committed as `489a611` and pushed to the configured `origin` (`main`).

## Verified evidence

- `data/processed/health_wsl.json`: HDFS and YARN success.
- `data/processed/pig_evidence.json`: Pig MapReduce success.
- `data/processed/spark_batch_evidence.json`: Spark SQL success, 350 rows, Pig records input.
- `data/processed/streaming_job_evidence.json`: Spark Structured Streaming success, HDFS checkpoint, 75 replay rows in state.
- `data/processed/replay_evidence.json`: three local replay files created.
- `data/processed/setup_manifest.json`: runtime and data-source provenance.

## Known limitations

- The current local event input is an explicitly labelled demo fixture because GDELT is not guaranteed to be reachable during setup. The GDELT adapter is present for a real event ingest.
- World Bank, EIA and SEC adapters are implemented, but the main dashboard does not yet combine all of their observations into a single cross-source research table.
- The single-node runtime is for coursework, learning and reproducibility, not production scale or high availability.
- Pig's current demo join can legitimately produce zero matched rows when event dates do not overlap the market observation window; the successful job status is retained and the source rows remain inspectable.

## Optional next steps

1. Replace the event fixture with a real, legally obtained event export and rerun Pig.
2. Add richer cross-source materialization for BLS, Treasury, World Bank, EIA and SEC into HDFS bronze/silver zones.
3. Add regression tests for each provider's schema and for non-empty/empty event-window semantics.
4. Keep the local evidence artifacts current after each pipeline change; do not commit raw downloads or runtime logs.

