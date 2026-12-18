set -eu
cd "$(dirname "$0")"
tmp=$(mktemp --suffix=.lean)
trap 'rm -f "$tmp"' EXIT
cat ../2026-12-18-tickets/Tickets.lean ../2026-12-18-proximite/Near.inc Match.inc > "$tmp"
(cd "${LEAN_PROJECT:?Set LEAN_PROJECT to your built Lake project}" && lake env lean "$tmp")
