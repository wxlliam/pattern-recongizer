"""Arithmetic-function part of the zoo: phi, sigma, d, rad, Pillai gcd-sum, compositions and convolutions.
Forbidden residues mod m for n in [3, N].   usage: arith.py N   (tables are sieved to 6N)"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from hunter import budget

def tables(L):
    phi = list(range(L + 1)); sig = [0] * (L + 1); d = [0] * (L + 1); rad = [1] * (L + 1)
    for i in range(1, L + 1):
        for j in range(i, L + 1, i):
            sig[j] += i; d[j] += 1
    for p in range(2, L + 1):
        if phi[p] == p:
            for j in range(p, L + 1, p):
                phi[j] -= phi[j] // p; rad[j] *= p
    return phi, sig, d, rad

def main(N):
    L = 6 * N
    phi, sig, d, rad = tables(L)
    pil = [0] * (N + 1)                       # Pillai: sum_{k<=n} gcd(k,n) = sum_{e|n} e*phi(n/e)
    dd = [0] * (N + 1); pp = [0] * (N + 1); ss = [0] * (N + 1)
    for e in range(1, N + 1):
        for j in range(e, N + 1, e):
            q = j // e
            pil[j] += e * phi[q]; dd[j] += d[e] * d[q]; pp[j] += phi[e] * phi[q]; ss[j] += sig[e] * sig[q]
    F = {
        "phi": phi, "sigma": sig, "d": d, "rad": rad, "pillai": pil, "d*d": dd, "phi*phi": pp, "sigma*sigma": ss,
        "sigma-n": [sig[n] - n for n in range(N + 1)], "n-phi": [n - phi[n] for n in range(N + 1)],
        "sigma+phi": [sig[n] + phi[n] for n in range(N + 1)], "sigma-phi": [sig[n] - phi[n] for n in range(N + 1)],
        "sigma+phi-2n": [sig[n] + phi[n] - 2 * n for n in range(N + 1)],
        "sigma*phi(pointwise)": [sig[n] * phi[n] for n in range(N + 1)],
        "phi(sigma)": [0] + [phi[sig[n]] for n in range(1, N + 1)], "sigma(phi)": [0] + [sig[phi[n]] for n in range(1, N + 1)],
        "d(sigma)": [0] + [d[sig[n]] for n in range(1, N + 1)], "sigma(d)": [0] + [sig[d[n]] for n in range(1, N + 1)],
        "phi(phi)": [0] + [phi[phi[n]] for n in range(1, N + 1)], "d(phi)": [0] + [d[phi[n]] for n in range(1, N + 1)],
        "phi(d)": [0] + [phi[d[n]] for n in range(1, N + 1)], "rad(sigma)": [0] + [rad[sig[n]] for n in range(1, N + 1)],
        "sigma(n)-d(n)": [sig[n] - d[n] for n in range(N + 1)], "n*d-sigma": [n * d[n] - sig[n] for n in range(N + 1)],
        "pillai-n": [pil[n] - n for n in range(N + 1)], "sigma(n^2)-ish: sigma*d": [sig[n] * d[n] for n in range(N + 1)],
    }
    out, tried = {}, 0
    for nm, f in F.items():
        for m in (2, 3, 4, 5, 7, 8, 9, 12, 16):
            tried += 1
            seen, last = set(), 0
            for n in range(3, N + 1):
                r = f[n] % m
                if r not in seen:
                    seen.add(r); last = n
            miss = sorted(set(range(m)) - seen)
            if miss:
                out.setdefault(nm, {})[m] = {"missing": miss, "last_new_at": last}
    return F, out, tried

if __name__ == "__main__":
    N = int(sys.argv[1])
    with budget("S5-congruences", f"arith forbidden residues N={N}") as b:
        F, out, tried = main(N)
        b["raw_hypotheses"] = tried
    (HERE / "data" / f"arith_{N}.json").write_text(json.dumps({"N": N, "tried": tried, "hits": out}))
    (HERE / "data" / "arith_terms.json").write_text(json.dumps({k: v[1:61] for k, v in F.items()}))
    print("N", N, "tried", tried)
    for nm, ms in out.items():
        print(nm, {m: (v["missing"], v["last_new_at"]) for m, v in ms.items()})
