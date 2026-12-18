set -euo pipefail
cd "$(dirname "$0")"
python=python3
{ "$python" adversary.py; "$python" check.py; } | diff -u check.log -
bash build.sh | diff -u lean.log -
test "$(grep -c 'depends on axioms' lean.log)" = 22
awk -F'[][]' 'NF != 3 || $2 !~ /^propext, (Classical.choice, Quot.sound|Quot.sound, Classical.choice)$/ {exit 1}' lean.log
