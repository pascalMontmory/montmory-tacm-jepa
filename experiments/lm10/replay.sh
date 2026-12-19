#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python bench.py "$@"
python mass.py "$1" "$2" "$3/mass.csv"
python check.py "$3"
