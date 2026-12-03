"""Far-range machinery: guessed P-recursive recurrences (verified on all exact terms, and by exact
divisibility at every step) and exact big-integer stepping.

    rec = get_rec(name)                 # {"order", "degree", "polys", "n0"}
    for n, a_n in stepper(name, N): ...  # exact a(n), n = 0..N
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from hunter.detect import recur
import zoo

RECS = HERE / "data" / "recs.json"


def _load():
    return json.loads(RECS.read_text()) if RECS.exists() else {}


def get_rec(name: str, Z=None) -> dict | None:
    d = _load()
    if name in d:
        return d[name]
    Z = Z or zoo.build()
    s = Z[name]["terms"]
    rec = None
    for L in (30, 50, 80, 120, 170, 230, 300):
        if L > len(s):
            break
        r = recur.precursive(s[:L], max_order=6, max_degree=12, margin=10)
        if r:
            polys = r["polys"]
            ok = True
            for n in range(len(s) - r["order"]):
                if sum(sum(c * n ** e for e, c in enumerate(polys[j])) * s[n + j] for j in range(r["order"] + 1)):
                    ok = False
                    break
            if ok:
                rec = {"order": r["order"], "degree": r["degree"], "polys": polys, "terms_used": L,
                       "verified_terms": len(s)}
                break
    d = _load()
    d[name] = rec
    RECS.write_text(json.dumps(d))
    return rec


def stepper(name: str, N: int, Z=None):
    """Yield (n, a(n)) exactly for n = 0..N using the recurrence; asserts exact divisibility."""
    Z = Z or zoo.build()
    s = Z[name]["terms"]
    rec = get_rec(name, Z)
    if rec is None:
        raise ValueError("no recurrence for " + name)
    r, polys = rec["order"], rec["polys"]
    start = min(len(s), 40)
    win = list(s[start - r:start])
    for n in range(min(start, N + 1)):
        yield n, s[n]

    def ev(pl, n):
        v = 0
        for c in reversed(pl):
            v = v * n + c
        return v
    for m in range(start, N + 1):
        n = m - r
        lead = ev(polys[r], n)
        if lead == 0:
            raise ZeroDivisionError(f"leading coefficient vanishes at n={n} for {name}")
        num = -sum(ev(polys[j], n) * win[j] for j in range(r))
        q, rem = divmod(num, lead)
        if rem:
            raise ArithmeticError(f"recurrence for {name} gives a non-integer at n={m}")
        win = win[1:] + [q]
        yield m, q


def exact_terms(name: str, N: int, Z=None) -> list[int]:
    return [v for _, v in stepper(name, N, Z)]


if __name__ == "__main__":
    import time
    Z = zoo.build()
    names = sys.argv[1:] or [k for k in Z]
    for nm in names:
        t = time.time()
        r = get_rec(nm, Z)
        print(nm, None if r is None else (r["order"], r["degree"], r["terms_used"]), round(time.time() - t, 2), flush=True)
