#!/usr/bin/env bash
set -euo pipefail
root=${1:?books directory}
out=${2:?new results directory}
mkdir "$out"
pids=()
for id in 1342 13846 13951 1661; do
    args=()
    if [ -n "${3:-}" ]; then args+=("$3/$id.csv"); fi
    python bench.py "$root" "$id" "$out/$id.csv" "${args[@]}" &
    pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
exit "$failed"
