#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python run.py "$@"
python controls.py "$@"
python check.py "$3" --write
python check_controls.py "$3"
