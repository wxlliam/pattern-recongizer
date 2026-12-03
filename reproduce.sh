#!/usr/bin/env bash
# One command to rerun everything behind the paper:
#   calibration tests -> primary evidence -> independent evidence (Go) -> comparison -> figures and paper -> checks
# No network access is needed.
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python
if [ ! -x "$PY" ]; then
  uv venv .venv -q && uv pip install -q -p .venv/bin/python -r requirements.txt
fi
echo "== calibration suite =="
$PY -m pytest tests -q
echo "== primary evidence (Python) =="
for f in verify/claim_*.py verify/graveyard.py; do
  [ -e "$f" ] || continue
  echo "-- $f"; $PY "$f"
done
echo "== independent evidence (Go, no shared code) =="
for d in independent/claim_*/ independent/graveyard/; do
  [ -d "$d" ] || continue
  n=$(basename "$d"); echo "-- $d"
  (cd "$d" && go run . > "../../evidence/${n}.independent.json")
done
echo "== comparison =="
$PY verify/compare.py
echo "== paper =="
$PY paper/build.py
echo "== done-when checks =="
$PY -m hunter validate
