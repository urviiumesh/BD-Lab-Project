#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
MISSING=0
for f in sp500_fred.csv NASDAQCOM.csv NIKKEI225.csv DGS10.csv T10Y2Y.csv DCOILWTICO.csv DEXUSUK.csv DEXJPUS.csv DEXSZUS.csv DEXTHUS.csv CBBTCUSD.csv CPIAUCSL.csv UNRATE.csv; do
  [[ -s "$FINSCOPE_ROOT/data/game/$f" ]] || MISSING=1
done
if [[ "$MISSING" == "1" ]]; then
  bash "$FINSCOPE_ROOT/scripts/wsl/download_game_data.sh"
else
  python3 "$FINSCOPE_ROOT/scripts/build_game_cases.py"
fi
bash "$FINSCOPE_ROOT/scripts/wsl/start.sh"
hdfs dfs -mkdir -p /finscope/bronze/night_market
hdfs dfs -put -f "$FINSCOPE_ROOT/data/game/case_file.csv" /finscope/bronze/night_market/case_file.csv
bash "$FINSCOPE_ROOT/scripts/wsl/build_java.sh" >/dev/null
bash "$FINSCOPE_ROOT/scripts/wsl/run_java_hadoop.sh" >/dev/null
bash "$FINSCOPE_ROOT/scripts/wsl/run_pig_java.sh" >/dev/null
bash "$FINSCOPE_ROOT/scripts/wsl/run_spark_java.sh" >/dev/null
python3 - "$FINSCOPE_PROCESSED/java_pipeline_evidence.json" "$FINSCOPE_ROOT/data/game/case_file.csv" <<'PY'
import csv, json, sys
from datetime import datetime, timezone
with open(sys.argv[2], newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
payload = {
    "status": "success",
    "runtime": "Java 17 local WSL2",
    "stages": ["Hadoop Java MapReduce", "Pig Latin via Java runner", "Spark SQL Java"],
    "case_rows": len(rows),
    "cases": len({row["case_id"] for row in rows}),
    "source": "FRED SP500, NASDAQCOM, NIKKEI225, FX, CBBTCUSD, VIXCLS, DFF, DGS10, T10Y2Y, DCOILWTICO, CPIAUCSL, UNRATE",
    "completed_at_utc": datetime.now(timezone.utc).isoformat(),
}
json.dump(payload, open(sys.argv[1], "w", encoding="utf-8"), indent=2)
print(json.dumps(payload))
PY
