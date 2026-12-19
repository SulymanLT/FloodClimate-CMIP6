#!/usr/bin/env bash
# Python dependencies: numpy 2.3.5, rasterio 1.5.2, pyproj 3.8.0,
# shapely 2.2.0, matplotlib 3.10.8; GDAL ogr2ogr CLI with OSM driver.
set -euo pipefail
mkdir -p data
for c in pc rcp26 rcp85; do
 curl --fail --silent --show-error --location --max-time 180 "https://giri.unepgrid.ch/geoserver/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=unepgrid__global_${c}_h100glob&subset=Long(6.72,6.82)&subset=Lat(7.72,7.82)&format=image/tiff" -o "data/$c.tif"
done
python fetch_osm_snapshot.py data/nigeria_230101.osm.pbf
test "$(stat -c %s data/nigeria_230101.osm.pbf)" -eq 453129287
sha256sum -c SOURCE_SHA256.txt
test ! -e data/roads_230101.geojson
ogr2ogr -f GeoJSON -spat 6.721 7.721 6.819 7.819 -where 'highway IS NOT NULL' data/roads_230101.geojson data/nigeria_230101.osm.pbf lines
python GIRI_Lokoja_Road_Screen.py data data/roads_230101.geojson > GIRI_Lokoja_Road_Screen_Receipt.json
python Check_GIRI_Midpoint.py data GIRI_Lokoja_Road_Screen_Receipt.json > GIRI_Lokoja_Independent_Midpoint_Check.json
python Plot_GIRI_Lokoja_Road_Screen.py data data/roads_230101.geojson GIRI_Lokoja_Road_Screen_Receipt.json GIRI_Lokoja_Road_Hazard_Screen
