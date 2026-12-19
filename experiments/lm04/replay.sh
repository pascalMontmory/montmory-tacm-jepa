#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
seq 401 408 | xargs -P 4 -n1 bash -c 'python run.py "$1" "$en" "$fr" > "$work/$1.csv"' _
echo lang,seed,mode,targets,nll,seconds,sort,pilot,n1,n2,n3,n4,v1,v2,v3,v4
cat "$work"/*.csv
