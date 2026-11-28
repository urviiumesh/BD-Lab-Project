[CmdletBinding()]
param(
    [string]$InputPath = 'hdfs:///finscope/stream/inbox',
    [string]$OutputPath = 'hdfs:///finscope/gold/stream_metrics',
    [string]$CheckpointPath = 'hdfs:///finscope/checkpoints/stream_metrics',
    [int]$IntervalSeconds = 5,
    [int]$DurationSeconds = 0,
    [switch]$Once,
    [switch]$Background,
    [switch]$Foreground
)

$ErrorActionPreference = 'Stop'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment -RequireTools
$sparkSubmit = Join-Path $p.Spark 'bin\spark-submit.cmd'
$job = Join-Path $p.Root 'pipelines\streaming\streaming_job.py'
$log = Join-Path $p.Logs ("streaming_{0}.log" -f (Get-Date).ToUniversalTime().ToString('yyyyMMdd_HHmmss'))
$evidence = Join-Path $p.Processed 'streaming_job_evidence.json'

if ($Background -and -not $Foreground) {
    $argList = @('-NoProfile','-ExecutionPolicy','Bypass','-File',$MyInvocation.MyCommand.Path,'-Foreground','-InputPath',$InputPath,'-OutputPath',$OutputPath,'-CheckpointPath',$CheckpointPath,'-IntervalSeconds',"$IntervalSeconds",'-DurationSeconds',"$DurationSeconds")
    if ($Once) { $argList += '-Once' }
    $proc = Start-Process -FilePath 'powershell.exe' -ArgumentList $argList -WorkingDirectory $p.Root -RedirectStandardOutput $log -RedirectStandardError "$log.err" -PassThru
    Set-Content -LiteralPath (Join-Path $p.Pids 'streaming.pid') -Value $proc.Id -Encoding ASCII
    Write-Output "Structured Streaming started in background: pid=$($proc.Id), log=$log"
    exit 0
}

try {
    if (-not (Test-FinScopePort -Port 9870)) { & (Join-Path $scriptRoot 'start_hadoop.ps1') }
    $hdfs = Join-Path $p.Hadoop 'bin\hdfs.cmd'
    & $hdfs dfs -mkdir -p $InputPath $OutputPath $CheckpointPath 2>&1 | Add-Content -LiteralPath $log
    if ($LASTEXITCODE -ne 0) { throw 'Could not create HDFS Structured Streaming paths' }
    $args = @('--master','local[2]','--conf','spark.driver.memory=1g',$job,'--input',$InputPath,'--output',$OutputPath,'--checkpoint',$CheckpointPath,'--evidence-output',$evidence,'--interval-seconds',"$IntervalSeconds",'--duration-seconds',"$DurationSeconds")
    if ($Once) { $args += '--once' }
    Write-FinScopeLog 'Starting Spark Structured Streaming file source' 'INFO' $log
    $output = & $sparkSubmit @args 2>&1
    $exitCode = $LASTEXITCODE
    ($output -join [Environment]::NewLine) | Add-Content -LiteralPath $log
    if ($exitCode -ne 0) { throw "Structured Streaming failed with exit code $exitCode. See $log" }
    Write-FinScopeLog 'Structured Streaming completed successfully' 'INFO' $log
} catch {
    Write-FinScopeLog $_.Exception.Message 'ERROR' $log
    throw
}
