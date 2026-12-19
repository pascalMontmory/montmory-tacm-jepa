#!/usr/bin/env bash
set -euo pipefail
out=${1:?new model directory}
mkdir "$out"
root=https://huggingface.co/HuggingFaceTB/SmolLM2-135M/resolve/93efa2f097d58c2a74874c7e644dbc9b0cee75a2
while read -r hash file; do
  curl -fsSL --retry 2 "$root/$file" -o "$out/$file"
  printf '%s  %s\n' "$hash" "$out/$file" | sha256sum --check
done < model.sha256
