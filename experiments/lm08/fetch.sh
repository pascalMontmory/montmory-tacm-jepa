#!/usr/bin/env bash
set -euo pipefail
out=${1:?new book folder}
mkdir "$out"
while read -r hash file; do
  id=${file%.txt}
  curl -fsSL --retry 2 "https://www.gutenberg.org/cache/epub/$id/pg$id.txt" -o "$out/$file"
  printf '%s  %s\n' "$hash" "$out/$file" | sha256sum --check
done < books.sha256
