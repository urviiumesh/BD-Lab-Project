#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
RUN_ID="$(date -u +%Y%m%d_%H%M%S)"
LOG="$FINSCOPE_LOGS/pig_${RUN_ID}.log"
mkdir -p "$FINSCOPE_PROCESSED"
echo "[pig] market cleaning"
hdfs dfs -rm -r -f "hdfs:///finscope/silver/market/run=$RUN_ID" >/dev/null 2>&1 || true
pig -x mapreduce -param "INPUT=hdfs:///finscope/bronze/market/source=coinbase/market_observations.csv" -param "OUTPUT=hdfs:///finscope/silver/market/run=$RUN_ID" -f "$FINSCOPE_ROOT/pipelines/pig/clean_market.pig" 2>&1 | tee "$LOG"
hdfs dfs -getmerge "hdfs:///finscope/silver/market/run=$RUN_ID/summary" "$FINSCOPE_PROCESSED/pig_market_${RUN_ID}.csv"
hdfs dfs -getmerge "hdfs:///finscope/silver/market/run=$RUN_ID/records" "$FINSCOPE_PROCESSED/pig_market_records_${RUN_ID}.csv"
echo "[pig] event cleaning"
hdfs dfs -rm -r -f "hdfs:///finscope/silver/events/run=$RUN_ID" >/dev/null 2>&1 || true
pig -x mapreduce -param "INPUT=hdfs:///finscope/bronze/events/source=fixture/events.csv" -param "OUTPUT=hdfs:///finscope/silver/events/run=$RUN_ID" -f "$FINSCOPE_ROOT/pipelines/pig/clean_events.pig" 2>&1 | tee -a "$LOG"
hdfs dfs -getmerge "hdfs:///finscope/silver/events/run=$RUN_ID" "$FINSCOPE_PROCESSED/pig_events_${RUN_ID}.csv"
echo "[pig] market-event join"
hdfs dfs -rm -r -f "hdfs:///finscope/silver/market_events/run=$RUN_ID" >/dev/null 2>&1 || true
pig -x mapreduce -param "MARKET_INPUT=hdfs:///finscope/bronze/market/source=coinbase/market_observations.csv" -param "EVENT_INPUT=hdfs:///finscope/bronze/events/source=fixture/events.csv" -param "OUTPUT=hdfs:///finscope/silver/market_events/run=$RUN_ID" -f "$FINSCOPE_ROOT/pipelines/pig/join_market_events.pig" 2>&1 | tee -a "$LOG"
hdfs dfs -getmerge "hdfs:///finscope/silver/market_events/run=$RUN_ID" "$FINSCOPE_PROCESSED/pig_market_events_${RUN_ID}.csv"
printf '{"status":"success","engine":"Pig MapReduce","run_id":"%s","log":"%s"}\n' "$RUN_ID" "$LOG" | tee "$FINSCOPE_PROCESSED/pig_evidence.json"
