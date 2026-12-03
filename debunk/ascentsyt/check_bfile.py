"""Compare the DP values of a(n) (n<=1000) with the OEIS b-file of A049401 (plain-text data, parsed only as integers),
and extend the direct tableau count (shape-growth DP, no formula) to n = 150."""
import sys
sys.path.insert(0, 'debunk/ascentsyt')
from attack1 import a_dp, y_shape, y_gessel
path = sys.argv[1]
b = {}
for line in open(path):
    p = line.split()
    if len(p) == 2 and p[0].isdigit() and p[1].isdigit(): b[int(p[0])] = int(p[1])
N = min(max(b), 1000)
a = a_dp(N)
print("b-file range: 0..%d ; a(n) == b-file for all 1<=n<=%d:" % (max(b), N), all(a[n-1] == b[n] for n in range(1, N+1)))
ys = y_shape(150); yg = y_gessel(150)
print("direct tableau count (shape DP) == a(n) for 1<=n<=150:", ys == a[:150], "; == Gessel/Gouyou-Beauchamps formula:", ys == yg)
