"""Calibration: the five planted facts from the brief, all with exact brackets."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fractions import Fraction
from gmpy2 import mpq
import lib
from hunter import constants

def run(bits=3000):
    out = {}
    lo, hi = lib.arb_bracket(lambda f: f.arb(1).exp(), bits)
    c = lib.cf(lo, hi, 600)
    assert c == constants.certified_cf(Fraction(int(lo.numerator), int(lo.denominator)), Fraction(int(hi.numerator), int(hi.denominator)))[:600]
    exp = [2] + [2 * (k // 3 + 1) if k % 3 == 1 else 1 for k in range(len(c) - 1)]
    out["e_cf"] = (c == exp, len(c))
    lo, hi = lib.arb_bracket(lambda f: f.arb(1).tanh(), bits)
    c = lib.cf(lo, hi, 400)
    out["tanh1_cf"] = (c == [0] + [2 * k + 1 for k in range(len(c) - 1)], len(c))
    lo, hi = lib.arb_bracket(lambda f: f.arb(1).exp() - 2, bits)   # e - 2 in (0,1): Engel 2,3,4,...; e-1 = 1 + that
    en = lib.engel(lo, hi)
    out["e_engel"] = (en == list(range(2, 2 + len(en))), len(en))
    lo, hi = lib.series_bracket(lambda n: mpq(1, 2 ** (2 ** n)), bits)
    c = lib.cf(lo, hi)
    # Shallit: folding  [a0; w] -> [a0; w, a_k - 1, 1, reversed(w)[1:] with first reduced]  -- check palindromic folding symmetry
    st, ln = lib.palindrome_info(c)
    out["shallit_fold"] = (ln >= 0.4 * len(c), len(c), c[:20])
    lo, hi = lib.series_bracket(lambda n: mpq(1, lib.fib(2 ** n)), bits)
    c = lib.cf(lo, hi)
    # (7 - sqrt 5)/2 = [2; 2, 1, 1, 1, ...]
    blo, bhi = lib.arb_bracket(lambda f: (7 - f.arb(5).sqrt()) / 2, bits)
    out["millin"] = (c[:3] == [2, 2, 1] and all(x == 1 for x in c[2:]) and blo < hi and lo < bhi, len(c))
    return out

if __name__ == "__main__":
    for k, v in run().items():
        print(k, v)
