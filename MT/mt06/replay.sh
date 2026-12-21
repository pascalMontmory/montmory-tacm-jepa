#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
python test_model.py
out=$(mktemp -d)
python measure.py "${1:?book folder}" "$out/results"
python audit.py "$1" "$out/results/matched.csv"
python check.py "$out/results"
for name in validation test blocks matched; do
    cmp "results/$name.csv" "$out/results/$name.csv"
done
