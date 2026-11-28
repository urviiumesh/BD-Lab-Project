$ErrorActionPreference='Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/run_spark_batch.sh"
if ($LASTEXITCODE -ne 0) { throw "Spark batch failed with exit code $LASTEXITCODE" }
