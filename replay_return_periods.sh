#!/usr/bin/env bash
# Usage: bash replay_return_periods.sh [road-and-RP100-dir] [RP25-RP500-dir]
# With both arguments, replays frozen inputs offline. Otherwise fetches sources.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if (( $# == 0 )); then
  base=data
  rp=return_period
  bash replay_giri.sh
  for t in 25 500; do
    mkdir -p "$rp/$t"
    for c in pc rcp26 rcp85; do
      curl -fLsS --retry 2 --max-time 180 "https://giri.unepgrid.ch/geoserver/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=unepgrid__global_${c}_h${t}glob&subset=Long(6.72,6.82)&subset=Lat(7.72,7.82)&format=image/tiff" -o "$rp/$t/$c.tif"
    done
  done
  curl -fLsS --retry 2 --max-time 180 'https://giri.unepgrid.ch/geoserver/wms?service=WMS&request=GetCapabilities' -o "$rp/capabilities.xml"
else
  test "$#" -eq 2
  base="$1"
  rp="$2"
fi
repo="$PWD"
(cd "$base"; sha256sum -c "$repo/RETURN_BASE_SHA256.txt")
(cd "$rp"; sha256sum -c "$repo/RETURN_OUTER_SHA256.txt")
python GIRI_Lokoja_Road_Screen.py "$base" "$base/roads_230101.geojson" > GIRI_Lokoja_Road_Screen_Receipt.json
python Check_GIRI_Midpoint.py "$base" GIRI_Lokoja_Road_Screen_Receipt.json > GIRI_Lokoja_Independent_Midpoint_Check.json
python Plot_GIRI_Lokoja_Road_Screen.py "$base" "$base/roads_230101.geojson" GIRI_Lokoja_Road_Screen_Receipt.json GIRI_Lokoja_Road_Hazard_Screen
python GIRI_Lokoja_Return_Period_Check.py "$rp" "$base" GIRI_Lokoja_Road_Screen.py > GIRI_Lokoja_Return_Period_Receipt.json
python Plot_GIRI_Lokoja_Return_Period.py GIRI_Lokoja_Return_Period_Receipt.json GIRI_Lokoja_Return_Period_Figure.pdf
