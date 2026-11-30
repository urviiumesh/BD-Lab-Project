#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
JAR="$FINSCOPE_RUNTIME/java-build/finscope-java-pipeline.jar"
PIG_RUN="$(hdfs dfs -ls /finscope/silver/night_market/pig 2>/dev/null | awk '$8 ~ /run=/ {print $8}' | sort | tail -n 1)"
if [[ -z "$PIG_RUN" ]]; then echo '[spark] no Pig output found' >&2; exit 1; fi
RUN_ID="$(date -u +%Y%m%d_%H%M%S)"
OUTPUT="hdfs:///finscope/gold/night_market/java_metrics/run=$RUN_ID"
LOCAL_OUTPUT="$FINSCOPE_ROOT/data/game/derived/spark_metrics.csv"
mkdir -p "$FINSCOPE_ROOT/data/game/derived"
hdfs dfs -rm -r -f "$OUTPUT" >/dev/null 2>&1 || true
spark-submit --master local[2] --conf spark.driver.memory=1g --class com.finscope.spark.JavaSparkGameMetrics "$JAR" "$PIG_RUN" "$OUTPUT" 2>&1 | tee "$FINSCOPE_LOGS/java_spark_$RUN_ID.log"
hdfs dfs -getmerge "$OUTPUT" "$LOCAL_OUTPUT"
printf '{"status":"success","engine":"Spark SQL Java 17","run_id":"%s","input":"%s","output":"%s","local_output":"%s"}\n' "$RUN_ID" "$PIG_RUN" "$OUTPUT" "$LOCAL_OUTPUT" | tee "$FINSCOPE_PROCESSED/java_spark_evidence.json"
