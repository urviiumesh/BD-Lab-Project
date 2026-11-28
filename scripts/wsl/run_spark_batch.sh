#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
RUN_ID="$(date -u +%Y%m%d_%H%M%S)"
LOG="$FINSCOPE_LOGS/spark_batch_${RUN_ID}.log"
LATEST_MARKET="$(hdfs dfs -ls /finscope/silver/market 2>/dev/null | awk '$8 ~ /run=/ {print $8}' | sort | tail -n 1)"
if [[ -n "$LATEST_MARKET" ]] && hdfs dfs -test -e "$LATEST_MARKET/records"; then
  INPUT="$LATEST_MARKET/records"
  HAS_HEADER="false"
else
  INPUT="hdfs:///finscope/bronze/market/source=coinbase/market_observations.csv"
  HAS_HEADER="true"
fi
spark-submit --master local[2] --conf spark.driver.memory=1g --conf spark.sql.shuffle.partitions=2 "$FINSCOPE_ROOT/pipelines/spark/financial_batch.py" \
  --input "$INPUT" \
  --has-header "$HAS_HEADER" \
  --returns-output "hdfs:///finscope/gold/returns/run=$RUN_ID" \
  --correlations-output "hdfs:///finscope/gold/correlations/run=$RUN_ID" \
  --summary-output "hdfs:///finscope/gold/portfolio/run=$RUN_ID" \
  --evidence-output "$FINSCOPE_PROCESSED/spark_batch_evidence.json" 2>&1 | tee "$LOG"
