#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir "$2"
for start in 801 901; do
  offset=196608
  if [[ $start == 901 ]]; then offset=-196608; fi
  seq "$start" "$((start+7))" | xargs -P 4 -I SEED python cpu.py "$1" "$2" SEED "$offset"
done
python check.py "$2"
