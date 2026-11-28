[CmdletBinding()]
param(
    [string]$MarketInput = 'hdfs:///finscope/bronze/market/source=coinbase/market_observations.csv',
    [string]$EventInput = 'hdfs:///finscope/bronze/events/source=fixture/events.csv'
)

$ErrorActionPreference = 'Stop'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment -RequireTools
$logPath = Join-Path $p.Logs ("pig_{0}.log" -f (Get-Date).ToUniversalTime().ToString('yyyyMMdd_HHmmss'))
$pig = Join-Path $p.Pig 'bin\pig.cmd'
$hdfs = Join-Path $p.Hadoop 'bin\hdfs.cmd'

function Invoke-PigLatinJob {
    param([string]$Name, [string]$Script, [string[]]$Parameters, [string]$OutputPath, [string]$LocalOutput)
    Write-FinScopeLog "Starting Pig MapReduce job $Name" 'INFO' $logPath
    & $hdfs dfs -rm -r -f $OutputPath 2>&1 | Out-Null
    $args = @('-x','mapreduce')
    foreach ($param in $Parameters) { $args += @('-param', $param) }
    $args += @('-f', $Script)
    $jobLog = Join-Path $p.Logs "pig_$Name.log"
    $output = & $pig @args 2>&1
    $exitCode = $LASTEXITCODE
    ($output -join [Environment]::NewLine) | Set-Content -LiteralPath $jobLog -Encoding UTF8
    ($output -join [Environment]::NewLine) | Add-Content -LiteralPath $logPath
    if ($exitCode -ne 0) { throw "Pig job $Name failed with exit code $exitCode. See $jobLog" }
    $evidence = @($output | Select-String -Pattern 'MapReduce Jobs Launched|job_[0-9]+|application_[0-9]+|HadoopVersion|Success' | ForEach-Object { $_.ToString() })
    if (Test-Path -LiteralPath $LocalOutput) { Remove-Item -LiteralPath $LocalOutput -Force }
    & $hdfs dfs -getmerge $OutputPath $LocalOutput 2>&1 | Add-Content -LiteralPath $logPath
    if ($LASTEXITCODE -ne 0) { throw "Pig job $Name completed but HDFS output could not be copied to $LocalOutput" }
    return [ordered]@{ name=$Name; status='process_exit_0'; engine='mapreduce'; output_hdfs=$OutputPath; output_local=$LocalOutput; log=$jobLog; mapreduce_evidence=$evidence }
}

try {
    if (-not (Test-FinScopePort -Port 9870)) { & (Join-Path $scriptRoot 'start_hadoop.ps1') }
    if (-not (Test-Path -LiteralPath (Join-Path $p.Raw 'market_observations.csv'))) { throw 'Raw market data is missing. Run scripts/setup_local.ps1 first.' }
    if (-not (Test-Path -LiteralPath (Join-Path $p.Raw 'events.csv'))) { throw 'Raw event data is missing. Run scripts/setup_local.ps1 first.' }
    $marketScript = Join-Path $p.Root 'pipelines\pig\clean_market.pig'
    $eventScript = Join-Path $p.Root 'pipelines\pig\clean_events.pig'
    $joinScript = Join-Path $p.Root 'pipelines\pig\join_market_events.pig'
    $runId = (Get-Date).ToUniversalTime().ToString('yyyyMMdd_HHmmss')
    $results = @()
    $results += Invoke-PigLatinJob 'market' $marketScript @("INPUT=$MarketInput", "OUTPUT=hdfs:///finscope/silver/market/run=$runId") "hdfs:///finscope/silver/market/run=$runId" (Join-Path $p.Processed 'pig_market_summary.csv')
    $results += Invoke-PigLatinJob 'events' $eventScript @("INPUT=$EventInput", "OUTPUT=hdfs:///finscope/silver/events/run=$runId") "hdfs:///finscope/silver/events/run=$runId" (Join-Path $p.Processed 'pig_event_summary.csv')
    $results += Invoke-PigLatinJob 'market_events_join' $joinScript @("MARKET_INPUT=$MarketInput", "EVENT_INPUT=$EventInput", "OUTPUT=hdfs:///finscope/silver/market_events/run=$runId") "hdfs:///finscope/silver/market_events/run=$runId" (Join-Path $p.Processed 'pig_market_events.csv')
    $evidence = [ordered]@{ run_id=$runId; completed_utc=(Get-Date).ToUniversalTime().ToString('o'); jobs=$results; note='Exit code 0 means Pig returned success. mapreduce_evidence contains the counters/job identifiers printed by Pig; an empty list is not treated as proof of a completed MapReduce counter report.' }
    Write-FinScopeJson $evidence (Join-Path $p.Processed 'pig_evidence.json')
    Write-FinScopeLog 'Pig pipeline completed; see data/processed/pig_evidence.json' 'INFO' $logPath
} catch {
    Write-FinScopeLog $_.Exception.Message 'ERROR' $logPath
    throw
}
