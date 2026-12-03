"""Independent brute force for S3-0001 (debunker's own code, written from the formal statement).

Av_n(23-1, 32-1): no positions i, i+1, k (i+1<k) with s[k] < min(s[i], s[i+1]).
Filter over ALL permutations (itertools) -- no use of block structure -- and
tabulate cycle types.
"""
import sys
from itertools import permutations
from collections import Counter


def in_class(s):
    n = len(s)
    # suffix minima
    sufmin = [0] * (n + 1)
    sufmin[n] = n + 1
    for i in range(n - 1, -1, -1):
        sufmin[i] = min(s[i], sufmin[i + 1])
    for i in range(n - 2):
        if sufmin[i + 2] < min(s[i], s[i + 1]):
            return False
    return True


def cycle_type(s):
    n = len(s)
    seen = [False] * n
    ct = []
    for i in range(n):
        if not seen[i]:
            j = i
            L = 0
            while not seen[j]:
                seen[j] = True
                j = s[j] - 1
                L += 1
            ct.append(L)
    return tuple(sorted(ct, reverse=True))


def main(N):
    for n in range(1, N + 1):
        c = Counter()
        tot = 0
        for s in permutations(range(1, n + 1)):
            if in_class(s):
                tot += 1
                c[cycle_type(s)] += 1
        ncyc = Counter()
        for t, v in c.items():
            ncyc[len(t)] += v
        fix = Counter()
        print(n, "total", tot, "n-cycles", c.get((n,), 0), "by #cycles", sorted(ncyc.items()))
        if n <= 7:
            print("   types", sorted(c.items()))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 9)
