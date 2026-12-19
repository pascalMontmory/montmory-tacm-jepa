#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
seq 201 208 | xargs -P 4 -n1 bash -c 'python run.py "$1" "$en" "$fr" > "$work/$1.csv"' _
echo lang,seed,mode,vocab,tokens,raw_weight,nll,accuracy,table_nll,setup,seconds
cat "$work"/*.csv
