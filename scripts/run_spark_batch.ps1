[CmdletBinding()]
param([string]$InputPath = 'hdfs:///finscope/bronze/market/source=coinbase/market_observations.csv')

$ErrorActionPreference = 'Stop'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment -RequireTools
$sparkSubmit = Join-Path $p.Spark 'bin\spark-submit.cmd'
$job = Join-Path $p.Root 'pipelines\spark\financial_batch.py'
$runId = (Get-Date).ToUniversalTime().ToString('yyyyMMdd_HHmmss')
$returnsOutput = "hdfs:///finscope/gold/returns/run=$runId"
$correlationsOutput = "hdfs:///finscope/gold/correlations/run=$runId"
$summaryOutput = "hdfs:///finscope/gold/portfolio_summary/run=$runId"
$log = Join-Path $p.Logs "spark_batch_$runId.log"

try {
    if (-not (Test-FinScopePort -Port 9870)) { & (Join-Path $scriptRoot 'start_hadoop.ps1') }
    $args = @('--master','local[2]','--conf','spark.driver.memory=1g','--conf','spark.sql.shuffle.partitions=2', $job,
        '--input',$InputPath,'--returns-output',$returnsOutput,'--correlations-output',$correlationsOutput,'--summary-output',$summaryOutput)
    Write-FinScopeLog 'Starting Spark SQL financial batch job' 'INFO' $log
    $output = & $sparkSubmit @args 2>&1
    $exitCode = $LASTEXITCODE
    ($output -join [Environment]::NewLine) | Set-Content -LiteralPath $log -Encoding UTF8
    if ($exitCode -ne 0) { throw "Spark batch failed with exit code $exitCode. See $log" }
    $localRun = Join-Path $p.Processed "spark_batch\$runId"
    New-Item -ItemType Directory -Path $localRun -Force | Out-Null
    $hdfs = Join-Path $p.Hadoop 'bin\hdfs.cmd'
    & $hdfs dfs -get -f $returnsOutput (Join-Path $localRun 'returns') 2>&1 | Add-Content -LiteralPath $log
    $getReturnsExit = $LASTEXITCODE
    & $hdfs dfs -get -f $summaryOutput (Join-Path $localRun 'summary') 2>&1 | Add-Content -LiteralPath $log
    $getSummaryExit = $LASTEXITCODE
    & $hdfs dfs -get -f $correlationsOutput (Join-Path $localRun 'correlations') 2>&1 | Add-Content -LiteralPath $log
    $getCorrelationExit = $LASTEXITCODE
    $jsonLine = @($output | Where-Object { $_ -match '"status"\s*:\s*"success"' })
    $evidence = [ordered]@{ run_id=$runId; status='process_exit_0'; spark_output=$jsonLine; input=$InputPath; outputs=[ordered]@{returns=$returnsOutput; correlations=$correlationsOutput; summary=$summaryOutput}; local_copy=$localRun; local_copy_exit_codes=@($getReturnsExit,$getSummaryExit,$getCorrelationExit); log=$log }
    Write-FinScopeJson $evidence (Join-Path $p.Processed 'spark_batch_evidence.json')
    Write-FinScopeLog 'Spark batch completed; see data/processed/spark_batch_evidence.json' 'INFO' $log
} catch {
    Write-FinScopeLog $_.Exception.Message 'ERROR' $log
    throw
}
