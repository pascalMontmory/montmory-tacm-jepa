#!/usr/bin/env bash
# Run from this directory. The output folder must be new.
set -euo pipefail
sha256sum -c protocol.sha256
python test_lm25.py
python run.py "${1:?model folder}" "${2:?new output directory}"
python check.py "$2" --write
cmp results/predictions.csv "$2/predictions.csv"
