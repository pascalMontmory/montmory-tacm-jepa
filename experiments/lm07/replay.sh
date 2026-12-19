#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python run.py "$@"
python check.py "${6:?new output directory}" --write
python tail.py "$@"
python tail_check.py "$6"
