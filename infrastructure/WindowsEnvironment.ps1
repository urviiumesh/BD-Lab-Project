Set-StrictMode -Version Latest

function Get-FinScopeRoot {
    return (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
}

function Get-FinScopeVersions {
    $root = Get-FinScopeRoot
    return Import-PowerShellDataFile (Join-Path $root 'infrastructure\versions.psd1')
}

function Get-FinScopePaths {
    $root = Get-FinScopeRoot
    [pscustomobject]@{
        Root = $root
        Tools = Join-Path $root '.tools'
        Runtime = Join-Path $root '.runtime'
        Logs = Join-Path $root 'logs'
        Raw = Join-Path $root 'data\raw'
        Sample = Join-Path $root 'data\sample'
        Processed = Join-Path $root 'data\processed'
        Hadoop = Join-Path $root '.tools\hadoop'
        Pig = Join-Path $root '.tools\pig'
        Spark = Join-Path $root '.tools\spark'
        Jdk = Join-Path $root '.tools\jdk'
        HadoopConf = Join-Path $root '.tools\hadoop\etc\hadoop'
        HdfsName = Join-Path $root '.runtime\hadoop\dfs\name'
        HdfsData = Join-Path $root '.runtime\hadoop\dfs\data'
        Pids = Join-Path $root '.runtime\pids'
        StreamInput = 'hdfs:///finscope/stream/inbox'
        StreamOutput = 'hdfs:///finscope/gold/stream_metrics'
        StreamCheckpoint = 'hdfs:///finscope/checkpoints/stream_metrics'
    }
}

function Ensure-FinScopeDirectories {
    $p = Get-FinScopePaths
    @($p.Tools, $p.Runtime, $p.Logs, $p.Raw, $p.Sample, $p.Processed, $p.Pids,
      (Join-Path $p.Runtime 'hadoop'), (Join-Path $p.Runtime 'replay')) | ForEach-Object {
        if (-not (Test-Path -LiteralPath $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
    }
    return $p
}

function Write-FinScopeLog {
    param([string]$Message, [string]$Level = 'INFO', [string]$LogFile)
    if (-not $LogFile) { $LogFile = Join-Path (Get-FinScopePaths).Logs 'local.log' }
    $line = '{0} [{1}] {2}' -f (Get-Date).ToUniversalTime().ToString('o'), $Level, $Message
    Add-Content -LiteralPath $LogFile -Value $line -Encoding UTF8
    Write-Output $line
}

function Invoke-FinScopeDownload {
    param([Parameter(Mandatory=$true)][string]$Uri, [Parameter(Mandatory=$true)][string]$Destination)
    $parent = Split-Path -Parent $Destination
    if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    if (Test-Path -LiteralPath $Destination) {
        Write-FinScopeLog "Using existing download $(Split-Path -Leaf $Destination)"
        return
    }
    $partial = "$Destination.partial"
    if (Test-Path -LiteralPath $partial) { Remove-Item -LiteralPath $partial -Force }
    Write-FinScopeLog "Downloading $Uri"
    Invoke-WebRequest -UseBasicParsing -Uri $Uri -OutFile $partial -TimeoutSec 1800
    Move-Item -LiteralPath $partial -Destination $Destination -Force
    $hash = (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash.ToLowerInvariant()
    Set-Content -LiteralPath "$Destination.sha256" -Value $hash -Encoding ASCII
    Write-FinScopeLog "Downloaded $(Split-Path -Leaf $Destination), sha256=$hash"
}

function Expand-FinScopeTarGz {
    param([string]$Archive, [string]$Destination, [string]$ExpectedTopDirectory)
    $marker = Join-Path $Destination '.extracted'
    if (Test-Path -LiteralPath $marker) { return }
    if (-not (Test-Path -LiteralPath $Destination)) { New-Item -ItemType Directory -Path $Destination -Force | Out-Null }
    Write-FinScopeLog "Extracting $(Split-Path -Leaf $Archive)"
    & tar.exe -xzf $Archive -C $Destination
    if ($LASTEXITCODE -ne 0) { throw "tar extraction failed for $Archive with exit code $LASTEXITCODE" }
    $top = Join-Path $Destination $ExpectedTopDirectory
    if (Test-Path -LiteralPath $top) {
        Get-ChildItem -LiteralPath $top -Force | Move-Item -Destination $Destination -Force
        Remove-Item -LiteralPath $top -Recurse -Force
    }
    Set-Content -LiteralPath $marker -Value (Get-Date).ToUniversalTime().ToString('o') -Encoding ASCII
}

function Expand-FinScopeZip {
    param([string]$Archive, [string]$Destination)
    $marker = Join-Path $Destination '.extracted'
    if (Test-Path -LiteralPath $marker) { return }
    if (-not (Test-Path -LiteralPath $Destination)) { New-Item -ItemType Directory -Path $Destination -Force | Out-Null }
    Write-FinScopeLog "Extracting $(Split-Path -Leaf $Archive)"
    Expand-Archive -LiteralPath $Archive -DestinationPath $Destination -Force
    $children = @(Get-ChildItem -LiteralPath $Destination -Force)
    if ($children.Count -eq 1 -and $children[0].PSIsContainer) {
        Get-ChildItem -LiteralPath $children[0].FullName -Force | Move-Item -Destination $Destination -Force
        Remove-Item -LiteralPath $children[0].FullName -Recurse -Force
    }
    Set-Content -LiteralPath $marker -Value (Get-Date).ToUniversalTime().ToString('o') -Encoding ASCII
}

function Install-FinScopeHadoopConfiguration {
    $p = Get-FinScopePaths
    $rootUri = $p.Root.Replace('\','/')
    $source = Join-Path $p.Root 'infrastructure\hadoop'
    if (-not (Test-Path -LiteralPath $p.HadoopConf)) { New-Item -ItemType Directory -Path $p.HadoopConf -Force | Out-Null }
    Get-ChildItem -LiteralPath $source -Filter '*.xml' | ForEach-Object {
        $text = Get-Content -LiteralPath $_.FullName -Raw
        $text = $text.Replace('__FINSCOPE_ROOT__', $rootUri)
        Set-Content -LiteralPath (Join-Path $p.HadoopConf $_.Name) -Value $text -Encoding UTF8
    }
    Copy-Item -LiteralPath (Join-Path $source 'hadoop-env.cmd') -Destination (Join-Path $p.HadoopConf 'hadoop-env.cmd') -Force
    $sparkConf = Join-Path $p.Spark 'conf'
    if (-not (Test-Path -LiteralPath $sparkConf)) { New-Item -ItemType Directory -Path $sparkConf -Force | Out-Null }
    Copy-Item -LiteralPath (Join-Path $p.Root 'infrastructure\spark\spark-defaults.conf') -Destination (Join-Path $sparkConf 'spark-defaults.conf') -Force
}

function Initialize-FinScopeEnvironment {
    param([switch]$RequireTools)
    $p = Get-FinScopePaths
    if ($RequireTools -and (-not (Test-Path -LiteralPath (Join-Path $p.Jdk 'bin\java.exe')))) {
        throw 'FinScope tools are not installed. Run scripts/setup_local.ps1 first.'
    }
    $env:JAVA_HOME = $p.Jdk
    $env:HADOOP_HOME = $p.Hadoop
    $env:HADOOP_COMMON_HOME = $p.Hadoop
    $env:HADOOP_HDFS_HOME = $p.Hadoop
    $env:HADOOP_MAPRED_HOME = $p.Hadoop
    $env:HADOOP_YARN_HOME = $p.Hadoop
    $env:HADOOP_CONF_DIR = $p.HadoopConf
    $env:PIG_HOME = $p.Pig
    $env:SPARK_HOME = $p.Spark
    $env:SPARK_CONF_DIR = Join-Path $p.Spark 'conf'
    $env:HADOOP_OPTS = "$env:HADOOP_OPTS -Djava.net.preferIPv4Stack=true"
    $env:PYSPARK_PYTHON = 'python'
    $env:PYSPARK_DRIVER_PYTHON = 'python'
    $entries = @((Join-Path $p.Jdk 'bin'), (Join-Path $p.Hadoop 'bin'), (Join-Path $p.Hadoop 'sbin'), (Join-Path $p.Pig 'bin'), (Join-Path $p.Spark 'bin'))
    $env:PATH = (($entries + @($env:PATH)) -join ';')
    return $p
}

function Test-FinScopePort {
    param([string]$ComputerName='localhost', [int]$Port)
    try { return (Test-NetConnection -ComputerName $ComputerName -Port $Port -WarningAction SilentlyContinue).TcpTestSucceeded } catch { return $false }
}

function Write-FinScopeJson {
    param([object]$Value, [string]$Path)
    $parent = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    $Value | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $Path -Encoding UTF8
}
