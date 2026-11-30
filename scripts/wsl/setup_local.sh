#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"

HADOOP_VERSION="3.5.0"
PIG_VERSION="0.18.0"
SPARK_VERSION="3.5.6"
DOWNLOADS="$FINSCOPE_RUNTIME/downloads"
mkdir -p "$DOWNLOADS" "$FINSCOPE_TOOLS" "$FINSCOPE_HADOOP_CONF" "$FINSCOPE_PROCESSED" "$FINSCOPE_ROOT/data/game" "$FINSCOPE_LOGS"

echo "[setup] Installing Java 17 and local command-line prerequisites"
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y openjdk-17-jdk curl wget python3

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

# Pig 0.18.0's Hadoop 3 build needs the legacy commons-collections class.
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
cp -f "$FINSCOPE_ROOT/infrastructure/wsl/spark-defaults.conf" "$FINSCOPE_TOOLS/spark/conf/spark-defaults.conf"
cat > "$FINSCOPE_HADOOP_CONF/hadoop-env.sh" <<EOF
export JAVA_HOME=$JAVA_HOME
export HADOOP_HEAPSIZE_MAX=1024
EOF

bash "$FINSCOPE_ROOT/scripts/wsl/download_game_data.sh"
echo "[setup] Complete. Next: scripts/wsl/run_game_pipeline.sh"
