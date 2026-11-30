$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$game = Join-Path $root 'data\game'
New-Item -ItemType Directory -Force -Path $game | Out-Null
$feeds = @{
    'sp500_fred.csv' = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500'
    'vix_fred.csv' = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS'
    'fed_funds_fred.csv' = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF'
}
foreach ($name in $feeds.Keys) {
    Invoke-WebRequest -UseBasicParsing -Uri $feeds[$name] -OutFile (Join-Path $game $name)
}
python (Join-Path $root 'scripts\build_game_cases.py')
Write-Output 'Downloaded FRED data and built the Night Market case file.'
