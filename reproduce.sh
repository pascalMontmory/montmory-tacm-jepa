#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
python tests/check.py
python tests/sadl.py
if [[ ${1:-check} == full ]]; then
    python experiments/run.py | tee results/run.log
    python experiments/dynamics.py
    python experiments/paired.py | tee results/paired.log
    python experiments/analyze.py
    python experiments/early.py
    python experiments/budget.py | tee results/budget.log
    python tests/recompute.py
fi
python tests/independent.py
python tests/budget.py
python pallas/probe.py cpu
