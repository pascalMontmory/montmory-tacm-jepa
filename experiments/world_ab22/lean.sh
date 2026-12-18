set -eu
cd "$(dirname "$0")"
dir="$PWD"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/Budget.olean" "$tmp/check.log"; rmdir "$tmp"' EXIT
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}"
 lake env lean --root="$dir" -o "$tmp/Budget.olean" "$dir/Budget.lean") > "$tmp/check.log"
test -s "$tmp/Budget.olean"
diff -u lean.log "$tmp/check.log"
