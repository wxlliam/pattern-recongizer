"""Wave-2 detectors: exact valuation laws and digit-function residue laws.

    .venv/bin/python areas/congruences/wave2/analyze.py 2047

Discovery range n in [1, DISC), holdout [DISC, N].  Writes data/hits_val.json, data/hits_res.json, data/hits_reg.json.
"""
from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))
import zoo2

DISC = 600
PRIMES = zoo2.PRIMES


# ---------------------------------------------------------------- digits
def digits(n, p):
    d = []
    while n:
        d.append(n % p)
        n //= p
    return d            # least significant first


def sp(n, p):
    return sum(digits(n, p))


def vp_int(n, p):
    if n == 0:
        return 0
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def features(p, N):
    """Feature table on n = 0..N.  Returns (names, int64 matrix [N+1, F]); row 0 is unused by the fits."""
    cols = {}
    ns = range(N + 1)
    cols["1"] = [1] * (N + 1)
    cols["n"] = list(ns)
    for c in (1, 2, 3, 4):
        for d in (-1, 0, 1, 2):
            cols[f"s{p}({c}n{d:+d})" if d else f"s{p}({c}n)" if c > 1 else f"s{p}(n)"] = [sp(max(c * n + d, 0), p) for n in ns]
    for d in range(1, p):
        cols[f"#digit{d}"] = [digits(n, p).count(d) for n in ns]
    cols["len"] = [len(digits(n, p)) for n in ns]
    if p <= 3:
        for hi in range(p):
            for lo in range(p):
                cols[f"#pair{hi}{lo}"] = [sum(1 for i in range(len(dg) - 1) if dg[i + 1] == hi and dg[i] == lo)
                                          for dg in (digits(n, p) for n in ns)]
    cols["blocks"] = [sum(1 for i, x in enumerate(dg) if x and (i == 0 or dg[i - 1] == 0)) for dg in (digits(n, p) for n in ns)]
    cols["lownz"] = [next((x for x in digits(n, p) if x), 0) for n in ns]
    cols["lead"] = [digits(n, p)[-1] if n else 0 for n in ns]
    for r in range(1, p):
        cols[f"[n%{p}={r}]"] = [1 if n % p == r else 0 for n in ns]
    if p != 2:
        cols["[n odd]"] = [n & 1 for n in ns]
    for d in (0, 1, 2):
        cols[f"v{p}(n+{d})" if d else f"v{p}(n)"] = [vp_int(n + d, p) for n in ns]
    cols[f"v{p}(2n+1)"] = [vp_int(2 * n + 1, p) for n in ns]
    names, mat, seen = [], [], set()
    for k, v in cols.items():
        key = tuple(v[1:])
        if key in seen:
            continue
        seen.add(key)
        names.append(k)
        mat.append(v)
    return names, np.array(mat, dtype=np.int64).T


def valuations(res, p):
    """res: uint64 array [..., N+1] of residues mod p^K -> int16 valuations, -1 where residue is 0 (v >= K)."""
    r = res.copy()
    v = np.zeros(r.shape, dtype=np.int16)
    zero = r == 0
    r[zero] = 1
    P = np.uint64(p)
    for _ in range(zoo2.KCAP[p]):
        m = (r % P) == 0
        if not m.any():
            break
        r[m] //= P
        v[m] += 1
    v[zero] = -1
    return v


# ---------------------------------------------------------------- sparse exact fit
class Fitter:
    def __init__(self, p, N):
        self.p, self.N = p, N
        self.names, self.F = features(p, N)
        self.nf = len(self.names)
        FD = self.F[1:DISC].astype(float)
        self.FD = FD
        U, S, _ = np.linalg.svd(FD, full_matrices=False)
        self.U = U[:, S > 1e-9 * S[0]]
        G = FD.T @ FD
        self.groups = []            # per subset size: (index array [m, size+1], pinv of Gram blocks [m, size+1, size+1])
        self.nsub = 0
        for size in (0, 1, 2, 3):
            idx = np.array([(0,) + c for c in itertools.combinations(range(1, self.nf), size)], dtype=np.int64)
            blocks = G[idx[:, :, None], idx[:, None, :]]
            self.groups.append((idx, np.linalg.pinv(blocks, hermitian=True)))
            self.nsub += len(idx)

    def in_span(self, y):
        return float(np.abs(y - self.U @ (self.U.T @ y)).max()) < 1e-6

    def sparse(self, yfull, known):
        """Smallest subset (with constant) reproducing y exactly on the discovery range; returns (subset, Fractions) or None."""
        y = yfull[1:DISC].astype(float)
        g = self.FD.T @ y
        yy = float(y @ y)
        for idx, Gp in self.groups:
            gs = g[idx]
            c = np.einsum("mij,mj->mi", Gp, gs)
            res = yy - np.einsum("mi,mi->m", c, gs)
            for m in np.nonzero(res < 1e-6 * max(1.0, yy))[0]:
                sub = tuple(int(x) for x in idx[m])
                if np.abs(self.FD[:, sub] @ c[m] - y).max() > 1e-6:
                    continue
                fr = [Fraction(float(x)).limit_denominator(24) for x in c[m]]
                if self.exact(sub, fr, yfull, 1, DISC, known)[0] == 0:
                    return sub, fr
        return None

    def exact(self, sub, fr, yfull, lo, hi, known):
        """(number of n in [lo, hi) with known valuation where the law fails, first such n) in exact arithmetic."""
        den = 1
        for f in fr:
            den = den * f.denominator // int(np.gcd(den, f.denominator))
        num = np.zeros(hi - lo, dtype=np.int64)
        for j, f in zip(sub, fr):
            num += int(f * den) * self.F[lo:hi, j]
        bad = (num != den * yfull[lo:hi].astype(np.int64)) & known[lo:hi]
        return int(bad.sum()), (int(np.argmax(bad)) + lo if bad.any() else None)

    def describe(self, sub, fr):
        parts = []
        for j, f in zip(sub, fr):
            if f == 0:
                continue
            nm = self.names[j]
            parts.append(f"{f}" if nm == "1" else (nm if f == 1 else f"{f}*{nm}"))
        return " + ".join(parts) if parts else "0"


def kernel_rank(v, p, depth, L):
    rows = []
    for e in range(depth + 1):
        for r in range(p ** e):
            idx = p ** e * np.arange(L) + r
            if idx[-1] >= len(v):
                return None
            rows.append(v[idx])
    return int(np.linalg.matrix_rank(np.array(rows, dtype=float)))


def main():
    from hunter import budget
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2047
    spc = zoo2.specs()
    R = zoo2.load(N)
    nb = len(spc)
    val_hits, reg_hits, const_hits = [], [], []
    raw_val = raw_reg = 0
    with budget("S5-congruences", f"wave2 valuation detector: sparse digit-feature fits, n<{DISC} discovery, holdout to {N}") as b:
        for p in PRIMES:
            fit = Fitter(p, N)
            V = valuations(R[p], p)
            seen = {}
            for i in range(nb):
                for var in range(5):
                    v = V[i, var]
                    known = v >= 0
                    if known[1:].sum() < 0.9 * N:
                        continue                      # identically zero or capped
                    key = v[1:DISC].tobytes()
                    raw_val += fit.nsub
                    name = f"{spc[i][0]}/{zoo2.VARIANTS[var]}"
                    if key in seen:
                        seen[key][0].append(name)
                        law = seen[key][1]
                        if law is not None and law != "dense":
                            nbad, first = fit.exact(law[0], law[1], v, DISC, N + 1, known)
                            val_hits.append({"p": p, "name": name, "desc": spc[i][1], "var": zoo2.VARDESC[var], "law": fit.describe(*law),
                                             "nparams": len(law[0]), "holdout_bad": nbad, "first_bad": first, "rep": seen[key][0][0],
                                             "unknown": int((~known[1:]).sum()), "v_head": [int(x) for x in v[:40]]})
                        continue
                    seen[key] = [[name], None]
                    vk = v[1:][known[1:]]
                    if vk.min() == vk.max():
                        const_hits.append({"p": p, "name": name, "value": int(vk[0])})
                        continue
                    yd = v[1:DISC].astype(float)
                    if known[1:DISC].all() and fit.in_span(yd):
                        got = fit.sparse(v, known)
                        if got:
                            sub, fr = got
                            seen[key][1] = got
                            nbad, first = fit.exact(sub, fr, v, DISC, N + 1, known)
                            val_hits.append({"p": p, "name": name, "desc": spc[i][1], "var": zoo2.VARDESC[var], "law": fit.describe(sub, fr),
                                             "nparams": len(sub), "holdout_bad": nbad, "first_bad": first, "rep": name,
                                             "unknown": int((~known[1:]).sum()), "v_head": [int(x) for x in v[:40]]})
                            continue
                        seen[key][1] = "dense"
                        val_hits.append({"p": p, "name": name, "desc": spc[i][1], "var": zoo2.VARDESC[var], "law": "IN SPAN, not sparse",
                                         "nparams": 99, "holdout_bad": -1, "first_bad": None, "rep": name, "unknown": int((~known[1:]).sum()),
                                         "v_head": [int(x) for x in v[:40]]})
                        continue
                    if not known.all():
                        continue
                    raw_reg += 1
                    depth = {2: 4, 3: 2, 5: 1, 7: 1}[p]
                    L = (N + 1) // p ** (depth + 1)
                    r1 = kernel_rank(v, p, depth, L)
                    r2 = kernel_rank(v, p, depth + 1, L)
                    if r1 is not None and r2 is not None and r1 == r2 and r1 <= min(12, L // 3):
                        reg_hits.append({"p": p, "name": name, "desc": spc[i][1], "var": zoo2.VARDESC[var], "rank": r1,
                                         "depth": depth, "L": L, "v_head": [int(x) for x in v[:64]]})
            print(f"p={p}: features={fit.nf} subsets={fit.nsub} distinct valuation sequences={len(seen)}", flush=True)
        b["raw_hypotheses"] = raw_val + raw_reg
    (zoo2.DATA / "hits_val.json").write_text(json.dumps(val_hits, indent=0))
    (zoo2.DATA / "hits_reg.json").write_text(json.dumps(reg_hits, indent=0))
    (zoo2.DATA / "hits_const.json").write_text(json.dumps(const_hits, indent=0))
    print("raw valuation hypotheses", raw_val, "regularity tests", raw_reg)
    print("valuation hits", len(val_hits), "holdout pass", sum(1 for h in val_hits if h["holdout_bad"] == 0),
          "regular", len(reg_hits), "constant", len(const_hits))


if __name__ == "__main__":
    main()
