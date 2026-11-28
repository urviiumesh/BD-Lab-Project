#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
stop-yarn.sh || true
stop-dfs.sh || true
echo "[hadoop] local daemons stopped; HDFS data retained at $FINSCOPE_RUNTIME/hdfs"
