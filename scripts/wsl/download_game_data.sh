#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p "$FINSCOPE_ROOT/data/game"
fetch() { # fetch <FRED series> <local file>
  curl -fL --retry 4 --max-time 180 -sS "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$1" -o "$FINSCOPE_ROOT/data/game/$2"
}
# Legacy file names kept for the original three series.
fetch SP500 sp500_fred.csv
fetch VIXCLS vix_fred.csv
fetch DFF fed_funds_fred.csv
# Equity indexes, rates, commodities, currencies, crypto and macro releases.
for series in NASDAQCOM NIKKEI225 DGS10 T10Y2Y DCOILWTICO DEXUSUK DEXJPUS DEXSZUS DEXTHUS CBBTCUSD CPIAUCSL UNRATE; do
  fetch "$series" "$series.csv"
done
python3 "$FINSCOPE_ROOT/scripts/build_game_cases.py"
echo '[data] FRED sources downloaded and Night Market cases built'
