#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
cat ../2026-12-18-sans-remise/Count.lean Lower.inc | cmp - Combined.lean
file="$PWD/Combined.lean"
(cd "${MATHLIB_DIR:?Set MATHLIB_DIR to the built mathlib project}" && lake env lean "$file") | diff -u lean.log -
python3 blocks.py | diff -u blocks.txt -
