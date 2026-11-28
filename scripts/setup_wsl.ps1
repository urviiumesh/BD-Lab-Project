$ErrorActionPreference='Stop'
wsl -d Ubuntu -- bash -lc "cd /mnt/d/FinTech && bash scripts/wsl/setup_local.sh"
if ($LASTEXITCODE -ne 0) { throw "WSL setup failed with exit code $LASTEXITCODE" }
