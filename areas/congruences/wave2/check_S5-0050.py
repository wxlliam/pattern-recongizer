"""S5-0050: digit-additive p-adic valuations of Apery-like numbers, v_p(a(n)) = sum over base-p digits d of n of v_p(a(d)),
and the three kills S5-0052, S5-0053, S5-0054 where the same statement fails late.

    .venv/bin/python areas/congruences/wave2/check_S5-0050.py [NREC=40000] [--far]

Exact integers: Franel, A005258 and A002893 by their three-term recurrences (exact division asserted), cross-checked
against the defining sums for n <= 60.
"""
import sys
from math import comb
from checklib import vp, digits, report, far_check

N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 40000
def rec(a0, a1, A, B, N):       # (n+1)^2 a(n+1) = A(n) a(n) + B(n) a(n-1)
    a = [a0, a1]
    for n in range(1, N):
        q, r = divmod(A(n) * a[n] + B(n) * a[n - 1], (n + 1) ** 2)
        assert r == 0
        a.append(q)
    return a
franel = rec(1, 2, lambda n: 7 * n * n + 7 * n + 2, lambda n: 8 * n * n, N)
a5258 = rec(1, 3, lambda n: 11 * n * n + 11 * n + 3, lambda n: n * n, N)
a2893 = rec(1, 3, lambda n: 10 * n * n + 10 * n + 3, lambda n: -9 * n * n, N)
assert all(franel[n] == sum(comb(n, k) ** 3 for k in range(n + 1)) for n in range(60))
assert all(a5258[n] == sum(comb(n, k) ** 2 * comb(n + k, k) for k in range(n + 1)) for n in range(60))
assert all(a2893[n] == sum(comb(n, k) ** 2 * comb(2 * k, k) for k in range(n + 1)) for n in range(60))
print("Franel:", franel[:10]); print("A005258:", a5258[:10]); print("A002893:", a2893[:10])
ok = True
def digit_law(label, a, p):
    dv = [vp(a[d], p) for d in range(p)]
    print(f"{label}: digit valuations v_{p}(a(d)), d = 0..{p - 1}: {dv}")
    return report(label, f"sum of digit valuations in base {p}", [vp(x, p) for x in a], [sum(dv[d] for d in digits(n, p)) for n in range(len(a))])
ok &= digit_law("Franel, p = 5 (number of digits 2)", franel, 5)
ok &= digit_law("Franel, p = 7 (number of digits 3)", franel, 7)
ok &= digit_law("A005258, p = 3 (number of digits 1)", a5258, 3)
ok &= digit_law("A002893, p = 5 (number of digits 2)", a2893, 5)
print("largest repdigit covered: 2222222_5 = 39062:", N >= 39062, "| v_5(Franel(39062)) =", vp(franel[39062], 5) if N >= 39062 else "n/a")
# kills, by the defining sums
k1 = lambda n: sum((-1) ** k * comb(n, k) * comb(n + k, k) * comb(2 * k, k) * comb(n, 2 * k) for k in range(n + 1))
k2 = lambda n: sum((-1) ** k * comb(n, k) * comb(2 * k, k) ** 2 * comb(n, 2 * k) for k in range(n + 1))
k3 = lambda n: sum(comb(n + k, k) * comb(2 * k, k) * comb(2 * n - 2 * k, n - k) ** 2 for k in range(n + 1))
print("KILL S5-0052: a(n) = sum (-1)^k C(n,k)C(n+k,k)C(2k,k)C(n,2k); v_7(a(d)), d<7:", [vp(k1(d), 7) for d in range(7)],
      "| v_7(a(1600)) =", vp(k1(1600), 7), "but 1600 = 4444_7 has 4 digits 4; v_7(a(228 = 444_7)) =", vp(k1(228), 7))
print("KILL S5-0053: a(n) = sum (-1)^k C(n,k)C(2k,k)^2C(n,2k); v_5(a(d)), d<5:", [vp(k2(d), 5) for d in range(5)],
      "| v_5(a(2341)) =", vp(k2(2341), 5), "but 2341 = 33331_5 has 4 digits 3; v_5(a(468 = 3333_5)) =", vp(k2(468), 5))
print("KILL S5-0054: a(n) = sum C(n+k,k)C(2k,k)C(2n-2k,n-k)^2; v_3(a(d)), d<3:", [vp(k3(d), 3) for d in range(3)],
      "| v_3(a(60)) =", vp(k3(60), 3), "but 60 = 2020_3 has 2 digits 2")
if "--far" in sys.argv:
    names = ["B[3,0,0,0,0;1]", "B[2,1,0,0,0;1]", "B[2,0,1,0,0;1]", "B[1,0,1,1,0;1]", "B[0,0,1,1,1;1]", "CLF", "T0^6"]
    cnt = lambda p, d: (lambda n: digits(n, p).count(d))
    laws = {"B[3,0,0,0,0;1]": (5, 0, cnt(5, 2), "#digit 2 base 5"), "B[2,1,0,0,0;1]": (3, 0, cnt(3, 1), "#digit 1 base 3"),
            "B[2,0,1,0,0;1]": (5, 0, cnt(5, 2), "#digit 2 base 5"), "B[1,0,1,1,0;1]": (7, 0, cnt(7, 3), "#digit 3 base 7"),
            "B[0,0,1,1,1;1]": (7, 0, cnt(7, 3), "#digit 3 base 7"), "CLF": (7, 0, cnt(7, 3), "#digit 3 base 7"),
            "T0^6": (3, 0, cnt(3, 2), "#digit 2 base 3")}
    ok &= far_check(names, laws, mask=14, tag="chk50")
print("ALL OK" if ok else "FAILURE")
