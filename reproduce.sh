#!/usr/bin/env bash
set -euo pipefail
if (( $# != 0 && $# != 2 )); then
  echo 'Usage: bash reproduce.sh [ABSOLUTE_ROADS_AND_RP100_DIR ABSOLUTE_RP25_AND_RP500_DIR]' >&2
  exit 2
fi
cd "$(dirname "${BASH_SOURCE[0]}")"
bash replay_return_periods.sh "$@"
if (( $# == 2 )); then
  extra=(--base "$1" --outer "$2")
else
  extra=()
fi
python road_robustness.py . GIRI_Lokoja_Road_Robustness.csv "${extra[@]}"
python plot_robustness.py GIRI_Lokoja_Road_Robustness.csv GIRI_Lokoja_Road_Robustness.png
