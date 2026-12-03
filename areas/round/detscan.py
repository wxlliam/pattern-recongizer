"""Prong B: determinants of structured matrices built from a zoo of sequences.

    .venv/bin/python areas/round/detscan.py [N]      # scan, write scratch results to areas/round/out/detscan.json
"""
import sys, json, itertools, math, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))
import flint
from zoo import ZOO

# ---- derived sequences: name -> function(list a) -> list (may be shorter)
DERIVED = {
    "id": lambda a: a,
    "sq": lambda a: [x * x for x in a],
    "a*a+": lambda a: [a[i] * a[i + 1] for i in range(len(a) - 1)],
    "a+1": lambda a: [x + 1 for x in a],
    "a-1": lambda a: [x - 1 for x in a],
    "a+a+": lambda a: [a[i] + a[i + 1] for i in range(len(a) - 1)],
    "a+-a": lambda a: [a[i + 1] - a[i] for i in range(len(a) - 1)],
    "n*a": lambda a: [i * x for i, x in enumerate(a)],
    "(n+1)a": lambda a: [(i + 1) * x for i, x in enumerate(a)],
    "(2n+1)a": lambda a: [(2 * i + 1) * x for i, x in enumerate(a)],
    "even": lambda a: a[0::2],
    "odd": lambda a: a[1::2],
    "psum": lambda a: list(itertools.accumulate(a)),
    "a+(-1)^n": lambda a: [x + (-1) ** i for i, x in enumerate(a)],
    "a+2^n": lambda a: [x + 2 ** i for i, x in enumerate(a)],
    "a+a++": lambda a: [a[i] + a[i + 2] for i in range(len(a) - 2)],
}

# ---- matrix types: name -> (entry function(a, i, j), terms needed for size n)
def _g(a, k): return a[k] if k >= 0 else 0
MATS = {
    "H0": lambda a, i, j: a[i + j],
    "H1": lambda a, i, j: a[i + j + 1],
    "H2": lambda a, i, j: a[i + j + 2],
    "H3": lambda a, i, j: a[i + j + 3],
    "A21_0": lambda a, i, j: a[2 * i + j],
    "A21_1": lambda a, i, j: a[2 * i + j + 1],
    "Tsym": lambda a, i, j: a[abs(i - j)],
    "T2": lambda a, i, j: _g(a, i - j + 2),
    "H0+I": lambda a, i, j: a[i + j] + (i == j),
    "H0-I": lambda a, i, j: a[i + j] - (i == j),
    "H0+T": lambda a, i, j: a[i + j] + a[abs(i - j)],
    "H1+T": lambda a, i, j: a[i + j + 1] + a[abs(i - j)],
    "H2-T": lambda a, i, j: a[i + j + 2] - a[abs(i - j)],
    "H1-T": lambda a, i, j: a[i + j + 1] - a[abs(i - j)],
    "H0+J": lambda a, i, j: a[i + j] + 1,                       # all-ones perturbation
    "H0+e00": lambda a, i, j: a[i + j] + (i == 0 and j == 0),   # one perturbed entry
    "H0skew": lambda a, i, j: (a[i + j] if i != j else 0) * (1 if i < j else -1),  # skew version; odd n -> 0
    "Hmax": lambda a, i, j: a[max(i, j)],
    "Hprod": lambda a, i, j: a[i] * a[j] + (i == j),
    "Hbin": lambda a, i, j: a[i + j] * math.comb(i + j, i),
    "Hij": lambda a, i, j: a[i + j] * (i + j + 1),
}
NEED = lambda n: 3 * n + 4    # safe number of terms for size n


def detseq(a, mat, N):
    f = MATS[mat]; out = []
    for n in range(1, N + 1):
        try:
            M = flint.fmpz_mat(n, n, [f(a, i, j) for i in range(n) for j in range(n)])
        except IndexError:
            break
        out.append(int(M.det()))
    return out


SMALLP = [p for p in range(2, 400) if all(p % q for q in range(2, int(p ** .5) + 1))]
def lpf(x, bound=400):
    """largest prime factor if x is `bound`-smooth, else None"""
    x = abs(x)
    if x == 0: return None
    lp = 1
    for p in SMALLP:
        if p > bound: break
        while x % p == 0:
            x //= p; lp = p
        if x == 1: return lp
    return None


def classify(d):
    """returns a tag or None.  d = d(1..N)."""
    N = len(d)
    if N < 10: return None
    tail = d[2:]
    nz = sum(1 for x in tail if x != 0)
    if nz == 0: return ("zero",)
    for P in range(1, 13):
        if all(tail[i] == tail[i + P] for i in range(len(tail) - P)) and len(tail) >= 3 * P:
            return ("periodic", P)
    # roundness: every nonzero term is smooth with largest prime <= 4n+12, and the last terms are big
    if nz >= len(tail) - len(tail) // 3:
        lps = [(n, lpf(x)) for n, x in enumerate(d, 1) if x != 0]
        if all(l is not None and l <= 4 * n + 12 for n, l in lps):
            bits = [abs(x).bit_length() for x in d if x]
            sur = 0.0
            for (n, l), x in zip(lps, [x for x in d if x]):
                if abs(x) > 1 and l > 1:
                    u = math.log(abs(x)) / math.log(max(l, 3))
                    sur += u * math.log2(u) if u > 1 else 0
            maxlp = max(l for _, l in lps)
            if max(bits) >= 12:
                return ("round", maxlp, round(sur))
    return None


def cfin(d):
    from hunter.detect import recur
    if len(d) < 14: return None
    r = recur.cfinite(d[1:], margin=6)
    if r and r["order"] <= 4: return r["order"]
    return None


def main(N=13):
    t0 = time.time()
    res = []; nscreen = 0
    for sname, sf in ZOO.items():
        base = sf(2 * NEED(N) + 6)
        for dname, df in DERIVED.items():
            a = df(base)
            for mname in MATS:
                nscreen += 1
                d = detseq(a, mname, N)
                tag = classify(d)
                if tag is None:
                    o = cfin(d)
                    if o: tag = ("cfinite", o)
                if tag and tag[0] != "zero":
                    res.append({"seq": sname, "der": dname, "mat": mname, "tag": tag, "d": [str(x) for x in d]})
    out = Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    (out / "detscan.json").write_text(json.dumps({"screened": nscreen, "N": N, "hits": res}))
    print("screened", nscreen, "hits", len(res), "time", round(time.time() - t0, 1))
    from collections import Counter
    print(Counter(r["tag"][0] for r in res))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 13)
