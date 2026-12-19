#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir "$2"
seq "$3" "$(($3+7))" | xargs -P 4 -I SEED python train.py "$1" "$2" SEED "$4"
python check.py "$2" "$3"
