"""Toeplitz +- Hankel determinants  det[a(|i-j|) + s*a(i+j+r)]  for sequences
a(n) = [z^n] (1 - 2 b z + c z^2)^(-1/2)   (Legendre-type; b=3,c=1 gives central Delannoy numbers).

    .venv/bin/python areas/round/toeplitz_hankel.py scan      # grid scan over (b, c)
    .venv/bin/python areas/round/toeplitz_hankel.py delannoy  # the Delannoy family in detail
"""
import sys, math
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
import flint
from detscan import lpf

def legendre_type(b, c, N):
    """a(n) = [z^n](1-2bz+cz^2)^(-1/2):  n a(n) = (2n-1) b a(n-1) - (n-1) c a(n-2)."""
    a = [1, b]
    for n in range(2, N):
        num = (2 * n - 1) * b * a[n - 1] - (n - 1) * c * a[n - 2]
        assert num % n == 0
        a.append(num // n)
    return a[:N]

TYPES = {"T": (0, 0), "T+H0": (1, 0), "T+H1": (1, 1), "T-H1": (-1, 1), "T-H2": (-1, 2), "T+H2": (1, 2), "T-H0": (-1, 0), "T-H3": (-1, 3), "T+H3": (1, 3)}

def th_det(a, typ, n):
    s, r = TYPES[typ]
    M = flint.fmpz_mat(n, n, [a[abs(i - j)] + (s * a[i + j + r] if s else 0) for i in range(n) for j in range(n)])
    return int(M.det())

def is_round_seq(d, slope=4, const=12, minbits=40):
    nz = [(n, x) for n, x in enumerate(d, 1) if x != 0]
    if len(nz) < len(d) // 2: return False
    if max(abs(x).bit_length() for _, x in nz) < minbits: return False
    for n, x in nz:
        l = lpf(x)
        if l is None or l > slope * n + const: return False
    return True

def fac(x):
    if x == 0: return "0"
    return ("-" if x < 0 else "") + " ".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in flint.fmpz(abs(x)).factor())

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scan"
    if mode == "scan":
        N = 12; cnt = 0
        for b in range(0, 10):
            for dd in range(-8, 13):
                c = b * b - 4 * dd      # a(n) = central coefficient of (1 + b z + dd z^2)^n
                if dd == 0: continue
                a = legendre_type(b, c, 2 * N + 6)
                for typ in TYPES:
                    cnt += 1
                    d = [th_det(a, typ, n) for n in range(1, N + 1)]
                    if is_round_seq(d):
                        print(f"b={b} d={dd} c={c} {typ:5}", d[:6])
        print("screened", cnt)
    else:
        a = legendre_type(3, 1, 100)
        for typ in ["T-H1", "T+H1", "T+H0", "T-H2", "T"]:
            d = [th_det(a, typ, n) for n in range(1, 13)]
            print(typ)
            for n, x in enumerate(d, 1): print("   ", n, x, "=", fac(x))
