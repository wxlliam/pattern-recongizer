"""S4-0044: level-size law for the seeds 'identity with one repeated value'.

Rule  x(n) = x(x(n-2)) + x(n-1-x(n-2)),  seed S(j,m) = (1,2,...,j, j, j+1, ..., m-1)  (length m, 2 <= j < m).
Tree: parent of n is g(n) = x(n-2)+1 (g(2)=g(3)=1); L_k = number of labels at depth k.
Claim (d = m-j-3):
  d <= 0            : L_k = L_{k-1} + L_{k-j}
  d = 2i  (i >= 1)  : L_k = L_{k-1} + L_{k-r},                 r = j+i
  d = 2i-1 (i >= 1) : L_k = 2 L_{k-1} - L_{k-2} + L_{k-2r-1},  r = j+i-1   (x^(2r-1) (x-1)^2 = 1)
for all k >= K0 (K0 printed), and x is slow with every node having at most 2 children.

Usage: python check_S4-0044.py [N=4000000] [m_lo=3] [m_hi=16] [pure]
With a 4th argument "pure" the sequence is computed in plain Python (no compiled helper; use N around 300000).
Otherwise areas/recurrences/nested_dump (gcc -O2 -o nested_dump nested_dump.c) is used through nd.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from nd import seq
from seed_scan import levels

PURE = False

def xseq(N, seed):
    """x(1..N) as an int array and a death index (0 = defined throughout)."""
    if not PURE:
        return seq(N, 1, [(0, 2), (1, 2)], seed)
    x = [0] * (N + 1)
    x[1:len(seed) + 1] = seed
    for n in range(len(seed) + 1, N + 1):
        y = x[n - 2]; i, j = y, n - 1 - y
        if not (1 <= i < n and 1 <= j < n): return np.array(x[1:n], dtype=np.int64), n
        x[n] = x[i] + x[j]
    return np.array(x[1:], dtype=np.int64), 0

def predicted(j, m):
    d = m - j - 3
    if d <= 0: r = j; return [1] + [0] * (r - 2) + [1] if r > 1 else [2]
    if d % 2 == 0:
        r = j + d // 2; return [1] + [0] * (r - 2) + [1]
    r = j + (d + 1) // 2 - 1
    return [2, -1] + [0] * (2 * r - 2) + [1]

def main(N, mlo, mhi):
    bad = 0; tested = 0; minmargin = 10**9
    for m in range(mlo, mhi + 1):
        for j in range(2, m):
            seed = list(range(1, j + 1)) + list(range(j, m))
            x, d = xseq(N, seed)
            df = np.diff(x)
            slow = (d == 0) and df.min() >= 0 and df.max() <= 1
            sizes, maxc = levels(x) if slow else (None, None)
            co = predicted(j, m); k = len(co)
            if not slow or sizes is None:
                print("m=%d j=%d NOT SLOW / NO TREE" % (m, j)); bad += 1; continue
            start = k
            for n in range(len(sizes) - 1, k - 1, -1):
                if sum(co[i] * sizes[n - 1 - i] for i in range(k)) != sizes[n]: start = n + 1; break
            checked = len(sizes) - start
            ok = checked >= 10 and maxc <= 2
            tested += 1; bad += (not ok); minmargin = min(minmargin, checked)
            print("m=%2d j=%2d order %2d  holds for levels %d..%d (%d equations)  max children %d  x(N)/N=%.5f  %s"
                  % (m, j, k, start, len(sizes) - 1, checked, maxc, float(x[-1]) / len(x), "ok" if ok else "FAIL"), flush=True)
    print("seeds tested: %d, failures: %d, fewest verified equations: %d, N = %d" % (tested, bad, minmargin, N))
    print("ALL OK" if bad == 0 else "FAILURES")
    return bad == 0

if __name__ == "__main__":
    PURE = "pure" in sys.argv
    a = [int(v) for v in sys.argv[1:] if v != "pure"]
    N = a[0] if len(a) > 0 else 4000000
    sys.exit(0 if main(N, a[1] if len(a) > 1 else 3, a[2] if len(a) > 2 else 16) else 1)
