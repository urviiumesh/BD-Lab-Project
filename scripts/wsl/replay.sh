#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
SOURCE="${1:-$FINSCOPE_RAW/market_observations.csv}"
BATCH_SIZE="${2:-10}"
MAX_BATCHES="${3:-0}"
mkdir -p "$FINSCOPE_RUNTIME/replay"
python3 - "$SOURCE" "$BATCH_SIZE" "$MAX_BATCHES" <<'PY'
import csv, os, subprocess, sys, time
source, batch_size, max_batches = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rows = list(csv.reader(open(source, newline='', encoding='utf-8')))
header, data = rows[0], rows[1:]
for batch_index, start in enumerate(range(0, len(data), batch_size)):
    if max_batches and batch_index >= max_batches: break
    chunk = data[start:start+batch_size]
    local = f"/tmp/finscope_replay_{batch_index:05d}.csv"
    with open(local, 'w', newline='', encoding='utf-8') as fh: csv.writer(fh).writerows([header] + chunk)
    final = f"/finscope/stream/inbox/replay_{batch_index:05d}.csv"
    tmp = final + '.partial'
    subprocess.run(['hdfs','dfs','-put','-f',local,tmp],check=True)
    subprocess.run(['hdfs','dfs','-mv',tmp,final],check=True)
    os.unlink(local)
    print({'batch':batch_index,'rows':len(chunk),'hdfs_path':final})
    time.sleep(1)
PY
printf '{"status":"success","source":"%s","engine":"HDFS file replay"}\n' "$SOURCE" | tee "$FINSCOPE_PROCESSED/replay_evidence.json"
