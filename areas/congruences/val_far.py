"""Far tests of the two valuation rules and two auxiliary sums.
  (1) v_2( sum_k C(n,k)^4 ) = s_2(n)            (exact stepping of the verified recurrence, n <= N)
  (1b) same for exponents 6, 8 by direct summation, n <= 160
  (2) v_3( A005258(n) ) = number of digits 1 of n in base 3, n <= N
  (3) sum_{k=1}^{p-1} (-1)^k C(2k,k)/k^2 == 0 (mod p), 7 <= p <= 3000   (explains B(2,1,1,-1))
  (4) sum_{k<p} g_k(-3) == (p|3) (mod p^2), g_k(x) = sum_j C(k,j)^2 C(2j,j) x^j, p <= 150
usage: val_far.py N"""
import sys, json
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1])); sys.path.insert(0, str(HERE))
from hunter import budget
from hunter.detect import congr
import extend, zoo
N = int(sys.argv[1])
out = {}
with budget("S5-congruences", f"val_far {N}") as b:
    Z = zoo.build()
    bad = None
    for n, a in extend.stepper("B(4,0,0,1)", N, Z):
        if n and (a & -a).bit_length() - 1 != bin(n).count("1"):
            bad = n; break
    out["v2_quartic"] = {"N": N, "first_fail": bad}
    print("(1) v_2(sum C(n,k)^4) = s_2(n) for 1 <= n <=", N, ": first failure", bad)
    for e in (2, 6, 8, 10, 3, 5):
        badn = None
        for n in range(1, 161):
            s = sum(comb(n, k) ** e for k in range(n + 1))
            if (s & -s).bit_length() - 1 != bin(n).count("1"):
                badn = n; break
        out[f"v2_power{e}"] = badn
        print(f"(1b) exponent {e}: first n <= 160 with v_2 != s_2(n):", badn)
    bad = None
    for n, a in extend.stepper("B(2,1,0,1)", N, Z):
        m, c = n, 0
        while m:
            c += (m % 3 == 1); m //= 3
        v = 0
        while a % 3 == 0:
            a //= 3; v += 1
        if v != c:
            bad = n; break
    out["v3_A005258"] = {"N": N, "first_fail": bad}
    print("(2) v_3(A005258(n)) = #digits 1 in base 3 for n <=", N, ": first failure", bad)
    P = [p for p in congr.primes_upto(3000) if p >= 5]
    nz = []
    for p in P:
        s, c = 0, 1
        for k in range(1, p):
            c = c * (2 * (2 * k - 1)) * pow(k, -1, p) % p          # C(2k,k) mod p
            s = (s + (-1) ** k * c * pow(k * k, -1, p)) % p
        if s:
            nz.append(p)
    out["tauraso_sum_nonzero_primes"] = nz
    print("(3) primes 5..3000 where sum_{k=1}^{p-1} (-1)^k C(2k,k)/k^2 != 0 mod p:", nz)
    def g(n, x): return sum(comb(n, j) ** 2 * comb(2 * j, j) * x ** j for j in range(n + 1))
    for x, D in ((-3, -3), (-1, -1), (-2, None), (3, None)):
        bad2 = []
        G = [g(n, x) for n in range(150)]
        for p in [q for q in P if q < 150]:
            v = sum(G[:p]) % (p * p)
            t = [t for t in (1, -1) if (v - t) % (p * p) == 0]
            if not t: bad2.append(p)
            elif D is not None and t[0] != congr.legendre(D, p): bad2.append(-p)
        out[f"g_psum_x={x}"] = bad2[:5]
        print(f"(4) x={x}: primes <150 where sum_(k<p) g_k(x) is not == +-1 (or wrong sign) mod p^2:", bad2[:6])
json.dump(out, open(HERE / "data" / "val_far.json", "w"))
