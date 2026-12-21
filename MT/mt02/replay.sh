#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256 holdout.sha256
out=$(mktemp -d)
python measure.py "$out/results.csv"
python measure.py "$out/holdout.csv" --holdout
python check.py "$out/results.csv" "$out/holdout.csv"
cmp results.csv "$out/results.csv"
cmp holdout.csv "$out/holdout.csv"
