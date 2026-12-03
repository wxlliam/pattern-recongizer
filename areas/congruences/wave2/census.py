"""Two parameter-free censuses on the wave-2 zoo (n <= N).

A. odd-term law (p = 2): for a base shape S(n) = sum_k x^k prod_t F_t(n,k)^e_t with x odd, let Nodd(n) be the number of
   odd terms (computed by brute force from Kummer/Lucas bit tests).  Test  v_2(S(n)) = v_2(Nodd(n))  for 1 <= n <= N.
B. digit-additive valuation (p = 3, 5, 7): v_p(a(n)) = sum over base-p digits d of n of v_p(a(d)), for sequences
   where at least one digit d < p has p | a(d) and a(d) != 0 for all digits.
Writes data/census.json.
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import zoo2
from analyze import valuations, digits


def odd_tests(n):
    """arrays over k = 0..n of parity (1 = odd) for factor types 0..6"""
    k = np.arange(n + 1)
    o = [None] * 7
    o[0] = (k & (n - k)) == 0
    o[1] = (n & k) == 0
    o[2] = k == 0
    o[3] = k == n
    o[4] = (2 * k <= n) & (((2 * k) & (n - 2 * k)) == 0)
    o[5] = ((k + 1) & k) == 0            # Catalan(k) odd iff k+1 is a power of 2
    o[6] = ((2 * k) & (n - k)) == 0      # C(n+k,2k): no carry adding 2k and n-k
    return o


def main():
    from hunter import budget
    N = 2047
    spc = zoo2.specs()
    R = zoo2.load(N)
    out = {"odd": [], "digit": []}
    with budget("S5-congruences", "wave2 censuses: odd-term law (p=2) and digit-additive valuation (p=3,5,7)") as b:
        V2 = valuations(R[2][:, 0, :], 2)
        tests = [odd_tests(n) for n in range(N + 1)]
        nA = 0
        for i, (nm, d, s) in enumerate(spc):
            parts = s.split()
            if parts[0] != "S":
                continue
            x, wa, wb = int(parts[1]), int(parts[2]), int(parts[3])
            e = list(map(int, parts[4:]))
            if x % 2 == 0 or e[7]:
                continue
            nA += 1
            used = [t for t in range(7) if e[t]]
            w = np.zeros(N + 1, dtype=np.int64)
            for n in range(N + 1):
                m = tests[n][used[0]].copy()
                for t in used[1:]:
                    m &= tests[n][t]
                c = int(m.sum())
                w[n] = (c & -c).bit_length() - 1 if c else -1
                if c & (c - 1):
                    w[n] = -2 - w[n]          # not a power of two: encode
            pow2 = bool((w[1:] >= 0).all())
            vw = np.where(w >= 0, w, -2 - w)
            v = V2[i]
            known = v[1:] >= 0
            agree = (v[1:] == vw[1:]) | ~known
            first = int(np.argmin(agree)) + 1 if not agree.all() else None
            out["odd"].append({"name": nm, "desc": d, "pow2": pow2, "holds": first is None, "first_bad": first,
                               "w_head": [int(t) for t in vw[:33]], "v_head": [int(t) for t in v[:33]],
                               "nonconst": bool(vw[1:].max() > vw[1:].min())})
        nB = 0
        for p in (3, 5, 7):
            V = valuations(R[p], p)
            dig = [digits(n, p) for n in range(N + 1)]
            for i, (nm, d, s) in enumerate(spc):
                for var in range(5):
                    v = V[i, var]
                    if (v[:p] < 0).any() or v[:p].max() == 0:
                        continue
                    nB += 1
                    pred = np.array([sum(int(v[x]) for x in dg) for dg in dig])
                    known = v >= 0
                    agree = (v == pred) | ~known
                    first = int(np.argmin(agree)) if not agree.all() else None
                    if first is None or first >= p * p * p:
                        out["digit"].append({"p": p, "name": f"{nm}/{zoo2.VARIANTS[var]}", "desc": d, "var": zoo2.VARDESC[var],
                                             "digitvals": [int(t) for t in v[:p]], "first_bad": first,
                                             "v_at_bad": None if first is None else int(v[first]),
                                             "pred_at_bad": None if first is None else int(pred[first])})
        b["raw_hypotheses"] = nA + nB
    (zoo2.DATA / "census.json").write_text(json.dumps(out))
    A = out["odd"]
    print("A: shapes with odd x:", len(A), "| Nodd always a power of 2:", sum(a["pow2"] for a in A),
          "| law holds:", sum(a["holds"] for a in A), "| holds & pow2 & nonconstant:", sum(a["holds"] and a["pow2"] and a["nonconst"] for a in A))
    print("B: tested", nB, "| hold to", N, ":", sum(1 for h in out["digit"] if h["first_bad"] is None), "| late failures:",
          [(h["p"], h["name"], h["first_bad"], h["v_at_bad"], h["pred_at_bad"]) for h in out["digit"] if h["first_bad"] is not None])


if __name__ == "__main__":
    main()
