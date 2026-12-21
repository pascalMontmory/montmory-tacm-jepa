#!/usr/bin/env bash
set -euo pipefail
out=${1:?new book folder}
mkdir "$out"
curl -fsSL --retry 2 https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt -o "$out/tacm-lm01.txt"
for spec in 17489:lm02-fr 11:lm06-alice 800:lm06-verne; do
    id=${spec%:*}
    curl -fsSL --retry 2 "https://www.gutenberg.org/cache/epub/$id/pg$id.txt" -o "$out/${spec#*:}.txt"
done
manifest=$(realpath extra.sha256)
(cd "$out" && sha256sum -c "$manifest")
