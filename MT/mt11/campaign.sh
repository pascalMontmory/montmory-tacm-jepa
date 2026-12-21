#!/usr/bin/env bash
set -euo pipefail
out=${3:?new output directory}
mkdir "$out"
pids=()
for i in 0 1 2 3; do
    python mixture.py "$1" "$2" "$out" "$i" "$((7-i))" &
    pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
exit "$failed"
