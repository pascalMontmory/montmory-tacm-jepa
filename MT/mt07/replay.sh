#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
python test_model.py
out=$(mktemp -d)
bash campaign.sh "${1:?absolute path to books}" "$out/replay" results
python check.py results "$out/replay"
