#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256 frozen.sha256
out=$(mktemp -d)
python measure.py "$out/results.csv"
python check.py "$out/results.csv"
python audit.py "$out/results.csv"
cmp results.csv "$out/results.csv"
