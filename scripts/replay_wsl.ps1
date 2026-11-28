param([int]$BatchSize=10,[int]$MaxBatches=3)
$ErrorActionPreference='Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/replay.sh data/raw/market_observations.csv $BatchSize $MaxBatches"
if ($LASTEXITCODE -ne 0) { throw "Replay failed with exit code $LASTEXITCODE" }
