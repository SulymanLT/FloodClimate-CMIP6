# Climate scenarios and road exposure near Lokoja

**Across 48 matched comparisons, overlap increased from historical to SSP1-2.6 to SSP5-8.5. These are variants of one climate model. Floodwater on the road surface was not observed.**

![Lokoja | Major roads intersecting positive GIRI cells, 100-year layer (km)](comparison.svg)

[Summary table](summary.csv) · [Check the calculations](check.py) · [Research portfolio](https://github.com/SulymanLT/flood-infrastructure-research)

The 100-year comparison uses a fixed 44.84 km major-road network. The 48 comparisons combine three return periods, four cutoffs and four network definitions. They share the same inputs and do not constitute independent model runs.

**Verification scope.** All nine newly retrieved GIRI layers matched their reference SHA-256 values. The archived 144-row sensitivity export passed length, percentage and scenario-order checks. A fresh historical road download stopped before completion, so this release uses the existing road intersections. [Data credits and replay history](RELEASE_NOTICE.md) · [Sensitivity protocol](Robustness_Protocol.md)

## Check the result

Run `python check.py` with Python 3.10 or later to check the summary checksum and table structure and redraw the figure without network access. After the full workflow below, run the following from the repository root to compare your new results with those aggregates.

```sh
python check.py GIRI_Lokoja_Road_Robustness.csv
```

## Methods and reproduction

A spatial overlay of one fixed historical OSM road snapshot and GIRI terrain
inundation output (1-in-100-year products). This is separate from WRI Aqueduct
CMIP5 maps and the ISIMIP3b WaterGAP discharge pilot. The two GIRI future
layers are generated with a single GCM, IPSL-CM6A-LR, for SSP1-2.6 and SSP5-8.5.
The older layer aliases contain `rcp`; those aliases are not a CMIP5 label.

The primary product check is whether a raster value is positive. Zero is
declared NoData by the downloaded TIFFs, so we report **positive-product
support**, not dry / flood truth or a depth threshold. GIRI maps are
terrain-grid return-level products rather than simultaneous flood events.
The conditioned hydroclimate data windows and native depth units are not
reinterpreted in this code. This is not a road-deck depth, closure, building,
accessibility, or event calibration product.

For retrieval and reconstruction from open endpoints, run `bash replay_giri.sh`
in an empty local output path containing these scripts. The OSM input (~453 MB)
comes from Geofabrik's 2023-01-01 snapshot; comparison uses the same fixed
geometry and clips to a predeclared box. The output gives total selected-road
length, product-positive overlap, joint/unique positive cells, and a sensitivity
excluding tagged bridges and tunnels (not a road-height correction).

Sources: [GIRI technical background](https://giri.unepgrid.ch/sites/default/files/2023-09/CIMA_GIRI_Flood_BGpaper.pdf);
[GIRI GeoServer](https://giri.unepgrid.ch/geoserver/web/);
[Geofabrik Nigeria](https://download.geofabrik.de/africa/nigeria.html);
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
No provider data or map tiles are committed. Verify rights before any redistribution.

### Verified fixed-area result
362.27 km of selected, unioned road lines: 76.02 km overlaps positive native
pixels at baseline, 187.01 km in SSP1-2.6 and 229.80 km in SSP5-8.5. These
are product-positive exposures, not road-depth estimates. Excluding tagged
bridges and tunnels changes the lengths to 75.76, 186.74 and 229.53 km.
The separation between scenario products persists; no operational inference
is justified. The approximate independent midpoint raster lookup differed
from exact polygon intersections by at most 0.011 km.

### Integrated return-period sensitivity
The 25/100/500-year comparison keeps the 362.27 km road network fixed.
Run `bash replay_return_periods.sh` in a clean clone to retrieve and check all
nine rasters and rerun the complete screen. For an offline replay with locally
cached inputs pass two absolute paths: the original RP100 data directory (with
the derived road GeoJSON), and the return-period directory containing
`25/`, `500/`, and `capabilities.xml`. Raster and road hashes are checked.
The provider's live catalogue may change unrelated metadata; its hash is
recorded rather than frozen, so exact byte comparison requires the same
catalogue response. No raw inputs or generated outputs are included.
See the return-period readout for the controlled comparison and limitations.

### Independent public WCS acquisition
Run `bash fetch_wcs.sh NEW_out` to download all nine provider raster subsets without the historical road extract. The script reports the bytes fetched now; check the GeoTIFFs and their hashes before analysis. This is not the exact-replay entry point. Exact replay separately needs the frozen road file, the old capabilities response and all raster hashes to agree. These are GIRI road-hazard exposure scenarios, not a CMIP6 ensemble experiment.

### Historical road archive continuity
The fixed geometry uses Geofabrik's archived Nigeria extract named
`nigeria-230101.osm.pbf` (file last modified 2023-01-02 UTC, not an independently
verified event-day road record). Its canonical path includes the `nigeria/`
directory. The replay downloads checked byte ranges and fails if the provider
response identity, length or final SHA-256 does not match the pinned archive.
The public source is not committed or redistributed. OpenStreetMap data is
attributed to its contributors and made available under ODbL 1.0; separate
provider terms may govern other inputs.

## Run the complete analysis
Install the pinned Python requirements and GDAL 3.10.3 with its OSM driver. Run
`bash reproduce.sh` from a fresh clone. This invokes the documented public-source replay
first (including approximately 453 MB of Nigeria OSM data), then generates a 144-row
class-and-cutoff sensitivity CSV and a six-panel PNG. Use the full online path in a fresh
clone because its road extraction deliberately refuses to overwrite cached output.
If exact source files are already available, provide the absolute paths to the base
road/RP100 directory and the outer RP25/RP500 directory as two separate arguments.
The original analysis and independent sensitivity check the input hashes against the same
manifest. See [robustness protocol](Robustness_Protocol.md). No OSM data or GIRI raster
is packaged here. The provider downloads can change; exact-hash failures are not silently
ignored. Treat product overlap as exposure screening, not observed depth or road closure.

## Attribution

Sulyman Lukman Oluwatoyin · Department of Railway Engineering, University of Abuja · [ORCID](https://orcid.org/0009-0009-7205-2823)

Research pilot, December 2026. Cite the repository URL and commit used. Original code is shared for inspection with no additional reuse license granted. Source providers retain their rights. The summary contains aggregate research results only.
