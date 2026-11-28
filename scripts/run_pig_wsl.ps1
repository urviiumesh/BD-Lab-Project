$ErrorActionPreference='Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/run_pig.sh"
if ($LASTEXITCODE -ne 0) { throw "Pig job failed with exit code $LASTEXITCODE" }
