#!/usr/bin/env bash
set -euo pipefail
lib=$(realpath "${1:?lean-verified-research/lean}")
tmp=$(mktemp -d)
mkdir "$tmp/PRNG"
trap 'rm -f "$tmp"/PRNG/*.olean; rmdir "$tmp/PRNG" "$tmp"' EXIT
export LEAN_PATH="$tmp"
for dir in "$lib"/.lake/packages/*/.lake/build/lib; do LEAN_PATH="$LEAN_PATH:$dir"; done
lean --version
git -C "$lib" rev-parse HEAD
for name in FiniteLaw FiniteKernel LawOperations CertifiedControl PredictableControl Allocation FiniteProbability FiniteSupport Counter FiniteDynamics Entropy; do
  file=PRNG/$name.lean
  (cd "$lib"; sha256sum "$file"; lean -DwarningAsError=true -o "$tmp/PRNG/$name.olean" "$file")
done
sha256sum Training.lean
lean -DwarningAsError=true Training.lean
echo exit=0
