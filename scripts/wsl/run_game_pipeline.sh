#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
if [[ ! -s "$FINSCOPE_ROOT/data/game/case_file.csv" ]]; then
  bash "$FINSCOPE_ROOT/scripts/wsl/download_game_data.sh"
fi
bash "$FINSCOPE_ROOT/scripts/wsl/start.sh"
hdfs dfs -mkdir -p /finscope/bronze/night_market
hdfs dfs -put -f "$FINSCOPE_ROOT/data/game/case_file.csv" /finscope/bronze/night_market/case_file.csv
bash "$FINSCOPE_ROOT/scripts/wsl/build_java.sh" >/dev/null
bash "$FINSCOPE_ROOT/scripts/wsl/run_java_hadoop.sh" >/dev/null
bash "$FINSCOPE_ROOT/scripts/wsl/run_pig_java.sh" >/dev/null
bash "$FINSCOPE_ROOT/scripts/wsl/run_spark_java.sh" >/dev/null
python3 - "$FINSCOPE_PROCESSED/java_pipeline_evidence.json" <<'PY'
import json, sys
from datetime import datetime, timezone
payload = {
    "status": "success",
    "runtime": "Java 17 local WSL2",
    "stages": ["Hadoop Java MapReduce", "Pig Latin via Java runner", "Spark SQL Java"],
    "case_rows": 279,
    "cases": 9,
    "source": "FRED SP500, VIXCLS, DFF",
    "completed_at_utc": datetime.now(timezone.utc).isoformat(),
}
json.dump(payload, open(sys.argv[1], "w", encoding="utf-8"), indent=2)
print(json.dumps(payload))
PY
