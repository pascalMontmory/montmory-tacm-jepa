#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir "$2"
for start in 601 701; do
  offset=131072
  if [[ $start == 701 ]]; then offset=-131072; fi
  seq "$start" "$((start+7))" | xargs -P 4 -I SEED python run.py "$1" "$2" SEED "$offset"
done
HF_HUB_OFFLINE=1 python transfer.py "$1" "$3" "$2"
python check.py "$2"
