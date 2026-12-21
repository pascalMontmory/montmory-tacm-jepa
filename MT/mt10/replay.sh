#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
python test_model.py
out=$(mktemp -d)
bash campaign.sh "${1:?absolute path to books}" "$out/replay"
python ablation.py "$1" "$out/replay/ablation.csv"
python confirm.py "${2:?absolute path to additional books}" "$out/replay/confirmation.csv"
python check.py "$out/replay"
for file in results/*.csv; do
    cmp "$file" "$out/replay/${file##*/}"
done
