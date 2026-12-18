set -euo pipefail
cd "$(dirname "$0")"
python3 check.py | diff -u check.log -
tmp=$(mktemp -d)
trap 'rm -f "$tmp/Collision.lean"; rmdir "$tmp"' EXIT
cat ../2026-12-18-tickets/Tickets.lean Collision.inc > "$tmp/Collision.lean"
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}" && lake env lean "$tmp/Collision.lean") | diff -u lean.log -
test "$(grep -c 'depends on axioms' lean.log)" = 14
! grep -q sorryAx lean.log
