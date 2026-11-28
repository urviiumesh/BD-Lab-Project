$ErrorActionPreference='Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/health.sh"
if ($LASTEXITCODE -ne 0) { throw "WSL health failed with exit code $LASTEXITCODE" }
