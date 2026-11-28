#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p "$FINSCOPE_RUNTIME/hdfs/name" "$FINSCOPE_RUNTIME/hdfs/data"
export HADOOP_LOG_DIR="$FINSCOPE_LOGS/hadoop"
mkdir -p "$HADOOP_LOG_DIR"
if [[ ! -f "$FINSCOPE_RUNTIME/hdfs/name/current/VERSION" ]]; then
  echo "[hadoop] formatting namenode"
  hdfs namenode -format -force -nonInteractive | tee "$FINSCOPE_LOGS/namenode-format.log"
fi
if ! ss -ltn 2>/dev/null | grep -q ':9000 '; then
  nohup hdfs namenode > "$HADOOP_LOG_DIR/namenode.out" 2>&1 < /dev/null &
  nohup hdfs datanode > "$HADOOP_LOG_DIR/datanode.out" 2>&1 < /dev/null &
  sleep 3
fi
if ! ss -ltn 2>/dev/null | grep -q ':8032 '; then
  nohup yarn resourcemanager > "$HADOOP_LOG_DIR/resourcemanager.out" 2>&1 < /dev/null &
fi
if ! ss -ltn 2>/dev/null | grep -q ':8042 '; then
  nohup yarn nodemanager > "$HADOOP_LOG_DIR/nodemanager.out" 2>&1 < /dev/null &
fi
sleep 5
if ! ss -ltn 2>/dev/null | grep -q ':10020 '; then
  nohup mapred historyserver > "$HADOOP_LOG_DIR/historyserver.out" 2>&1 < /dev/null &
  sleep 3
fi
hdfs dfs -mkdir -p /finscope/bronze/market/source=coinbase /finscope/bronze/macro/source=treasury /finscope/bronze/events/source=fixture /finscope/silver/market /finscope/silver/events /finscope/silver/market_events /finscope/gold/returns /finscope/gold/correlations /finscope/gold/portfolio /finscope/gold/stream_metrics /finscope/stream/inbox /finscope/checkpoints
if [[ -f "$FINSCOPE_RAW/market_observations.csv" ]]; then hdfs dfs -put -f "$FINSCOPE_RAW/market_observations.csv" /finscope/bronze/market/source=coinbase/; fi
if [[ -f "$FINSCOPE_RAW/events.csv" ]]; then hdfs dfs -put -f "$FINSCOPE_RAW/events.csv" /finscope/bronze/events/source=fixture/; fi
treasury=$(find "$FINSCOPE_RAW" -name 'treasury_yield_curve_*.csv' -type f | head -n 1 || true)
if [[ -n "$treasury" ]]; then hdfs dfs -put -f "$treasury" /finscope/bronze/macro/source=treasury/; fi
echo "[hadoop] HDFS, YARN, and JobHistoryServer started; namenode=http://localhost:9870 resourcemanager=http://localhost:8088 history=http://localhost:19888"
