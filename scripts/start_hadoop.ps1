[CmdletBinding()]
param([switch]$SkipUpload)

$ErrorActionPreference = 'Stop'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment -RequireTools
$log = Join-Path $p.Logs 'start_hadoop.log'

function Start-FinScopeDaemon {
    param([string]$Name, [string]$Command, [string[]]$Arguments, [int]$Port)
    $pidFile = Join-Path $p.Pids "$Name.pid"
    if (Test-FinScopePort -Port $Port) {
        Write-FinScopeLog "$Name already listening on $Port" 'INFO' $log
        return
    }
    $out = Join-Path $p.Logs "$Name.out.log"
    $err = Join-Path $p.Logs "$Name.err.log"
    Write-FinScopeLog "Starting $Name" 'INFO' $log
    $proc = Start-Process -FilePath $Command -ArgumentList $Arguments -WorkingDirectory $p.Root -RedirectStandardOutput $out -RedirectStandardError $err -PassThru
    Set-Content -LiteralPath $pidFile -Value $proc.Id -Encoding ASCII
    Start-Sleep -Seconds 3
    if (-not (Test-FinScopePort -Port $Port)) {
        $tail = if (Test-Path $err) { (Get-Content -LiteralPath $err -Tail 30) -join [Environment]::NewLine } else { '' }
        throw "$Name did not open port $Port. See $err. $tail"
    }
}

try {
    Ensure-FinScopeDirectories | Out-Null
    Install-FinScopeHadoopConfiguration
    $nameVersion = Join-Path $p.HdfsName 'current\VERSION'
    if (-not (Test-Path -LiteralPath $nameVersion)) {
        Write-FinScopeLog 'Formatting the HDFS NameNode once' 'INFO' $log
        & (Join-Path $p.Hadoop 'bin\hdfs.cmd') namenode -format -force -nonInteractive 2>&1 | Tee-Object -FilePath (Join-Path $p.Logs 'namenode-format.log')
        if ($LASTEXITCODE -ne 0) { throw "NameNode format failed with exit code $LASTEXITCODE" }
    }
    Start-FinScopeDaemon 'namenode' (Join-Path $p.Hadoop 'bin\hdfs.cmd') @('namenode') 9870
    Start-FinScopeDaemon 'datanode' (Join-Path $p.Hadoop 'bin\hdfs.cmd') @('datanode') 9864
    Start-FinScopeDaemon 'resourcemanager' (Join-Path $p.Hadoop 'bin\yarn.cmd') @('resourcemanager') 8088
    Start-FinScopeDaemon 'nodemanager' (Join-Path $p.Hadoop 'bin\yarn.cmd') @('nodemanager') 8042

    & (Join-Path $p.Hadoop 'bin\hdfs.cmd') dfs -mkdir -p /finscope/bronze/market/source=coinbase /finscope/bronze/macro/source=treasury /finscope/bronze/events/source=fixture /finscope/silver/market /finscope/silver/events /finscope/gold/returns /finscope/gold/correlations /finscope/gold/stream_metrics /finscope/checkpoints
    if ($LASTEXITCODE -ne 0) { throw 'HDFS directory creation failed' }
    if (-not $SkipUpload) {
        $market = Join-Path $p.Raw 'market_observations.csv'
        $events = Join-Path $p.Raw 'events.csv'
        $treasury = Get-ChildItem -LiteralPath $p.Raw -Filter 'treasury_yield_curve_*.csv' | Select-Object -First 1
        if (Test-Path -LiteralPath $market) { & (Join-Path $p.Hadoop 'bin\hdfs.cmd') dfs -put -f $market /finscope/bronze/market/source=coinbase/market_observations.csv }
        if (Test-Path -LiteralPath $events) { & (Join-Path $p.Hadoop 'bin\hdfs.cmd') dfs -put -f $events /finscope/bronze/events/source=fixture/events.csv }
        if ($treasury) { & (Join-Path $p.Hadoop 'bin\hdfs.cmd') dfs -put -f $treasury.FullName /finscope/bronze/macro/source=treasury/$($treasury.Name) }
        if ($LASTEXITCODE -ne 0) { throw 'HDFS raw upload failed' }
    }
    Write-FinScopeLog 'Hadoop HDFS/YARN local services are started and raw paths are ready' 'INFO' $log
} catch {
    Write-FinScopeLog $_.Exception.Message 'ERROR' $log
    throw
}
