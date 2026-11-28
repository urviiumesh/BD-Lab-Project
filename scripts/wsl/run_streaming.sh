#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
if [[ $# -eq 0 ]]; then
  STREAM_ARGS=(--once)
else
  STREAM_ARGS=("$@")
fi
spark-submit --master local[2] --conf spark.driver.memory=1g "$FINSCOPE_ROOT/pipelines/streaming/streaming_job.py" \
  --input hdfs://localhost:9000/finscope/stream/inbox \
  --output hdfs://localhost:9000/finscope/gold/stream_metrics \
  --checkpoint hdfs://localhost:9000/finscope/checkpoints/stream_metrics \
  --evidence-output "$FINSCOPE_PROCESSED/streaming_job_evidence.json" \
  "${STREAM_ARGS[@]}"
