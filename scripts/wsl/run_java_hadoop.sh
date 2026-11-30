#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
JAR="$FINSCOPE_RUNTIME/java-build/finscope-java-pipeline.jar"
INPUT="hdfs:///finscope/bronze/night_market/case_file.csv"
RUN_ID="$(date -u +%Y%m%d_%H%M%S)"
OUTPUT="hdfs:///finscope/silver/night_market/hadoop/run=$RUN_ID"
LOCAL_OUTPUT="$FINSCOPE_ROOT/data/game/derived/hadoop_cases.csv"
mkdir -p "$FINSCOPE_ROOT/data/game/derived"
hdfs dfs -rm -r -f "$OUTPUT" >/dev/null 2>&1 || true
hadoop jar "$JAR" com.finscope.hadoop.CaseMapReduce "$INPUT" "$OUTPUT" | tee "$FINSCOPE_LOGS/java_hadoop_$RUN_ID.log"
hdfs dfs -getmerge "$OUTPUT" "$LOCAL_OUTPUT.tmp"
{ head -n 1 "$FINSCOPE_ROOT/data/game/case_file.csv"; cat "$LOCAL_OUTPUT.tmp"; } > "$LOCAL_OUTPUT"
rm -f "$LOCAL_OUTPUT.tmp"
printf '{"status":"success","engine":"Hadoop Java MapReduce","run_id":"%s","input":"%s","output":"%s","local_output":"%s"}\n' "$RUN_ID" "$INPUT" "$OUTPUT" "$LOCAL_OUTPUT" | tee "$FINSCOPE_PROCESSED/java_hadoop_evidence.json"
printf '%s\n' "$OUTPUT"
