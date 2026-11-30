#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p "$FINSCOPE_ROOT/data/game"
curl -fL --retry 4 --max-time 180 -sS 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500' -o "$FINSCOPE_ROOT/data/game/sp500_fred.csv"
curl -fL --retry 4 --max-time 180 -sS 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS' -o "$FINSCOPE_ROOT/data/game/vix_fred.csv"
curl -fL --retry 4 --max-time 180 -sS 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF' -o "$FINSCOPE_ROOT/data/game/fed_funds_fred.csv"
for series in NASDAQCOM DGS10 DCOILWTICO; do
  curl -fL --retry 4 --max-time 180 -sS "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$series" -o "$FINSCOPE_ROOT/data/game/$series.csv"
done
python3 "$FINSCOPE_ROOT/scripts/build_game_cases.py"
echo '[data] FRED sources downloaded and Night Market cases built'
