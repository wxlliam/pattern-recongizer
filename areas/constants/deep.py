"""Kill stage for the exact-term claims: recompute with a much tighter bracket and compare every certified term
with the predicted term.     python areas/constants/deep.py [BITS] [test-name ...]
Prints one line per test: name, number of certified terms compared, OK / FAIL at index."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq, mpz, is_square
import lib, zoo
from lib import series_bracket, product_bracket, arb_bracket, luc, fib

def cmp(name, got, pred, results, min_terms=6):
    """pred: function index -> term, or list."""
    for i, g in enumerate(got):
        p = pred(i) if callable(pred) else (pred[i] if i < len(pred) else None)
        if p is None:
            got = got[:i]; break
        if p != g:
            results[name] = {"ok": False, "terms": len(got), "fail_index": i, "got_bits": int(g).bit_length(), "pred_bits": int(p).bit_length()}
            print(f"{name}: FAIL at index {i}: got a {int(g).bit_length()}-bit term, predicted a {int(p).bit_length()}-bit term"); return
    results[name] = {"ok": len(got) >= min_terms, "terms": len(got), "last_term_bits": int(got[-1]).bit_length() if got else 0}
    print(f"{name}: {len(got)} certified terms, all as predicted" + ("" if len(got) >= min_terms else "  (TOO FEW TERMS)"))

def orbit(x0, f):
    c = [x0]
    def x(n):
        while len(c) <= n: c.append(f(c[-1]))
        return c[n]
    return x

def run(bits, only=()):
    R = {}
    def want(n): return not only or any(n.startswith(o) for o in only)
    # ---- S7-0006  Lueroth expansion of beta(c) = 1 - (c-1)(c - sqrt(c^2-1))/2 : (2, 2, c_n + 1), c_{n+1} = 2 c_n^2 - 1
    if want("lueroth_beta"):
        for c in range(2, 13):
            lo, hi = arb_bracket(lambda f, c=c: 1 - (c - 1) * (c - f.arb(c * c - 1).sqrt()) / 2, bits)
            cs = orbit(c, lambda y: 2 * y * y - 1)
            cmp(f"lueroth_beta(c={c})", lib.lueroth(lo, hi), lambda i: 2 if i % 3 != 2 else cs(i // 3) + 1, R)
        lo, hi = arb_bracket(lambda f: f.arb(3).sqrt() - 1, bits)
        cs = orbit(7, lambda y: 2 * y * y - 1)
        cmp("lueroth_sqrt3", lib.lueroth(lo, hi), lambda i: [2, 3][i] if i < 2 else (2 if (i - 2) % 3 != 2 else cs((i - 2) // 3) + 1), R)
    # ---- S7-0008  Pierce expansion of sum (-1)^n/x_n, x_{n+1} = x_n^2 - 1
    if want("pierce_sq"):
        for c in range(3, 13):
            x = orbit(c, lambda y: y * y - 1)
            lo, hi = series_bracket(lambda n: mpq((-1) ** n, x(n)), bits)
            cmp(f"pierce_sq(c={c})", lib.pierce(lo, hi),
                lambda i: [c + 1, c * c, (c + 1) * (c - 1) ** 2][i] if i < 3 else (x(i - 3) * (x(i - 3) ** 2 - 2)) ** 2, R)
    # ---- S7-0015  Engel expansion of sum 1/x_n, x_{n+1} = x_n^2 + x_n - 1 :  c, c+1, c(c+1)/2, x1, x1, x2, x2, ...
    if want("engel_dbl"):
        for c in range(2, 13):
            x = orbit(c, lambda y: y * y + y - 1)
            lo, hi = series_bracket(lambda n: mpq(1, x(n)), bits)
            cmp(f"engel_dbl(c={c})", lib.engel(lo, hi), lambda i: [c, c + 1, c * (c + 1) // 2][i] if i < 3 else x((i - 3) // 2 + 1), R)
    # ---- S7-0013  Engel expansion of prod 2^(2^n)/(2^(2^n)+2)
    if want("engel_prod"):
        lo, hi = product_bracket(lambda n: mpq(1, 2 ** (2 ** n - 1) + 1), bits, 0, -1)
        cmp("engel_prod_fermat", lib.engel(lo, hi), lambda i: 2 ** (2 ** i) + 2, R)
    # ---- S7-0014  (Davison-Shallit) CF of sum (-1)^n/x_n, x_{n+1} = x_n^2 + x_n: [0; c, 1, c^2, (c+1)^2, squares...]
    if want("cahen"):
        for c in range(2, 9):
            x = orbit(c, lambda y: y * y + y)
            lo, hi = series_bracket(lambda n: mpq((-1) ** n, x(n)), bits)
            cf = lib.cf(lo, hi)
            ok = cf[:3] == [0, c, 1] and all(is_square(mpz(t)) for t in cf[3:])
            R[f"cahen(c={c})"] = {"ok": bool(ok), "terms": len(cf)}
            print(f"cahen(c={c}): {len(cf)} certified partial quotients; all from the 4th on are squares: {ok}")
    # ---- S7-0020  Engel expansion of prod_{n>=0} (1 - 1/(2^n+1)): 5, then (2^k - (-1)^k)(2^(k+2) + (-1)^k), k >= 1
    if want("engel_q"):
        b = min(bits, 30000)
        lo, hi = product_bracket(lambda n: mpq(1, 2 ** n + 1), b, 0, -1)
        cmp("engel_q_prod", lib.engel(lo, hi), lambda i: 5 if i == 0 else (2 ** i - (-1) ** i) * (2 ** (i + 2) + (-1) ** i), R)
        lo, hi = product_bracket(lambda n: mpq(1, 3 ** (2 * n + 1)), b, 0, 1)
        lo, hi = lo - 1, hi - 1
        cmp("pierce_q_prod3", lib.pierce(lo, hi), lambda i: [2, 4][i] if i < 2 else 3 ** (i // 2 + 1) + (-1 if i % 2 == 0 else 1), R)
    # ---- S7-0010 and S7-0019: linear relations, checked by brackets
    if want("relations"):
        a = series_bracket(lambda n: mpq(1, 2 ** (2 ** n) + 1), bits, 0)
        b_ = series_bracket(lambda n: mpq(1, 2 ** (2 ** n) - 1), bits, 1)
        ok = a[0] + b_[0] <= 1 <= a[1] + b_[1]
        w = (a[1] + b_[1]) - (a[0] + b_[0])
        R["fermat_complement"] = {"ok": bool(ok), "bracket_width_below_2^-": bits - 8}
        print("fermat_complement: 1 lies in the bracket of A+B:", ok, "; width < 2^-%d" % (bits - 8))
        A = series_bracket(lambda n: mpq(1, luc(2 ** n) - 1), bits, 1)
        B = series_bracket(lambda n: mpq(1, luc(2 ** n) + 1), bits, 1)
        lo, hi = A[0] - 3 * B[1], A[1] - 3 * B[0]
        ok = lo <= mpq(-1, 2) <= hi
        R["lucas_relation"] = {"ok": bool(ok)}
        print("lucas_relation: A - 3B = -1/2 lies in the bracket:", ok)
    # ---- S7-0018  Engel of sum_{n>=1} 1/(L(2^n)-1): 2, 3, 8, 16, then (x_n/2, 2 x_n), x_n = L(2^(n+1)) - 1, n >= 2
    if want("engel_lucas"):
        A = series_bracket(lambda n: mpq(1, luc(2 ** n) - 1), bits, 1)
        xs = lambda n: luc(2 ** (n + 1)) - 1
        cmp("engel_lucas", lib.engel(*A), lambda i: [2, 3, 8, 16][i] if i < 4 else (xs((i - 4) // 2 + 2) // 2 if i % 2 == 0 else 2 * xs((i - 4) // 2 + 2)), R)
    # ---- S7-0021  Pierce of sum_{n>=1} 1/F(3^n): 1, 2, 16, then (y_n - 1, (y_n + 1)^2), y_n = L(2*3^n), n >= 1
    if want("pierce_f3"):
        S = series_bracket(lambda n: mpq(1, fib(3 ** n)), bits, 1)
        y = lambda n: luc(2 * 3 ** n)
        cmp("pierce_f3", lib.pierce(*S), lambda i: [1, 2, 16][i] if i < 3 else (y((i - 3) // 2 + 1) - 1 if (i - 3) % 2 == 0 else (y((i - 3) // 2 + 1) + 1) ** 2), R, min_terms=5)
        cmp("engel_f3", lib.engel(*S), lambda i: 2 if i == 0 else y(i) - 1, R, min_terms=4)
    return R

if __name__ == "__main__":
    bits = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    R = run(bits, tuple(sys.argv[2:]))
    out = Path(__file__).resolve().parent / "data" / f"deep_{bits}.json"
    if not sys.argv[2:]:
        json.dump(R, open(out, "w"), indent=0)
    bad = [k for k, v in R.items() if not v["ok"]]
    print("ALL OK" if not bad else f"NOT OK: {bad}")
