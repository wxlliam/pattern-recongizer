"""Check for S3-0060 (survivor): In the same family (no two neighbouring entries followed by something smaller than both), the number of cycles of length n-1 and of length n-2, counted over all members of size n, are simple sums of involution numbers: I(n-2)+I(n-3) and I(n-2)+I(n-3)+2I(n-4).
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0060.py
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
    if n >= 4:
        print(n, "c_n", cl[n-1], "c_{n-1}", cl[n-2], "c_{n-2}", cl[n-3])
        ok &= cl[n-1] == I[n-2] and cl[n-2] == I[n-2] + I[n-3] and cl[n-3] == I[n-2] + I[n-3] + 2 * I[n-4]
print("PASS" if ok else "FAIL")
