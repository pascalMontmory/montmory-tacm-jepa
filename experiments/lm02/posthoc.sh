#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
seq 201 208 | xargs -P 4 -n1 bash -c 'python posthoc.py "$1" "$en" "$fr" > "$work/$1.csv"' _
echo lang,seed,weight,grid_weight,plain,table,half,fit,grid
cat "$work"/*.csv
