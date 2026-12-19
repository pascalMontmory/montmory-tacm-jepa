#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export work=$(mktemp -d)
export en="${1:?English corpus}" fr="${2:?French corpus}"
out=${3:?new output directory}
mkdir "$out"
seq 501 508 | xargs -P 4 -n1 bash -c 'python run.py "$1" "$en" "$fr" "$work/$1.audit" > "$work/$1.csv"' _
{ echo lang,seed,mode,targets,nll,selection,seconds; cat "$work"/*.csv; } > "$out/raw.csv"
{ echo lang,seed,batch,subset,random,match,oracle,duplicate; cat "$work"/*.audit; } > "$out/gradient.csv"
