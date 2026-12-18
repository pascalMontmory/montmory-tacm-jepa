set -euo pipefail
cd "$(dirname "$0")"
python3 check.py | diff -u check.log -
tmp=$(mktemp -d)
trap 'rm -f "$tmp/Near.lean"; rmdir "$tmp"' EXIT
cat ../2026-12-18-tickets/Tickets.lean Near.inc > "$tmp/Near.lean"
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}" && lake env lean "$tmp/Near.lean") | diff -u lean.log -
test "$(grep -c 'depends on axioms' lean.log)" = 18
awk -F'[][]' 'NF != 3 || $2 !~ /^propext, (Classical.choice, Quot.sound|Quot.sound, Classical.choice)$/ {exit 1}' lean.log
