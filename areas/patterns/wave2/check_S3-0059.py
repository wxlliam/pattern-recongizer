"""Check for S3-0059 (survivor): Take the permutations in which no two neighbouring entries are followed later by something smaller than both (there are as many of them as self-inverse permutations). Counted over all of them, the number of 2-cycles is exactly half the number of permutations: on average half a 2-cycle each, the same as for a uniformly random permutation.
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0059.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
import re
exe = HERE / "invclass"
if not exe.exists(): subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "invclass.c")], check=True)
out = subprocess.run([str(exe), "15"], capture_output=True, text=True, check=True).stdout
I = [1, 1]
for n in range(2, 20): I.append(I[-1] + (n - 1) * I[-2])
ok = True
for line in out.splitlines():
    m = re.match(r"n=(\d+) all=(\d+) .* clen=([\d,]+)", line); n = int(m[1]); cl = [int(x) for x in m[3].split(",")]
    print(n, "size", m[2], "total 2-cycles", cl[1] if n > 1 else 0)
    ok &= int(m[2]) == I[n] and (n < 2 or 2 * cl[1] == I[n])
# independent brute force straight from the pattern definition, n <= 8
for n in range(2, 9):
    t = 0; c = 0
    for w in brute_class(n, ["23-1", "32-1"]):
        c += 1; t += sum(1 for a in range(n) if w[a] > a and w[w[a]] == a)
    print("brute", n, c, t); ok &= (c == I[n] and 2 * t == I[n])
print("PASS" if ok else "FAIL")
