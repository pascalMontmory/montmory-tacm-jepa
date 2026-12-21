#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
python test_model.py
out=$(mktemp -d)
bash campaign.sh "${1:?MT-06 book folder}" "${2:?extra texts folder}" "$out/replay"
python check.py "$out/replay"
for file in results/*.csv; do
    cmp "$file" "$out/replay/${file##*/}"
done
