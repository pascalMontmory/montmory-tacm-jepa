#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
out=$(mktemp -d)
python measure.py "$out/results.csv"
python measure.py "$out/extra.csv" --extra
python check.py "$out/results.csv" "$out/extra.csv"
cmp results.csv "$out/results.csv"
cmp extra.csv "$out/extra.csv"
