"""Extra far-range evidence for S5-0001 and S5-0003 (run after the main check scripts).

  .venv/bin/python areas/congruences/check_extra.py cubic [PMAX=3000]   # S5-0001 at angles pi/7, pi/9 (cubic fields), pi/5-type skipped
  .venv/bin/python areas/congruences/check_extra.py powers [NMAX=8192]  # S5-0003 for exponents 2..16 via Pascal rows mod 2^64
"""
import sys
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("chk", HERE / "check_S5-0001.py")
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)


def roots_mod_p2(coeffs, p):
    """Simple roots mod p of the integer polynomial (low degree first), Hensel-lifted to p^2."""
    mod = p * p
    f = lambda x, m: sum(c * pow(x, i, m) for i, c in enumerate(coeffs)) % m
    df = lambda x, m: sum(i * c * pow(x, i - 1, m) for i, c in enumerate(coeffs) if i) % m
    out = []
    for r in range(p):
        if f(r, p) == 0 and df(r, p) % p:
            out.append((r - f(r, mod) * pow(df(r, mod), -1, mod)) % mod)
    return out


def cubic(PMAX):
    # y = 2cos(2pi/7): y^3 + y^2 - 2y - 1 = 0 ;  y = 2cos(2pi/9): y^3 - 3y + 1 = 0 ; 4cos^2(t) = 2 + 2cos(2t).
    # Instances (all on the law): (u,v) = (1, 2+y)  [isosceles, apex angle pi - 2t... u = 1, v = 4cos^2 t]
    #                              (u,v) = (2+y, 2+y')  for two different conjugates y, y' (angles pi/7, 2pi/7, 4pi/7: sides sin ratio)
    # Control (off the law): (u,v) = (1, 3+y).
    P = [p for p in chk.primes_upto(PMAX) if p >= 5]
    for name, pol in (("pi/7", [-1, -2, 1, 1]), ("pi/9", [1, -3, 0, 1])):
        res = {"u=1, v=4cos^2(k pi/N)": [0, None], "CONTROL u=1, v=4cos^2+1": [0, None],
               "u=sin^2(B)/sin^2(C), v=sin^2(A)/sin^2(C), angles from the conjugates": [0, None]}
        for p in P:
            mod = p * p
            rts = roots_mod_p2(pol, p)
            if len(rts) < 3:
                continue
            for y in rts:
                for key, v in (("u=1, v=4cos^2(k pi/N)", (2 + y) % mod), ("CONTROL u=1, v=4cos^2+1", (3 + y) % mod)):
                    b, c = (1 + v) % mod, v
                    D = ((b - 1) ** 2 - 4 * c) % mod
                    if D % p == 0 or c % p == 0:
                        continue
                    res[key][0] += 1
                    if (chk.psum_mod(b, (b * b - 4 * c) % mod, p, mod) - chk.legendre(D, p)) % mod and res[key][1] is None:
                        res[key][1] = p
            # scalene triangle with angles (pi/7, 2pi/7, 4pi/7) resp. (pi/9, 2pi/9, 6pi/9=2pi/3 -> uses sqrt3; skip for pi/9):
            if name == "pi/7":
                # sin^2(t) = (2 - 2cos 2t)/4 ; the three numbers 2 - y_i are 4 sin^2(pi/7), 4 sin^2(2pi/7), 4 sin^2(3pi/7 = pi - 4pi/7)
                s = [(2 - y) % mod for y in rts]
                for i in range(3):
                    j, k = (i + 1) % 3, (i + 2) % 3
                    inv = pow(s[i], -1, mod)
                    u, v = s[j] * inv % mod, s[k] * inv % mod
                    b, c = (u + v) % mod, u * v % mod
                    D = ((b - 1) ** 2 - 4 * c) % mod
                    if D % p == 0 or c % p == 0:
                        continue
                    key = "u=sin^2(B)/sin^2(C), v=sin^2(A)/sin^2(C), angles from the conjugates"
                    res[key][0] += 1
                    if (chk.psum_mod(b, (b * b - 4 * c) % mod, p, mod) - chk.legendre(D, p)) % mod and res[key][1] is None:
                        res[key][1] = p
        for k, (n, bad) in res.items():
            if n:
                print(f"  angle family {name}: {k}: (prime, root) cases tested {n}, first failure at p = {bad}")


def powers(NMAX):
    import numpy as np
    exps = list(range(2, 17))
    bad = {e: None for e in exps}
    row = np.array([1], dtype=np.uint64)
    with np.errstate(over="ignore"):
        for n in range(1, NMAX + 1):
            new = np.empty(n + 1, dtype=np.uint64)
            new[0] = new[n] = 1
            new[1:n] = row[1:] + row[:-1]
            row = new
            s2 = bin(n).count("1")
            pw = row.copy()
            for e in exps:
                pw = pw * row                       # row^e mod 2^64
                if bad[e] is None:
                    t = int(pw.sum(dtype=np.uint64))
                    v = (t & -t).bit_length() - 1 if t else 64
                    if v != s2:
                        bad[e] = (n, v, s2)
    for e in exps:
        print(f"  exponent {e:2d}: v_2(sum_k C(n,k)^e) = s_2(n) for all 1 <= n <= {NMAX}: {bad[e] is None}"
              + ("" if bad[e] is None else f"   first failure (n, v_2, s_2(n)) = {bad[e]}"))
    return all((bad[e] is None) == (e % 2 == 0) for e in exps)


if __name__ == "__main__":
    if sys.argv[1] == "cubic":
        cubic(int(sys.argv[2]) if len(sys.argv) > 2 else 3000)
    else:
        print("RESULT: even exponents all hold and odd exponents all fail:", powers(int(sys.argv[2]) if len(sys.argv) > 2 else 8192))
