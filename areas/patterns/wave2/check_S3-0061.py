"""Check for S3-0061 (lemma): A permutation that avoids the two patterns 3421 and 4312 and has neither a fixed point nor a 2-cycle never contains three entries in decreasing order. In particular the single-cycle permutations avoiding 3421 and 4312 are exactly the single-cycle permutations avoiding 321, although the first family is far larger.
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0061.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
exe = HERE / "cyc2b"
if not exe.exists(): subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "cyc2b.c")], check=True)
out = subprocess.run([str(exe)], input="12 0 3-4-2-1 4-3-1-2\n12 0 3-2-1\n", capture_output=True, text=True, check=True).stdout
d = {l.split(": ")[0]: l.split(": ")[1] for l in out.splitlines() if ": " in l}
ok = True
for st in ("all", "cyc", "no12"):
    a, b = d["3-4-2-1,4-3-1-2|" + st], d["3-2-1|" + st]
    print(st, "Av(3421,4312):", a); print(st, "Av(321):      ", b)
    if st != "all": ok &= a == b
# independent: the set statement itself, n <= 8
P = [parse("3-4-2-1"), parse("4-3-1-2")]; Q = parse("3-2-1")
import itertools
for n in range(3, 9):
    bad = 0
    for w in itertools.permutations(range(n)):
        ct = cycle_type(w)
        if 1 in ct or 2 in ct: continue
        if contains(w, Q) and not any(contains(w, p) for p in P): bad += 1
    print("n =", n, "counterexamples:", bad); ok &= bad == 0
print("PASS" if ok else "FAIL")
