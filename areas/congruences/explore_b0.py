"""Companion of S5-0001 for b = 0:  sum_{k=0}^{(p-1)/2} C(2k,k) c^k == (1-4c | p) (mod p^2)  when c = sin^2(theta)/4, theta in pi*Q ?
Rational cases c = 1/16, 1/8, 3/16 (theta = pi/6, pi/4, pi/3) came out of the blind scan.  Here: irrational predictions and controls."""
import sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from hunter import budget
spec = importlib.util.spec_from_file_location("chk", HERE / "check_S5-0001.py"); chk = importlib.util.module_from_spec(spec); spec.loader.exec_module(chk)
spec = importlib.util.spec_from_file_location("ex", HERE / "check_extra.py"); ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)

def half_sum(c, p, mod):
    s, t = 1, 1
    for k in range(1, (p - 1) // 2 + 1):
        t = t * (2 * (2 * k - 1)) % mod * pow(k, -1, mod) % mod * c % mod
        s += t
    return s % mod

def run(PMAX):
    P = [p for p in chk.primes_upto(PMAX) if p >= 7]
    # c = sin^2(theta)/4 = (2 - 2cos(2 theta))/16 = (2 - y)/16 with y = 2cos(2theta) an algebraic integer:
    fams = {"theta=pi/6,pi/4,pi/3 (y=1,0,-1) rational": [-0, 1, -1, 0][:0] or None}
    cases = [("y in {1,0,-1}: c = 1/16, 1/8, 3/16", [0, -1, 0, 1], 0),          # y^3 - y = 0
             ("y = 2cos(2pi/5), 2cos(4pi/5): y^2 + y - 1", [-1, 1, 1], 0),
             ("y = +-sqrt2 (theta = pi/8, 3pi/8)", [-2, 0, 1], 0),
             ("y = +-sqrt3 (theta = pi/12, 5pi/12)", [-3, 0, 1], 0),
             ("y = 2cos(2pi k/7): y^3 + y^2 - 2y - 1", [-1, -2, 1, 1], 0),
             ("y = 2cos(2pi k/9): y^3 - 3y + 1", [1, -3, 0, 1], 0),
             ("y + 1 = 2cos(pi/5), 2cos(3pi/5) (theta = pi/10, 3pi/10; on the law since 2cos(2pi/5) + 1 = 2cos(pi/5))", [-1, 1, 1], 1),
             ("CONTROL y -> y + 1 for sqrt2 family", [-2, 0, 1], 1),
             ("CONTROL rational c = 1/12, 1/5, 5/16 (roots of (y-2/3)(5y+6)(y+3))", [36, -18 + 0, 0, 0][:0] or [-(2*6*3), 0, 0, 0][:0] or None, 0)]
    for label, pol, shift in cases:
        if pol is None:
            continue
        n, bad = 0, None
        for p in P:
            mod = p * p
            for y in ex.roots_mod_p2(pol, p):
                c = (2 - y - shift) * pow(16, -1, mod) % mod
                D = (1 - 4 * c) % mod
                if D % p == 0 or c % p == 0:
                    continue
                n += 1
                if (half_sum(c, p, mod) - chk.legendre(D, p)) % mod and bad is None:
                    bad = p
        print(f"  {label}: cases {n}, first failure p = {bad}")
    for cn, cd in ((1, 12), (1, 5), (5, 16), (1, 32), (3, 32), (-1, 16), (1, 20)):
        n, bad = 0, None
        for p in P:
            mod = p * p
            if cd % p == 0 or (cd - 4 * cn) % p == 0 or cn % p == 0:
                continue
            c = cn * pow(cd, -1, mod) % mod
            n += 1
            if (half_sum(c, p, mod) - chk.legendre((cd - 4 * cn) * cd, p)) % mod:
                bad = p; break
        print(f"  rational control c = {cn}/{cd}: first failure p = {bad}")

if __name__ == "__main__":
    with budget("S5-congruences", "explore b=0 companion law") as b:
        run(int(sys.argv[1]) if len(sys.argv) > 1 else 2000)
        b["raw_hypotheses"] = 16
