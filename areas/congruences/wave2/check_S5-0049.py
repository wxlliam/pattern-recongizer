"""S5-0049: v_2( sum_{k=0}^n D(n-k,k)^j ) = v_2(n+1) for Delannoy numbers D and every exponent j = 1..8.

    .venv/bin/python areas/congruences/wave2/check_S5-0049.py [NSMALL=400] [--far]
"""
import sys
from checklib import vp, report, far_check

N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 400
rows = [[1], [1, 1]]                       # T(n,k) = D(n-k,k) = T(n-1,k) + T(n-1,k-1) + T(n-2,k-1)
for n in range(2, N + 1):
    a, b = rows[-1] + [0], rows[-2] + [0, 0]
    rows.append([a[k] + (a[k - 1] if k else 0) + (b[k - 1] if k else 0) for k in range(n + 1)])
assert rows[4] == [1, 7, 13, 7, 1]
print("antidiagonal sums (Pell numbers A000129(n+1)):", [sum(r) for r in rows[:10]])
print("sum_k D(n-k,k)^2 (A026933):", [sum(x * x for x in r) for r in rows[:10]])
ok = True
for j in range(1, 9):
    ok &= report(f"sum_k D(n-k,k)^{j}", "v2(n+1)", [vp(sum(x ** j for x in r), 2) for r in rows], [vp(n + 1, 2) for n in range(N + 1)], 0)
print("all Delannoy numbers on these antidiagonals are odd:", all(x % 2 for r in rows for x in r))
# control: another all-odd triangle (Gaussian binomials at q = 2) does not obey it
row, vals = [1], [0]
for m in range(1, 80):
    row = [(row[k - 1] if k else 0) + (2 ** k * row[k] if k < m else 0) for k in range(m + 1)]
    vals.append(vp(sum(x * x for x in row), 2))
report("control: sum_k [n,k]_2^2 (all terms odd)", "v2(n+1)", vals, [vp(n + 1, 2) for n in range(80)], 0)
if "--far" in sys.argv:
    names = ["T4^1", "T4^2", "T4^3", "T4^4", "T4^5", "T4^6", "T4^7", "T4^8"]
    ok &= far_check(names, {nm: (2, 0, lambda n: vp(n + 1, 2), "v2(n+1)") for nm in names}, mask=1, tag="chk49")
print("ALL OK" if ok else "FAILURE")
