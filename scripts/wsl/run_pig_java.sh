#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
JAR="$FINSCOPE_RUNTIME/java-build/finscope-java-pipeline.jar"
HADOOP_RUN="$(hdfs dfs -ls /finscope/silver/night_market/hadoop 2>/dev/null | awk '$8 ~ /run=/ {print $8}' | sort | tail -n 1)"
if [[ -z "$HADOOP_RUN" ]]; then echo '[pig] no Hadoop Java output found' >&2; exit 1; fi
RUN_ID="$(date -u +%Y%m%d_%H%M%S)"
INPUT="$HADOOP_RUN"
OUTPUT="hdfs:///finscope/silver/night_market/pig/run=$RUN_ID"
LOCAL_OUTPUT="$FINSCOPE_ROOT/data/game/derived/pig_features.csv"
mkdir -p "$FINSCOPE_ROOT/data/game/derived"
hdfs dfs -rm -r -f "$OUTPUT" >/dev/null 2>&1 || true
java -cp "$FINSCOPE_HADOOP_CONF:$JAR:$PIG_HOME/pig-0.18.0-core-h3.jar:$PIG_HOME/lib/*:$HADOOP_HOME/share/hadoop/common/*:$HADOOP_HOME/share/hadoop/common/lib/*:$HADOOP_HOME/share/hadoop/hdfs/*:$HADOOP_HOME/share/hadoop/hdfs/lib/*:$HADOOP_HOME/share/hadoop/mapreduce/*:$HADOOP_HOME/share/hadoop/mapreduce/lib/*:$HADOOP_HOME/share/hadoop/yarn/*:$HADOOP_HOME/share/hadoop/yarn/lib/*" com.finscope.pig.PigCaseRunner "$INPUT" "$OUTPUT" "$FINSCOPE_ROOT/pipelines/pig/game_features.pig" 2>&1 | tee "$FINSCOPE_LOGS/java_pig_$RUN_ID.log"
hdfs dfs -getmerge "$OUTPUT" "$LOCAL_OUTPUT"
printf '{"status":"success","engine":"Pig Latin via Java 17 runner","run_id":"%s","input":"%s","output":"%s","local_output":"%s"}\n' "$RUN_ID" "$INPUT" "$OUTPUT" "$LOCAL_OUTPUT" | tee "$FINSCOPE_PROCESSED/java_pig_evidence.json"
printf '%s\n' "$OUTPUT"
