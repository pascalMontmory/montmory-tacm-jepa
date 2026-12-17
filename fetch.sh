#!/usr/bin/env bash
set -eu
base=${TJ_SRC:-.external}
mkdir -p "$base"
fetch_source() {
  path="$base/${1##*/}"
  if [ ! -e "$path" ]; then
    git init -q "$path"
    git -C "$path" fetch -q --depth=1 "https://github.com/$1.git" "$2"
    git -C "$path" checkout -q --detach FETCH_HEAD
  fi
  test "$(git -C "$path" rev-parse HEAD)" = "$2"
  git -C "$path" diff --quiet HEAD
}
fetch_source pascalMontmory/montmory-prng-research fa3ab8758d651792570ddc20f3f9a927679e343f
fetch_source galilai-group/lejepa c293d291ca87cd4fddee9d3fffe4e914c7272052
fetch_source zju3dv/SADL dc19e23622091251d84ce31cf69b6f8c9e5c493c
