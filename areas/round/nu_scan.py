"""nu-transform scan.  For a base sequence m, define  nu(n) = 2^n m(n/2) (n even),  nu(n) = 2 m(n) (n odd).
For m(n) = C(2n,n) the Hankel determinants of nu are (up to powers of 2) the Delannoy Toeplitz+-Hankel determinants.
Scan the zoo and Pochhammer quotients m(n) = 4^n (a)_n/(b)_n for roundness of det[nu(i+j+r)], r = 0, 1, 2."""
import sys, json
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
import flint
from zoo import ZOO
from detscan import lpf
N = 12
def nu_of(m): return [2 ** n * m[n // 2] if n % 2 == 0 else 2 * m[n] for n in range(2 * N + 4)]
def hank(nu, r, n):
    M = flint.fmpq_mat(n, n, [flint.fmpq(F(nu[i + j + r]).numerator, F(nu[i + j + r]).denominator) for i in range(n) for j in range(n)])
    d = M.det(); return F(int(d.p), int(d.q))
def round_frac(d):
    for n, x in enumerate(d, 1):
        if x == 0: return False
        for y in (x.numerator, x.denominator):
            l = lpf(y, 400)
            if l is None or l > 4 * n + 12: return False
    return max(abs(x.numerator).bit_length() + x.denominator.bit_length() for x in d) > 40
cnt = 0; hits = []
bases = {k: [F(x) for x in f(2 * N + 6)] for k, f in ZOO.items()}
half = [F(k, 2) for k in range(1, 8)]
for a in half:
    for b in half:
        if a == b: continue
        m = [F(1)]
        for n in range(2 * N + 6): m.append(m[-1] * 4 * (a + n) / (b + n))
        bases[f"4^n({a})_n/({b})_n"] = m
for name, m in bases.items():
    nu = nu_of(m)
    for r in (0, 1, 2):
        cnt += 1
        d = [hank(nu, r, n) for n in range(1, N + 1)]
        if round_frac(d):
            hits.append((name, r)); print(name, "r=%d" % r, [str(x) for x in d[:6]], flush=True)
print("screened", cnt, "hits", len(hits))
