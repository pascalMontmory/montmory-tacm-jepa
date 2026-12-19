#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
seq 501 508 | xargs -P 4 -n1 bash -c 'python optimum.py "$1" "$en" "$fr" > "$work/$1.csv"' _
python -c 'from optimum import EDGES; print("lang,seed,batch,"+",".join(f"d{u}_{v}" for u,v in EDGES))'
cat "$work"/*.csv
