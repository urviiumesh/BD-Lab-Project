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
hdfs dfs -mkdir -p /finscope/bronze/night_market
echo "[hadoop] HDFS, YARN, and JobHistoryServer started; namenode=http://localhost:9870 resourcemanager=http://localhost:8088 history=http://localhost:19888"
