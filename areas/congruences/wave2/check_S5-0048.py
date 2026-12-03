"""S5-0048: 2-adic valuation of even power sums of rows of the Eulerian, Narayana and Gaussian (q=3) triangles.

    .venv/bin/python areas/congruences/wave2/check_S5-0048.py [NSMALL=300] [--far]
"""
import sys
from math import comb
from checklib import vp, s2, report, far_check

N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 300
ok = True
# Eulerian rows A(n,k), k = 0..n-1, by the recurrence A(n,k) = (k+1)A(n-1,k) + (n-k)A(n-1,k-1)
rows = [[1]]
for n in range(1, N + 1):
    pr = rows[-1] + [0, 0]
    rows.append([(k + 1) * pr[k] + (n - k) * (pr[k - 1] if k else 0) for k in range(n)] if n > 1 else [1])
assert rows[4] == [1, 11, 11, 1] and sum(rows[7]) == 5040
print("sum_k A(n,k)^2, n = 1..10:", [sum(x * x for x in rows[n]) for n in range(1, 11)], "(OEIS A168562)")
for j in (2, 4, 6, 8):
    ok &= report(f"Eulerian, sum_k A(n,k)^{j}", "s2(n-1)", [None] + [vp(sum(x ** j for x in rows[n]), 2) for n in range(1, N + 1)],
                 [0] + [s2(n - 1) for n in range(1, N + 1)], 1)
report("control: Eulerian, exponent 3", "s2(n-1)", [None] + [vp(sum(x ** 3 for x in rows[n]), 2) for n in range(1, 40)], [0] + [s2(n - 1) for n in range(1, 40)], 1)
nar = lambda n: [comb(n, k) * comb(n, k - 1) // n for k in range(1, n + 1)]
print("sum_k N(n,k)^2, n = 1..10:", [sum(x * x for x in nar(n)) for n in range(1, 11)], "(OEIS A319743)")
for j in (2, 4, 6, 8):
    ok &= report(f"Narayana, sum_k N(n,k)^{j}", "s2(n+1) - 1", [None] + [vp(sum(x ** j for x in nar(n)), 2) for n in range(1, N + 1)],
                 [0] + [s2(n + 1) - 1 for n in range(1, N + 1)], 1)
report("control: Narayana, exponent 3", "s2(n+1)-1", [None] + [vp(sum(x ** 3 for x in nar(n)), 2) for n in range(1, 40)], [0] + [s2(n + 1) - 1 for n in range(1, 40)], 1)
def gauss(n, q=3):
    row = [1]
    for m in range(1, n + 1):
        row = [(row[k - 1] if k else 0) + (q ** k * row[k] if k < m else 0) for k in range(m + 1)]
    return row
M = min(N, 120)
for j in (2, 4):
    ok &= report(f"Gaussian q=3, sum_k [n,k]_3^{j}", "s2(n)", [vp(sum(x ** j for x in gauss(n)), 2) for n in range(M + 1)], [s2(n) for n in range(M + 1)], 1)
if "--far" in sys.argv:
    names = ["T1^2", "T1^4", "T1^6", "T1^8", "T7^2", "T7^4", "T7^6", "T7^8", "T6^2", "T6^4"]
    laws = {nm: (2, 0, (lambda n: s2(n - 1)) if nm[1] == "1" else (lambda n: s2(n + 1) - 1) if nm[1] == "7" else s2, "law") for nm in names}
    ok &= far_check(names, laws, mask=1, tag="chk48")
print("ALL OK" if ok else "FAILURE")
