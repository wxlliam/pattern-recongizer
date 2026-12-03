"""S4-0042: a third tree with the branching statistics of Hofstadter's H.

c(1),c(2),c(3) = 1,2,3;  c(n) = c(c(n-3)) + c(n-1-c(n-3))  (n >= 4).
g(2) = g(3) = 1, g(n) = c(n-2) + 1 (n >= 4) is the parent function of a rooted
tree on the labels 1,2,3,...  W_k = word of child counts of the nodes at depth k,
in label order.  Claim: W_k = W_{k-3} W_{k-1} (concatenation) for all k >= 5.

Usage: python check_S4-0042.py [N=300000]      pure Python, exact integers.
"""
import sys

def main(N):
    c = [0] * (N + 1)
    c[1:4] = [1, 2, 3]
    for n in range(4, N + 1):
        x = c[n - 3]
        i, j = x, n - 1 - x
        assert 1 <= i < n and 1 <= j < n, ("undefined at", n)
        c[n] = c[i] + c[j]
        assert 0 <= c[n] - c[n - 1] <= 1, ("not slow at", n)
    g = [0, 0, 1, 1] + [c[n - 2] + 1 for n in range(4, N + 1)]
    lev = [0] * (N + 1)
    cnt = [0] * (N + 2)
    for n in range(2, N + 1):
        assert g[n] < n and g[n] >= g[n - 1]
        lev[n] = lev[g[n]] + 1
        assert lev[n] >= lev[n - 1]
        cnt[g[n]] += 1
    K = lev[N]
    levels = [[] for _ in range(K + 1)]
    for n in range(1, N + 1):
        levels[lev[n]].append(cnt[n])
    complete = K - 1          # levels whose nodes all have all their children below N
    print("c(1..40) =", c[1:41])
    print("level sizes:", [len(levels[k]) for k in range(min(complete, 24))])
    print("W_0..W_7:", ["".join(map(str, levels[k])) for k in range(8)])
    bad = [k for k in range(5, complete) if levels[k] != levels[k - 3] + levels[k - 1]]
    print("W_k = W_{k-3} W_{k-1} checked for k = 5..%d (labels up to %d): %s"
          % (complete - 1, sum(len(levels[k]) for k in range(complete)),
             "ALL OK" if not bad else "FAILS at %s" % bad))
    return not bad

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300000
    sys.exit(0 if main(N) else 1)
