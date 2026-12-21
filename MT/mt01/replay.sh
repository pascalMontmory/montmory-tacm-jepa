#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256 holdout.sha256
out=$(mktemp -d)
python run.py "$out/results.csv"
python discrete.py "$out/discrete.csv"
python discrete.py "$out/holdout.csv" --holdout
python check.py "$out/results.csv"
for name in results discrete holdout; do
    cmp "$out/$name.csv" "$name.csv"
done
