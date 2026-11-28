[CmdletBinding()]
param([switch]$Json)
$ErrorActionPreference = 'Continue'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment
$status = [ordered]@{ checked_at_utc=(Get-Date).ToUniversalTime().ToString('o'); tools=[ordered]@{}; services=[ordered]@{}; hdfs=[ordered]@{}; yarn=[ordered]@{} }

foreach ($item in @(
    @{name='java'; command=(Join-Path $p.Jdk 'bin\java.exe'); args=@('-version')},
    @{name='hadoop'; command=(Join-Path $p.Hadoop 'bin\hadoop.cmd'); args=@('version')},
    @{name='pig'; command=(Join-Path $p.Pig 'bin\pig.cmd'); args=@('-version')},
    @{name='spark-submit'; command=(Join-Path $p.Spark 'bin\spark-submit.cmd'); args=@('--version')}
)) {
    $ok = Test-Path -LiteralPath $item.command
    $output = ''
    if ($ok) { try { $output = (& $item.command @($item.args) 2>&1 | Out-String).Trim() } catch { $output = $_.Exception.Message; $ok=$false } }
    $status.tools[$item.name] = [ordered]@{ available=$ok; path=$item.command; output=$output.Substring(0,[Math]::Min(600,$output.Length)) }
}
foreach ($svc in @(@{name='namenode';port=9870},@{name='datanode';port=9864},@{name='resourcemanager';port=8088},@{name='nodemanager';port=8042})) {
    $status.services[$svc.name] = [ordered]@{ port=$svc.port; listening=(Test-FinScopePort -Port $svc.port) }
}
if ($status.services.namenode.listening) {
    $hdfsCmd = Join-Path $p.Hadoop 'bin\hdfs.cmd'
    $listing = (& $hdfsCmd dfs -ls -R /finscope 2>&1 | Out-String).Trim()
    try { $storage = (& $hdfsCmd dfsadmin -report 2>&1 | Out-String).Trim() } catch { $storage = $_.Exception.Message }
    $status.hdfs = [ordered]@{ reachable=$true; listing=$listing; storage=$storage }
} else { $status.hdfs = [ordered]@{ reachable=$false; error='NameNode web port 9870 is not listening' } }
if ($status.services.resourcemanager.listening) {
    $yarnCmd = Join-Path $p.Hadoop 'bin\yarn.cmd'
    $status.yarn = [ordered]@{ reachable=$true; nodes=((& $yarnCmd node -list 2>&1 | Out-String).Trim()); applications=((& $yarnCmd application -list 2>&1 | Out-String).Trim()) }
} else { $status.yarn = [ordered]@{ reachable=$false; error='ResourceManager web port 8088 is not listening' } }
Write-FinScopeJson $status (Join-Path $p.Processed 'health_local.json')
if ($Json) { $status | ConvertTo-Json -Depth 8; exit 0 }
$status | ConvertTo-Json -Depth 8
if (-not $status.hdfs.reachable -or -not $status.yarn.reachable) { exit 2 }
