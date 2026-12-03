#!/bin/sh
# all unbordered words starting with 1 of length RMIN..RMAX, ring widths NMIN..NMAX
cd "$(dirname "$0")"
for B in $(../../.venv/bin/python -c "
import itertools,sys
for r in range($1,$2+1):
    for B in itertools.product('01',repeat=r):
        B=''.join(B)
        if B[0]=='1' and all(B[:k]!=B[r-k:] for k in range(1,r)): print(B)
"); do ./coven $B $3 $4; done
