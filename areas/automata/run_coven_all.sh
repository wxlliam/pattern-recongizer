#!/bin/sh
# all binary words starting with 1 of length RMIN..RMAX (bordered or not), ring widths NMIN..NMAX
cd "$(dirname "$0")"
for B in $(../../.venv/bin/python -c "
import itertools
for r in range($1,$2+1):
    for B in itertools.product('01',repeat=r):
        B=''.join(B)
        if B[0]=='1': print(B)
"); do ./coven $B $3 $4; done
