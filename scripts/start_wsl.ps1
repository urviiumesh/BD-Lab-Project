$ErrorActionPreference='Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/start.sh"
if ($LASTEXITCODE -ne 0) { throw "WSL start failed with exit code $LASTEXITCODE" }
