#!/bin/sh
# extension of the ring census: widths NMIN..NMAX for the 88 inequivalent rules
cd "$(dirname "$0")"
for n in $(seq $1 $2); do
for r in $(../../.venv/bin/python -c "from common import REPS88; print(*REPS88)"); do ./ring $r $n $n; done >> data/ring_ext.txt
done
