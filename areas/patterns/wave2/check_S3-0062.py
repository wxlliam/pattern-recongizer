"""Check for S3-0062 (survivor): Permutations avoiding the vincular pattern 3-21 (an entry, later two adjacent smaller entries in decreasing order) and the classical pattern 3421 are counted by the binomial transform of the Catalan numbers; those among them with no fixed point are counted by an OEIS sequence defined only as diagonal sums of a Riordan array.
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0062.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
sys.path.insert(0, str(ROOT))
from hunter.prior_art import oeis
d = run(["13 0 3-21 3-4-2-1"])
der = d["3-21,3-4-2-1|der"]; o = oeis.terms("A190737")
print("derangements:", der); print("A190737:     ", o[:len(der) - 1])
ok = der[1:] == o[:len(der) - 1]
import itertools
for n in range(2, 8):
    c = sum(1 for w in brute_class(n, ["3-21", "3-4-2-1"]) if all(w[i] != i for i in range(n)))
    ok &= c == der[n - 1]
print("PASS" if ok else "FAIL")
