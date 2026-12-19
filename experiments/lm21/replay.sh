#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
mkdir "$3"
for start in 301 401; do
  shift_bytes=0
  if [[ $start == 401 ]]; then shift_bytes=-65536; fi
  seq "$start" "$((start+7))" | xargs -P 4 -I SEED python paired.py "$1" "$3" SEED "$shift_bytes"
done
python large.py "$1" "$2" "$3"
seq 501 508 | xargs -P 4 -I SEED python paired.py "$1" "$3" SEED 65536 1024
python check.py "$3"
