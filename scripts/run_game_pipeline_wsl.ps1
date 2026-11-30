$ErrorActionPreference = 'Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/run_game_pipeline.sh"
if ($LASTEXITCODE -ne 0) { throw "Night Market Java pipeline failed with exit code $LASTEXITCODE" }
