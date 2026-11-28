#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"

HADOOP_VERSION="3.5.0"
PIG_VERSION="0.18.0"
SPARK_VERSION="3.5.6"
DOWNLOADS="$FINSCOPE_RUNTIME/downloads"
mkdir -p "$DOWNLOADS" "$FINSCOPE_TOOLS" "$FINSCOPE_HADOOP_CONF" "$FINSCOPE_RAW" "$FINSCOPE_PROCESSED"

echo "[setup] Installing local prerequisites (Java 17, curl, Python)"
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y openjdk-17-jdk curl wget python3 python3-venv

download() {
  local url="$1" target="$2"
  if [[ ! -s "$target" ]]; then
    echo "[setup] downloading $(basename "$target")"
    curl -fL --retry 5 --retry-all-errors --connect-timeout 30 --max-time 3600 "$url" -o "$target"
  fi
}

extract_once() {
  local archive="$1" dest="$2" top="$3"
  if [[ ! -f "$dest/.installed" ]]; then
    rm -rf "$dest" "$dest.tmp"
    mkdir -p "$dest.tmp"
    tar -xzf "$archive" -C "$dest.tmp"
    mv "$dest.tmp/$top" "$dest"
    rm -rf "$dest.tmp"
    touch "$dest/.installed"
  fi
}

download "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" "$DOWNLOADS/hadoop-${HADOOP_VERSION}.tar.gz"
download "https://archive.apache.org/dist/pig/pig-${PIG_VERSION}/pig-${PIG_VERSION}.tar.gz" "$DOWNLOADS/pig-${PIG_VERSION}.tar.gz"
download "https://archive.apache.org/dist/spark/spark-${SPARK_VERSION}/spark-${SPARK_VERSION}-bin-hadoop3.tgz" "$DOWNLOADS/spark-${SPARK_VERSION}-bin-hadoop3.tgz"
extract_once "$DOWNLOADS/hadoop-${HADOOP_VERSION}.tar.gz" "$FINSCOPE_TOOLS/hadoop" "hadoop-${HADOOP_VERSION}"
extract_once "$DOWNLOADS/pig-${PIG_VERSION}.tar.gz" "$FINSCOPE_TOOLS/pig" "pig-${PIG_VERSION}"
extract_once "$DOWNLOADS/spark-${SPARK_VERSION}-bin-hadoop3.tgz" "$FINSCOPE_TOOLS/spark" "spark-${SPARK_VERSION}-bin-hadoop3"

# Pig 0.18.0's Hadoop 3 build uses the legacy commons-collections 3.x
# CircularFifoBuffer class for reducer statistics. Keep this small runtime
# dependency local to the Pig installation so MapReduce jobs run offline.
download "https://repo1.maven.org/maven2/commons-collections/commons-collections/3.2.2/commons-collections-3.2.2.jar" "$FINSCOPE_TOOLS/pig/lib/commons-collections-3.2.2.jar"

export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export HADOOP_HOME="$FINSCOPE_TOOLS/hadoop"
export HADOOP_CONF_DIR="$FINSCOPE_HADOOP_CONF"
export HADOOP_COMMON_HOME="$HADOOP_HOME"
export HADOOP_HDFS_HOME="$HADOOP_HOME"
export HADOOP_MAPRED_HOME="$HADOOP_HOME"
export HADOOP_YARN_HOME="$HADOOP_HOME"
cp -f "$FINSCOPE_TOOLS/pig/lib/commons-collections-3.2.2.jar" "$HADOOP_HOME/share/hadoop/common/lib/commons-collections-3.2.2.jar"

for name in core-site.xml hdfs-site.xml mapred-site.xml yarn-site.xml; do
  sed "s|\${FINSCOPE_RUNTIME}|$FINSCOPE_RUNTIME|g" "$FINSCOPE_ROOT/infrastructure/wsl/$name" > "$FINSCOPE_HADOOP_CONF/$name"
done
cp "$FINSCOPE_ROOT/infrastructure/wsl/spark-defaults.conf" "$FINSCOPE_TOOLS/spark/conf/spark-defaults.conf"
cat > "$FINSCOPE_HADOOP_CONF/hadoop-env.sh" <<EOF
export JAVA_HOME=$JAVA_HOME
export HADOOP_HEAPSIZE_MAX=1024
EOF

mkdir -p "$FINSCOPE_RAW" "$FINSCOPE_PROCESSED" "$FINSCOPE_LOGS"

echo "[setup] Attempting credential-free Coinbase public candles"
market_tmp="$FINSCOPE_RAW/market_observations.csv.partial"
if curl -fL --retry 3 --connect-timeout 20 --max-time 120 "https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400" -o "$FINSCOPE_RUNTIME/btc-candles.json"; then
  python3 - "$FINSCOPE_RUNTIME/btc-candles.json" "$market_tmp" <<'PY'
import csv, json, sys
from datetime import datetime, timezone
src, out = sys.argv[1:]
rows = json.load(open(src, encoding="utf-8"))
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["event_id","symbol","event_time","open","high","low","close","volume","source","data_label"])
    for row in sorted(rows, key=lambda x: x[0]):
        if len(row) != 6: continue
        epoch, low, high, opening, close, volume = row
        w.writerow([f"BTC-USD-{epoch}","BTC-USD",datetime.fromtimestamp(epoch, timezone.utc).isoformat(),opening,high,low,close,volume,"Coinbase Exchange public candles","HISTORICAL_PUBLIC_API"])
PY
  mv "$market_tmp" "$FINSCOPE_RAW/market_observations.csv"
  MARKET_STATUS="downloaded_public_api"
else
  cp "$FINSCOPE_ROOT/data/sample/market_observations.csv" "$FINSCOPE_RAW/market_observations.csv"
  MARKET_STATUS="TEST_DEMO_FIXTURE_FALLBACK"
fi

year=$(date -u +%Y)
treasury="$FINSCOPE_RAW/treasury_yield_curve_${year}.csv"
if curl -fL --retry 3 --connect-timeout 20 --max-time 120 "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/${year}/all?type=daily_treasury_yield_curve&field_tdr_date_value=${year}&page&_format=csv" -o "$treasury"; then
  TREASURY_STATUS="downloaded_public_api"
else
  rm -f "$treasury"
  TREASURY_STATUS="unavailable"
fi
cp "$FINSCOPE_ROOT/data/sample/events.csv" "$FINSCOPE_RAW/events.csv"

python3 - "$FINSCOPE_PROCESSED/setup_manifest.json" "$MARKET_STATUS" "$TREASURY_STATUS" <<'PY'
import datetime, json, sys
out, market, treasury = sys.argv[1:]
json.dump({"setup_finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"runtime":"WSL2 native","hadoop":"3.5.0","pig":"0.18.0","spark":"3.5.6","java":"17","market_status":market,"treasury_status":treasury,"raw_root":"data/raw","events_status":"TEST_DEMO_FIXTURE"}, open(out,"w",encoding="utf-8"), indent=2)
PY
echo "[setup] Complete. Next: scripts/wsl/start.sh"
