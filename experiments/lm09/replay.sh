#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir "$3"
python bench.py "$1" "$2" "$3/steps.csv"
python bench.py "$1" "$2" "$3/reverse.csv"
python gradients.py "$1" "$2" "$3/gradients.csv"
python check.py "$3"
