#!/usr/bin/env bash
set -euo pipefail
root=${1:?book folder}
out=${2:?new output directory}
mkdir "$out"
pids=()
for id in 1342 13846 13951 1661; do
    python hierarchy.py "$root" "$id" "$out" &
    pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
exit "$failed"
