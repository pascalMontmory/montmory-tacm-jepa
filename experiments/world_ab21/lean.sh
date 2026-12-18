set -eu
cd "$(dirname "$0")"
dir="$PWD"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/Alignment.olean" "$tmp/check.log"; rmdir "$tmp"' EXIT
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}"
 lake env lean --root="$dir" -o "$tmp/Alignment.olean" "$dir/Alignment.lean") > "$tmp/check.log"
test -s "$tmp/Alignment.olean"
diff -u lean.log "$tmp/check.log"
