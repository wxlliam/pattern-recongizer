"""Partition-like members of the zoo (eta quotients f1^a f2^b f3^c, f_l/f_1, cores, plane partitions)
and the Ramanujan-type detector  a(A n + B) == 0 (mod M).

    python areas/congruences/partlike.py detect   # N = 6000, writes data/detect_rama.json
    python areas/congruences/partlike.py kill     # re-test every hit to N = 120000

Coefficients are computed modulo MOD = 2^4 3^3 5^2 7^2 11 13 (exact residues for all tested M | MOD).
f_k denotes prod_{n>=1} (1 - q^(k n)).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import flint

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from hunter import budget

MOD = 16 * 27 * 25 * 49 * 11 * 13
MS = [2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 25, 27, 49]


def f1_coeffs(N, k=1):
    c = [0] * N
    j = 0
    while True:
        e1, e2 = k * j * (3 * j - 1) // 2, k * j * (3 * j + 1) // 2
        if e1 >= N:
            break
        sg = 1 if j % 2 == 0 else MOD - 1
        c[e1] = (c[e1] + sg) % MOD if j else 1
        if e2 < N and j:
            c[e2] = (c[e2] + sg) % MOD
        j += 1
    return c


def newton_inv(f, N):
    g = flint.nmod_poly([1], MOD)
    n = 1
    two = flint.nmod_poly([2], MOD)
    while n < N:
        n = min(2 * n, N)
        g = g.mul_low(two - f.mul_low(g, n), n)
    return g


class Eta:
    def __init__(self, N):
        self.N = N
        self.f, self.inv = {}, {}

    def F(self, k):
        if k not in self.f:
            self.f[k] = flint.nmod_poly(f1_coeffs(self.N, k), MOD)
        return self.f[k]

    def Finv(self, k):
        if k not in self.inv:
            if 1 not in self.inv:
                self.inv[1] = newton_inv(self.F(1), self.N)
            if k != 1:
                c = [int(v) for v in self.inv[1].coeffs()]
                d = [0] * self.N
                for i in range(0, (self.N - 1) // k + 1):
                    if i < len(c):
                        d[i * k] = c[i]
                self.inv[k] = flint.nmod_poly(d, MOD)
        return self.inv[k]

    def quotient(self, exps: dict) -> list[int]:
        r = flint.nmod_poly([1], MOD)
        for k, e in exps.items():
            base = self.F(k) if e > 0 else self.Finv(k)
            for _ in range(abs(e)):
                r = r.mul_low(base, self.N)
        c = [int(v) for v in r.coeffs()]
        return c + [0] * (self.N - len(c))

    def plane(self):
        # prod (1-q^n)^(-n): multiply successively by 1/(1-q^n)^n, sequential python (only small N)
        raise NotImplementedError


def family():
    fam = {}
    for a in range(-4, 3):
        for b in range(-3, 4):
            for c in range(-2, 3):
                if a == b == c == 0:
                    continue
                if a == 0 and c == 0:
                    continue          # function of q^2 only
                if a == 0 and b == 0:
                    continue          # function of q^3 only
                fam[f"E[{a},{b},{c}]"] = {1: a, 2: b, 3: c}
    for l in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13):
        fam[f"reg{l}"] = {1: -1, l: 1}
    for l in (4, 5, 7):
        fam[f"core{l}"] = {1: -1, l: l}
    for r in (5, 6, 7, 8):
        fam[f"E[{-r},0,0]"] = {1: -r}
    fam = {k: {d: e for d, e in v.items() if e} for k, v in fam.items()}
    return fam


def desc(exps):
    return "coefficients of " + " ".join(f"f{k}^{e}" for k, e in sorted(exps.items())) + ", f_k = prod_{n>=1}(1-q^(kn))"


def ramanujan_hits(c, N, As=range(2, 50)):
    """All (A,B,M) with c[A n + B] == 0 mod M for all An+B < N, not identically zero residue pattern
    implied by a divisor A' of A, and with M minimal-maximal (largest M in MS chain)."""
    hits = []
    found = set()
    for A in As:
        for B in range(A):
            idx = range(B, N, A)
            if len(idx) < 40:
                continue
            vals = [c[i] for i in idx]
            if all(v == 0 for v in vals):
                continue                         # zero mod MOD: lacunary/identically zero, not a Ramanujan type fact
            for M in MS:
                if all(v % M == 0 for v in vals):
                    # implied by a smaller progression?
                    if any((A2, B % A2, M) in found for A2 in range(2, A) if A % A2 == 0):
                        found.add((A, B, M))
                        continue
                    found.add((A, B, M))
                    nz = sum(1 for v in vals if v % (M * 0 + MOD) != 0)
                    hits.append((A, B, M, len(vals), nz))
    # keep only the largest M of each prime per (A,B)
    best = {}
    for A, B, M, n, nz in hits:
        p = next(q for q in (2, 3, 5, 7, 11, 13) if M % q == 0)
        if (A, B, p) not in best or M > best[(A, B, p)][2]:
            best[(A, B, p)] = (A, B, M, n, nz)
    return sorted(best.values())


if __name__ == "__main__":
    mode = sys.argv[1]
    fam = family()
    if mode == "detect":
        N = 6000
        with budget("S5-congruences", "detect ramanujan-type") as b:
            E = Eta(N)
            out, tried = {}, 0
            for nm, ex in fam.items():
                c = E.quotient(ex)
                tried += sum(A for A in range(2, 50)) * len(MS)
                h = ramanujan_hits(c, N)
                if h:
                    out[nm] = h
            b["raw_hypotheses"] = tried
        # calibration: partitions
        p = E.quotient({1: -1})
        assert p[:8] == [1, 1, 2, 3, 5, 7, 11, 15], p[:8]
        (HERE / "data" / "detect_rama.json").write_text(json.dumps({"tried": tried, "N": N, "hits": out}))
        print("families", len(fam), "tried", tried, "with hits", len(out))
        for nm, h in out.items():
            print(nm, fam[nm], h[:12], "..." if len(h) > 12 else "")
    else:
        N = 120000
        d = json.loads((HERE / "data" / "detect_rama.json").read_text())
        with budget("S5-congruences", "kill ramanujan-type") as b:
            E = Eta(N)
            res = {}
            for nm, hs in d["hits"].items():
                c = E.quotient(fam[nm])
                for A, B, M, n, nz in hs:
                    bad = next((i for i in range(B, N, A) if c[i] % M), None)
                    res.setdefault(nm, []).append([A, B, M, bad])
            b["raw_hypotheses"] = 0
        (HERE / "data" / "kill_rama.json").write_text(json.dumps({"N": N, "res": res}))
        for nm, r in res.items():
            print(nm, fam[nm], r)
