[CmdletBinding()]
param(
    [switch]$SkipData,
    [switch]$ForceData
)

$ErrorActionPreference = 'Stop'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptRoot '..\infrastructure\WindowsEnvironment.ps1')
$p = Ensure-FinScopeDirectories
$v = Get-FinScopeVersions
$log = Join-Path $p.Logs 'setup_local.log'

try {
    Write-FinScopeLog 'Starting native Windows FinScope setup' 'INFO' $log
    $downloadDir = Join-Path $p.Tools 'downloads'
    if (-not (Test-Path -LiteralPath $downloadDir)) { New-Item -ItemType Directory -Path $downloadDir -Force | Out-Null }

    $hadoopArchive = Join-Path $downloadDir "hadoop-$($v.HadoopVersion).tar.gz"
    $pigArchive = Join-Path $downloadDir "pig-$($v.PigVersion).tar.gz"
    $sparkArchive = Join-Path $downloadDir "spark-$($v.SparkVersion)-bin-hadoop3.tgz"
    $jdkArchive = Join-Path $downloadDir "OpenJDK17U-jdk_x64_windows_hotspot_17.0.13_11.zip"
    Invoke-FinScopeDownload $v.HadoopArchive $hadoopArchive
    Invoke-FinScopeDownload $v.PigArchive $pigArchive
    Invoke-FinScopeDownload $v.SparkArchive $sparkArchive
    Invoke-FinScopeDownload $v.JdkArchive $jdkArchive

    Expand-FinScopeTarGz $hadoopArchive $p.Hadoop "hadoop-$($v.HadoopVersion)"
    Expand-FinScopeTarGz $pigArchive $p.Pig "pig-$($v.PigVersion)"
    Expand-FinScopeTarGz $sparkArchive $p.Spark "spark-$($v.SparkVersion)-bin-hadoop3"
    Expand-FinScopeZip $jdkArchive $p.Jdk

    $winutils = Join-Path $p.Hadoop 'bin\winutils.exe'
    if (-not (Test-Path -LiteralPath $winutils)) {
        Invoke-FinScopeDownload $v.WinutilsArchive $winutils
    }
    Install-FinScopeHadoopConfiguration
    $envState = Initialize-FinScopeEnvironment -RequireTools
    & (Join-Path $p.Jdk 'bin\java.exe') -version 2>&1 | Out-File -FilePath (Join-Path $p.Processed 'java_version.txt') -Encoding utf8

    $manifest = [ordered]@{
        setup_started_utc = (Get-Date).ToUniversalTime().ToString('o')
        repository_root = $p.Root
        pinned_versions = [ordered]@{ hadoop=$v.HadoopVersion; pig=$v.PigVersion; spark=$v.SparkVersion; jdk=$v.JdkVersion }
        archives = @()
        data = [ordered]@{}
    }
    foreach ($archive in @($hadoopArchive,$pigArchive,$sparkArchive,$jdkArchive)) {
        $manifest.archives += [ordered]@{ path=$archive; sha256=(Get-Content -LiteralPath "$archive.sha256" -Raw).Trim(); bytes=(Get-Item -LiteralPath $archive).Length }
    }

    if (-not $SkipData) {
        $year = [int]$v.SampleYear
        $marketOut = Join-Path $p.Raw 'market_observations.csv'
        $rawMarketDir = Join-Path $p.Raw 'coinbase'
        if ($ForceData -and (Test-Path -LiteralPath $rawMarketDir)) { Remove-Item -LiteralPath $rawMarketDir -Recurse -Force }
        if (-not (Test-Path -LiteralPath $rawMarketDir)) { New-Item -ItemType Directory -Path $rawMarketDir -Force | Out-Null }
        $marketRecords = New-Object System.Collections.Generic.List[object]
        $marketErrors = New-Object System.Collections.Generic.List[string]
        foreach ($product in $v.CoinbaseProducts) {
            $from = [DateTime]::new($year,1,1,0,0,0,[DateTimeKind]::Utc)
            $to = [DateTime]::new($year+1,1,1,0,0,0,[DateTimeKind]::Utc)
            while ($from -lt $to) {
                $next = $from.AddDays(90)
                if ($next -gt $to) { $next = $to }
                $tag = '{0}_{1}_{2}' -f $product.Replace('-',''), $from.ToString('yyyyMMdd'), $next.ToString('yyyyMMdd')
                $chunk = Join-Path $rawMarketDir "$tag.json"
                try {
                    if (-not (Test-Path -LiteralPath $chunk)) {
                        $startUnix = [DateTimeOffset]$from | ForEach-Object { $_.ToUnixTimeSeconds() }
                        $endUnix = [DateTimeOffset]$next | ForEach-Object { $_.ToUnixTimeSeconds() }
                        $uri = "https://api.exchange.coinbase.com/products/$product/candles?granularity=86400&start=$startUnix&end=$endUnix"
                        Invoke-WebRequest -UseBasicParsing -Uri $uri -Headers @{ 'User-Agent'='FinScope-local-research/1.0' } -OutFile "$chunk.partial" -TimeoutSec 120
                        Move-Item -LiteralPath "$chunk.partial" -Destination $chunk -Force
                    }
                    $rows = Get-Content -LiteralPath $chunk -Raw | ConvertFrom-Json
                    foreach ($row in $rows) {
                        $time = [DateTimeOffset]::FromUnixTimeSeconds([int64]$row[0]).UtcDateTime
                        $marketRecords.Add([pscustomobject]@{
                            event_id = "$product-$([int64]$row[0])"
                            symbol = $product
                            event_time = $time.ToString('o')
                            open = [double]$row[3]
                            high = [double]$row[2]
                            low = [double]$row[1]
                            close = [double]$row[4]
                            volume = [double]$row[5]
                            source = 'Coinbase Exchange public candles'
                            data_label = 'HISTORICAL_PUBLIC_API'
                        })
                    }
                } catch {
                    $marketErrors.Add("$product $($from.ToString('yyyy-MM-dd')): $($_.Exception.Message)")
                }
                $from = $next
            }
        }
        if ($marketRecords.Count -gt 0) {
            $marketRecords | Sort-Object symbol,event_time -Unique | Export-Csv -LiteralPath $marketOut -NoTypeInformation -Encoding UTF8
            $manifest.data.market = [ordered]@{ status='downloaded'; source='Coinbase Exchange public candles'; records=(Import-Csv $marketOut).Count; path=$marketOut; errors=@($marketErrors) }
        } else {
            Copy-Item -LiteralPath (Join-Path $p.Sample 'market_observations.csv') -Destination $marketOut -Force
            $manifest.data.market = [ordered]@{ status='demo_fixture_fallback'; source='data/sample/market_observations.csv'; records=(Import-Csv $marketOut).Count; errors=@($marketErrors); warning='Public market download was unavailable; this file is explicitly labelled TEST_DEMO_FIXTURE.' }
        }

        $treasuryOut = Join-Path $p.Raw "treasury_yield_curve_$year.csv"
        try {
            if (-not (Test-Path -LiteralPath $treasuryOut)) {
                $uri = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/$year/all?type=daily_treasury_yield_curve&field_tdr_date_value=$year&page&_format=csv"
                Invoke-WebRequest -UseBasicParsing -Uri $uri -Headers @{ 'User-Agent'='FinScope-local-research/1.0' } -OutFile "$treasuryOut.partial" -TimeoutSec 120
                Move-Item -LiteralPath "$treasuryOut.partial" -Destination $treasuryOut -Force
            }
            $manifest.data.treasury = [ordered]@{ status='downloaded'; source='US Treasury daily treasury yield curve CSV'; path=$treasuryOut; records=(Get-Content $treasuryOut | Measure-Object -Line).Lines - 1 }
        } catch {
            $manifest.data.treasury = [ordered]@{ status='unavailable'; source='US Treasury daily treasury yield curve CSV'; error=$_.Exception.Message }
        }

        $eventsOut = Join-Path $p.Raw 'events.csv'
        Copy-Item -LiteralPath (Join-Path $p.Sample 'events.csv') -Destination $eventsOut -Force
        $manifest.data.events = [ordered]@{ status='demo_fixture'; source='data/sample/events.csv'; records=(Import-Csv $eventsOut).Count; warning='Checked-in schema fixture only; not evidence of GDELT retrieval.' }
    }
    $manifest.setup_finished_utc = (Get-Date).ToUniversalTime().ToString('o')
    Write-FinScopeJson $manifest (Join-Path $p.Processed 'setup_manifest.json')
    Write-FinScopeLog 'Native setup completed. Run start_hadoop.ps1 next.' 'INFO' $log
} catch {
    Write-FinScopeLog $_.Exception.Message 'ERROR' $log
    throw
}
