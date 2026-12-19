#!/usr/bin/env bash
set -euo pipefail
lib=$(realpath "${1:?lean-verified-research/lean}")
tmp=$(mktemp -d)
mkdir "$tmp/PRNG"
trap 'rm -f "$tmp"/PRNG/*.olean "$tmp/Decoder.olean" "$tmp/edges.csv"; rmdir "$tmp/PRNG" "$tmp"' EXIT
export LEAN_PATH="$tmp"
for dir in "$lib"/.lake/packages/*/.lake/build/lib; do LEAN_PATH="$LEAN_PATH:$dir"; done
lean --version
git -C "$lib" rev-parse HEAD
for name in FiniteLaw FiniteKernel LawOperations; do
  file=PRNG/$name.lean
  (cd "$lib"; sha256sum "$file"; lean -DwarningAsError=true -o "$tmp/PRNG/$name.olean" "$file")
done
sha256sum Decoder.lean Extract.lean
lean -DwarningAsError=true -o "$tmp/Decoder.olean" Decoder.lean
lean -DwarningAsError=true Extract.lean > "$tmp/edges.csv"
cmp "$tmp/edges.csv" edges.csv
wc -l edges.csv
echo exit=0
