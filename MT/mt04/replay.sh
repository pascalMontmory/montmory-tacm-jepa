#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
out=$(mktemp -d)
python measure.py "$out/results.csv"
python measure.py "$out/short.csv" --short
python check.py "$out/results.csv" "$out/short.csv"
python audit.py
cmp results.csv "$out/results.csv"
cmp short.csv "$out/short.csv"
