param([switch]$Once)
$ErrorActionPreference='Stop'
$mode = if ($Once) { '--once' } else { '--duration-seconds 60' }
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/run_streaming.sh $mode"
if ($LASTEXITCODE -ne 0) { throw "Spark streaming failed with exit code $LASTEXITCODE" }
