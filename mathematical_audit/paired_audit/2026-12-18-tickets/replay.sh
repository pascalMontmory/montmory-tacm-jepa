set -euo pipefail
cd "$(dirname "$0")"
cat ../2026-12-18-blocs/Combined.lean Tickets.inc | cmp - Tickets.lean
python3 test.py | diff -u test.log -
file="$PWD/Tickets.lean"
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}" && lake env lean "$file") | diff -u lean.log -
test "$(grep -c 'depends on axioms' lean.log)" = 11
! grep -q sorryAx lean.log
