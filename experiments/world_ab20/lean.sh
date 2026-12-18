set -eu
cd "$(dirname "$0")"
dir="$PWD"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/Transfer.olean" "$tmp/check.log"; rmdir "$tmp"' EXIT
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}"
 lake env lean --root="$dir" -o "$tmp/Transfer.olean" "$dir/Transfer.lean") > "$tmp/check.log"
test -s "$tmp/Transfer.olean"
diff -u lean.log "$tmp/check.log"
