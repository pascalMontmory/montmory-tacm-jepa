#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
out=${3:?new output directory}
mkdir "$out"
seq 301 308 | xargs -P 4 -n1 bash -c 'python run.py "$1" "$en" "$fr" > "$work/$1.csv" 2> "$work/$1.log" || { cat "$work/$1.log" >&2; exit 1; }' _
{ echo lang,seed,mode,nll,setup,seconds; cat "$work"/*.csv; } > "$out/raw.csv"
{ echo lang,seed,step,iid,position,rarity; cat "$work"/*.log; } > "$out/noise.csv"
