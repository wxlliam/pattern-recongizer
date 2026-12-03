#!/bin/sh
# ring census for the 88 inequivalent elementary rules, widths 3..NMAX
cd "$(dirname "$0")"
NMAX=${1:-22}
for r in $(../../.venv/bin/python -c "from common import REPS88; print(*REPS88)"); do ./ring $r 3 $NMAX; done > data/ring_$NMAX.txt
