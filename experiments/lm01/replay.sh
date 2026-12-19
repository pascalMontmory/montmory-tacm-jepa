#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
work=$(mktemp -d)
export work
export corpus="${1:?path to Tiny Shakespeare}"
seq 101 108 | xargs -P 4 -n 1 bash -c 'python run.py "$corpus" "$1" > "$work/$1.csv"' _
echo seed,mode,nll,seconds,batches_plus2
cat "$work"/*.csv
