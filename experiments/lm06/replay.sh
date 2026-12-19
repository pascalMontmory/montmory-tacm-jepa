#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
out=${3:?new output directory}
mkdir "$out"
seq 601 608 | xargs -P 4 -n1 bash -c 'python run.py "$1" "$en" "$fr" "$work/$1.weights" > "$work/$1.csv"' _
{ echo lang,seed,mode,setup,seconds,nll,first,n0,s0,n1,s1,n2,s2; cat "$work"/*.csv; } > "$out/raw.csv"
{ echo lang,seed,mode,group,weight,n,loss; cat "$work"/*.weights; } > "$out/weights.csv"
