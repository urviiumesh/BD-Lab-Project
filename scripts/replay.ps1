[CmdletBinding()]
param(
    [string]$SourcePath = '',
    [string]$InputPath = 'hdfs:///finscope/stream/inbox',
    [int]$BatchSize = 10,
    [int]$MaxBatches = 0,
    [int]$DelaySeconds = 2,
    [int]$StartRow = 0
)

$ErrorActionPreference = 'Stop'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Initialize-FinScopeEnvironment -RequireTools
if (-not $SourcePath) { $SourcePath = Join-Path $p.Raw 'market_observations.csv' }
$hdfs = Join-Path $p.Hadoop 'bin\hdfs.cmd'
$log = Join-Path $p.Logs ("replay_{0}.log" -f (Get-Date).ToUniversalTime().ToString('yyyyMMdd_HHmmss'))

try {
    if (-not (Test-Path -LiteralPath $SourcePath)) { throw "Replay source does not exist: $SourcePath. Run setup_local.ps1 first." }
    if ($BatchSize -lt 1) { throw 'BatchSize must be at least 1' }
    if (-not (Test-FinScopePort -Port 9870)) { & (Join-Path $scriptRoot 'start_hadoop.ps1') }
    & $hdfs dfs -mkdir -p $InputPath 2>&1 | Add-Content -LiteralPath $log
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the HDFS replay input path' }
    $lines = @(Get-Content -LiteralPath $SourcePath)
    if ($lines.Count -lt 2) { throw 'Replay source has no data rows' }
    $header = $lines[0]
    $dataRows = @($lines | Select-Object -Skip 1)
    $batchCount = 0
    $rowIndex = $StartRow
    $published = New-Object System.Collections.Generic.List[object]
    while ($rowIndex -lt $dataRows.Count) {
        if ($MaxBatches -gt 0 -and $batchCount -ge $MaxBatches) { break }
        $chunkRows = @($dataRows | Select-Object -Skip $rowIndex -First $BatchSize)
        if ($chunkRows.Count -eq 0) { break }
        $batchId = '{0:D5}' -f $batchCount
        $fileName = "replay_{0}_{1}.csv" -f (Get-Date).ToUniversalTime().ToString('yyyyMMdd_HHmmss'), $batchId
        $localTemp = Join-Path $p.Runtime "replay\$fileName.tmp"
        @($header) + $chunkRows | Set-Content -LiteralPath $localTemp -Encoding UTF8
        $hdfsTemp = "$InputPath/.$fileName.tmp"
        $hdfsFinal = "$InputPath/$fileName"
        & $hdfs dfs -rm -f $hdfsTemp 2>&1 | Out-Null
        & $hdfs dfs -put -f $localTemp $hdfsTemp 2>&1 | Add-Content -LiteralPath $log
        if ($LASTEXITCODE -ne 0) { throw "Could not upload replay batch $fileName" }
        & $hdfs dfs -mv $hdfsTemp $hdfsFinal 2>&1 | Add-Content -LiteralPath $log
        if ($LASTEXITCODE -ne 0) { throw "Could not atomically publish replay batch $fileName" }
        Remove-Item -LiteralPath $localTemp -Force
        $published.Add([ordered]@{ file=$fileName; rows=$chunkRows.Count; hdfs_path=$hdfsFinal; published_utc=(Get-Date).ToUniversalTime().ToString('o') })
        $batchCount++
        $rowIndex += $chunkRows.Count
        if ($DelaySeconds -gt 0 -and $rowIndex -lt $dataRows.Count) { Start-Sleep -Seconds $DelaySeconds }
    }
    $evidence = [ordered]@{ status='success'; source=$SourcePath; source_label='Rows copied from the locally archived public Coinbase CSV or explicitly labelled demo fixture'; input=$InputPath; start_row=$StartRow; batch_size=$BatchSize; batches_published=$published.Count; rows_published=(($published | Measure-Object -Property rows -Sum).Sum); batches=@($published); completed_utc=(Get-Date).ToUniversalTime().ToString('o'); log=$log }
    Write-FinScopeJson $evidence (Join-Path $p.Processed 'replay_evidence.json')
    $evidence | ConvertTo-Json -Depth 8
} catch {
    Write-FinScopeLog $_.Exception.Message 'ERROR' $log
    throw
}
