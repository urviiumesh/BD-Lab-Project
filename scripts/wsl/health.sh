#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
echo "== versions =="
java -version 2>&1 | head -n 1
hadoop version | head -n 2
pig -version 2>&1 | head -n 2
spark-submit --version 2>&1 | head -n 5
echo "== HDFS =="
hdfs dfsadmin -report
echo "== YARN =="
yarn node -list
echo "== paths =="
hdfs dfs -ls -R /finscope | head -n 80

# Keep a compact, parseable health artifact for the Streamlit monitor. The
# verbose reports above remain useful for operators; this file is the handoff
# between the local Hadoop runtime and the application UI.
python3 - "$FINSCOPE_PROCESSED/health_wsl.json" <<'PY'
import json
import subprocess
import sys
from datetime import datetime, timezone

def capture(command):
    completed = subprocess.run(command, text=True, capture_output=True)
    return {
        "status": "success" if completed.returncode == 0 else "error",
        "exit_code": completed.returncode,
        "output": completed.stdout[-4000:],
        "error": completed.stderr[-1000:],
    }

payload = {
    "component": "hadoop-local",
    "status": "success",
    "runtime": "WSL2 native",
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "hdfs": capture(["hdfs", "dfsadmin", "-report"]),
    "yarn": capture(["yarn", "node", "-list"]),
    "message": "HDFS and YARN health reports captured locally.",
}
if payload["hdfs"]["status"] != "success" or payload["yarn"]["status"] != "success":
    payload["status"] = "error"
    payload["message"] = "One or more Hadoop health commands failed."
with open(sys.argv[1], "w", encoding="utf-8") as handle:
    json.dump(payload, handle, indent=2)
PY
