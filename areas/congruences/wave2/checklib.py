"""Shared helpers for the wave-2 check scripts: exact integer recomputation, independent of seqgen.c."""
import subprocess, sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))


def vp(x, p):
    if x == 0:
        return None
    v = 0
    while x % p == 0:
        x //= p; v += 1
    return v


def digits(n, p):
    d = []
    while n:
        d.append(n % p); n //= p
    return d


def s2(n): return bin(n).count("1")
def blocks(n, pat):
    b = bin(n)[2:]
    return sum(1 for i in range(len(b) - 1) if b[i:i + 2] == pat)


def report(label, law, vals, preds, start=0):
    bad = [n for n, (v, w) in enumerate(zip(vals, preds)) if n >= start and v is not None and v != w]
    print(f"{label}: law {law}; n = {start}..{len(vals) - 1}; failures: {len(bad)}" + (f" (first at n = {bad[0]})" if bad else ""))
    print("   valuations:", vals[:32])
    return not bad


def far_check(names, laws, mask, N=20000, tag="chk"):
    """Recompute with seqgen (fresh run) and compare valuations with laws[name] = (variant, function n -> predicted)."""
    import numpy as np
    import zoo2
    from analyze import valuations
    d = {n: (n, de, s) for n, de, s in zoo2.specs()}
    sp = [d[n] for n in names]
    zoo2.run(N, tag, sp, mask=mask)
    R = zoo2.load(N, tag, len(sp), mask=mask)
    ok = True
    for nm, (p, var, f, desc) in laws.items():
        v = valuations(R[p][names.index(nm), var][None, :], p)[0]
        bad = [n for n in range(1, N + 1) if v[n] >= 0 and v[n] != f(n)]
        print(f"far {nm} [{zoo2.VARIANTS[var]}], p={p}: {desc}; n = 1..{N}; failures: {len(bad)}" + (f" (first {bad[0]})" if bad else ""))
        ok &= not bad
    return ok
