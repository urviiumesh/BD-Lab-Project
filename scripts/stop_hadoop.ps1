[CmdletBinding()]
param()
$ErrorActionPreference = 'Continue'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment
$log = Join-Path $p.Logs 'stop_hadoop.log'

foreach ($name in @('nodemanager','resourcemanager','datanode','namenode')) {
    $pidFile = Join-Path $p.Pids "$name.pid"
    if (Test-Path -LiteralPath $pidFile) {
        $id = 0
        [int]::TryParse((Get-Content -LiteralPath $pidFile -Raw).Trim(), [ref]$id) | Out-Null
        if ($id -gt 0) {
            $proc = Get-Process -Id $id -ErrorAction SilentlyContinue
            if ($proc) { Stop-Process -Id $id -Force -ErrorAction SilentlyContinue; Write-FinScopeLog "Stopped $name pid=$id" 'INFO' $log }
        }
        Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
    }
}
Write-FinScopeLog 'Stop request completed; HDFS data directories were preserved' 'INFO' $log
