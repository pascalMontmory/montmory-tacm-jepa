#!/usr/bin/env bash
set -euo pipefail
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python measure.py "$@" calibrate
python measure.py "$@" test
python check.py "$3"
python fine.py "$@"
python curve.py "$3" --local
