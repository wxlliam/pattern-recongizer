"""First counterexamples for the arithmetic-function forbidden-residue candidates (N = 300000)."""
import json
N = 300000
sig = [0] * (N + 1); d = [0] * (N + 1); phi = list(range(N + 1))
for i in range(1, N + 1):
    for j in range(i, N + 1, i):
        sig[j] += i; d[j] += 1
for p in range(2, N + 1):
    if phi[p] == p:
        for j in range(p, N + 1, p):
            phi[j] -= phi[j] // p
d4 = [0] * (N + 1)
for e in range(1, N + 1):
    for j in range(e, N + 1, e):
        d4[j] += d[e] * d[j // e]
def first(f, m, R, lo=3):
    return next((n for n in range(lo, N + 1) if f(n) % m in R), None)
out = {
 "sigma(n) == 10 mod 12": first(lambda n: sig[n], 12, {10}),
 "d4(n) == 0 mod 9": first(lambda n: d4[n], 9, {0}),
 "d4(n) in {2,3} mod 5": first(lambda n: d4[n], 5, {2, 3}),
 "sigma(phi(n)) in {5,10,11} mod 12": first(lambda n: sig[phi[n]], 12, {5, 10, 11}),
 "d(sigma(n)) in {5,7} mod 12": first(lambda n: d[sig[n]] if sig[n] <= N else 0, 12, {5, 7}),
 "n*d(n)-sigma(n) == 7 mod 12": first(lambda n: n * d[n] - sig[n], 12, {7}),
 "sigma(n)*d(n) in {2,10} mod 12": first(lambda n: sig[n] * d[n], 12, {2, 10}),
 "sigma(d(n)) in {5,10,11} mod 12": first(lambda n: sig[d[n]], 12, {5, 10, 11}),
 "pillai == 2 mod 4": None,
}
for k, v in out.items():
    print(k, "-> first n:", v, "" if v is None else f"(sigma={sig[v]}, d={d[v]}, phi={phi[v]}, d4={d4[v]})")
json.dump(out, open("areas/congruences/data/arith_witness.json", "w"))
