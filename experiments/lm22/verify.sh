#!/usr/bin/env bash
set -euo pipefail
lib=$(realpath "${1:?lean-verified-research/lean}")
tmp=$(mktemp -d)
mkdir "$tmp/PRNG"
trap 'rm -f "$tmp"/PRNG/*.olean "$tmp/Matrix.olean"; rmdir "$tmp/PRNG" "$tmp"' EXIT
export LEAN_PATH="$tmp"
for dir in "$lib"/.lake/packages/*/.lake/build/lib; do LEAN_PATH="$LEAN_PATH:$dir"; done
lean --version
git -C "$lib" rev-parse HEAD
for name in FiniteLaw FiniteKernel LawOperations CertifiedControl PredictableControl; do
  file=PRNG/$name.lean
  (cd "$lib"; sha256sum "$file"; lean -DwarningAsError=true -o "$tmp/PRNG/$name.olean" "$file")
done
(cd ../lm21; sha256sum ./Matrix.lean; lean -DwarningAsError=true -o "$tmp/Matrix.olean" Matrix.lean)
sha256sum Schedule.lean
lean -DwarningAsError=true Schedule.lean
echo exit=0
