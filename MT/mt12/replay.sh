#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
python test_model.py
out=$(mktemp -d)
bash campaign.sh "${1:?MT-06 books}" "${2:?additional texts}" "$out/replay"
python compact.py "$1" "$2" "$out/replay/compact.csv"
for file in results/*.csv; do
    cmp "$file" "$out/replay/${file##*/}"
done
python check.py "$out/replay"
