#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python measure.py "$1" "$2" "$3"
python adjacent.py "$1" "$2" "$4"
python selective.py "$3" "$4" --check
