"""Shared helper for the check_<id>.py scripts: compiles census.c if needed and runs job lines."""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def run(jobs):
    exe = HERE / "census"
    if not exe.exists() or exe.stat().st_mtime < (HERE / "census.c").stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "census.c")], check=True)
    out = subprocess.run([str(exe)], input="\n".join(jobs) + "\n", capture_output=True, text=True, check=True).stdout
    d = {}
    for line in out.splitlines():
        name, t = line.split(": ")
        d[name] = [int(x) for x in t.split(",")]
    return d
def show(label, s): print(f"{label:46} {s}")
def same(a, b, shift=0, start=0):
    """a[n] == b[n-shift] on the common range, from index start (0-based index into a)"""
    k = 0
    for i in range(start, len(a)):
        j = i - shift
        if 0 <= j < len(b):
            if a[i] != b[j]: return False
            k += 1
    return k > 0
def verdict(ok, msg):
    print(("PASS: " if ok else "FAIL: ") + msg)
    sys.exit(0 if ok else 1)

# ---- independent brute force (no shared code with census.c): Cayley permutations avoiding vincular patterns of length 3
def _parse(p):
    vals, adj, gap = [], [], False
    for ch in p:
        if ch == "-": gap = True; continue
        if vals: adj.append(not gap)
        vals.append(int(ch)); gap = False
    return vals, adj
def _contains(w, pat):
    (a, b, c), (ab, bc) = pat
    n = len(w)
    sg = lambda x, y: (x > y) - (x < y)
    for i in range(n):
        for j in ([i + 1] if ab else range(i + 1, n)):
            if j >= n or sg(w[i], w[j]) != sg(a, b): continue
            for k in ([j + 1] if bc else range(j + 1, n)):
                if k < n and sg(w[i], w[k]) == sg(a, c) and sg(w[j], w[k]) == sg(b, c): return True
    return False
def brute_cayley(nmax, patterns):
    """number of words of length n whose set of letters is {0..m-1} for some m and that avoid all patterns, n = 1..nmax"""
    import itertools
    pats = [_parse(p) for p in patterns]
    out = []
    for n in range(1, nmax + 1):
        c = 0
        for w in itertools.product(range(n), repeat=n):
            m = max(w)
            if len(set(w)) != m + 1: continue
            if not any(_contains(w, p) for p in pats): c += 1
        out.append(c)
    return out
