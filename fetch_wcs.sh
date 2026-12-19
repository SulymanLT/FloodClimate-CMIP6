#!/usr/bin/env bash
set -euo pipefail
test "$#" = 1 || { echo "Usage: bash fetch_wcs.sh NEW_OUTPUT_DIRECTORY" >&2; exit 2; }
mkdir "$1"
cd "$1"
for period in 25 100 500; do
 mkdir "$period"
 for scenario in pc rcp26 rcp85; do
   curl -fsSL --retry 2 --max-time 180 "https://giri.unepgrid.ch/geoserver/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=unepgrid__global_${scenario}_h${period}glob&subset=Long(6.72,6.82)&subset=Lat(7.72,7.82)&format=image/tiff" -o "$period/$scenario.tif"
 done
done
sha256sum */*.tif > WCS_SHA256SUMS.txt
