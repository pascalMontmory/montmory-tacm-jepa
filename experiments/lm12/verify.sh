#!/usr/bin/env bash
set -euo pipefail
lib=$(realpath "${1:?lean-verified-research/lean}")
tmp=$(mktemp -d)
mkdir "$tmp/PRNG"
trap 'rm -f "$tmp"/PRNG/*.olean "$tmp/Decoder.olean" "$tmp/Screen.olean"; rmdir "$tmp/PRNG" "$tmp"' EXIT
export LEAN_PATH="$tmp"
for dir in "$lib"/.lake/packages/*/.lake/build/lib; do LEAN_PATH="$LEAN_PATH:$dir"; done
lean --version
git -C "$lib" rev-parse HEAD
for name in FiniteLaw FiniteKernel LawOperations; do
  file=PRNG/$name.lean
  (cd "$lib"; sha256sum "$file"; lean -DwarningAsError=true -o "$tmp/PRNG/$name.olean" "$file")
done
(cd ../lm10; sha256sum ./Decoder.lean; lean -DwarningAsError=true -o "$tmp/Decoder.olean" Decoder.lean)
(cd ../lm11; sha256sum ./Screen.lean; lean -DwarningAsError=true -o "$tmp/Screen.olean" Screen.lean)
sha256sum Residual.lean
lean -DwarningAsError=true Residual.lean
echo exit=0
