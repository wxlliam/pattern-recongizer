"""S4-0001: a two-fold nested recurrence generates the mirror images of Hofstadter's G, H, ... trees.

Claim.  Fix r >= 2.
  F_r(0) = 0, F_r(n) = n - F_r(F_r(...F_r(n-1)...))  (r nested calls; r = 2 is Hofstadter's G, r = 3 is H).
  Tree T_r: nodes 1, 2, 3, ...; root 1; the parent of n >= 2 is F_r(n).  F_r is nondecreasing, so every
  level (set of nodes at a given depth) is an interval of consecutive labels.
  Mirror: mir(n) = s + e - n where [s, e] is the level containing n.  flipF_r(1) = 1 and
  flipF_r(m) = mir(F_r(mir(m))) for m >= 2 (the parent function of the left-right mirrored tree relabelled
  level by level, left to right; r = 2 is OEIS A123070, r = 3 is OEIS A154951).
  b_r(i) = i for 1 <= i <= r, and b_r(n) = b_r(b_r(n-2)) + b_r(n-1-b_r(n-2)) for n > r.
Then b_r(n) = flipF_r(n+2) - 1 for all n >= 1.
Equivalently g = flipF_r satisfies g(n) = g(g(n-2)+1) + g(n-g(n-2)) - 1 for n >= r+3: the same recurrence
for every r, only the r initial values differ.

Usage: python check_S4-0001.py [N=300000] [R=8]      (pure Python; areas/recurrences/flipcmp.c is the fast version:
       gcc -O2 -o flipcmp flipcmp.c && ./flipcmp 30000000 16)
"""
import sys

def F_seq(r, N):
    f = [0] * (N + 1)
    for n in range(1, N + 1):
        x = n - 1
        for _ in range(r):
            x = f[x]
        f[n] = n - x
    return f

def flip_seq(f, N):
    lev = [0] * (N + 1)
    start, end = {0: 1}, {0: 1}
    for n in range(2, N + 1):
        lev[n] = lev[f[n]] + 1
        start.setdefault(lev[n], n)
        end[lev[n]] = n
    lim = start[max(start)] - 1          # last node of the last complete level
    mir = lambda n: start[lev[n]] + end[lev[n]] - n
    g = [0, 1] + [mir(f[mir(m)]) for m in range(2, lim + 1)]
    return g, lim

def b_seq(r, N):
    b = [0] + list(range(1, r + 1))
    for n in range(r + 1, N + 1):
        b.append(b[b[n - 2]] + b[n - 1 - b[n - 2]])
    return b

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300000
    R = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    ok = True
    for r in range(2, R + 1):
        f = F_seq(r, N)
        g, lim = flip_seq(f, N)
        b = b_seq(r, lim)
        bad = next((n for n in range(1, lim - 1) if b[n] != g[n + 2] - 1), None)
        rec = next((n for n in range(r + 3, lim + 1) if g[n] != g[g[n - 2] + 1] + g[n - g[n - 2]] - 1), None)
        ok &= bad is None and rec is None
        print(f"r={r}: flipF_r(1..25) = {g[1:26]}")
        print(f"      b_r(1..25)     = {b[1:26]}")
        print(f"      b_r(n) = flipF_r(n+2)-1 for n = 1..{lim-2}: first failure {bad};"
              f" recurrence for flipF_r on n = {r+3}..{lim}: first failure {rec}")
    print("ALL OK" if ok else "FAILED")

if __name__ == "__main__":
    main()
