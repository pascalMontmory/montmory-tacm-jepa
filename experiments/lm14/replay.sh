#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python measure.py "$@" map
python schedule.py "$3"
python measure.py "$@" gradients
python check.py "$3"
