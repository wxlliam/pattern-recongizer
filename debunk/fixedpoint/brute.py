"""Attack 1a: brute force straight from the definition (no structure used).
C_n = perms of [n] avoiding classical 321 and consecutive 132.
Prints n, |C_n|, total fixed points, and fixed points by position.
Also sibling classes."""
import sys
from itertools import permutations

def has_classical_321(p):
    n = len(p)
    for i in range(n):
        for j in range(i+1, n):
            if p[i] > p[j]:
                for k in range(j+1, n):
                    if p[j] > p[k]:
                        return True
    return False

def has_classical(p, pat):
    from itertools import combinations
    k = len(pat)
    order = sorted(range(k), key=lambda i: pat[i])
    for idx in combinations(range(len(p)), k):
        vals = [p[i] for i in idx]
        if all(vals[order[t]] < vals[order[t+1]] for t in range(k-1)):
            return True
    return False

def has_consec(p, pat):
    k = len(pat)
    order = sorted(range(k), key=lambda i: pat[i])
    for i in range(len(p)-k+1):
        w = p[i:i+k]
        if all(w[order[t]] < w[order[t+1]] for t in range(k-1)):
            return True
    return False

def main(N):
    cons = [(1,2,3),(1,3,2),(2,1,3),(2,3,1),(3,1,2),(3,2,1)]
    for n in range(1, N+1):
        res = {c: [0, 0, [0]*n] for c in cons}
        av321 = [0, 0]; av132 = [0, 0]
        for p in permutations(range(1, n+1)):
            fp = [i for i in range(n) if p[i] == i+1]
            if not has_classical(p, (1,3,2)):
                av132[0] += 1; av132[1] += len(fp)
            if has_classical_321(p):
                continue
            av321[0] += 1; av321[1] += len(fp)
            for c in cons:
                if not has_consec(p, c):
                    r = res[c]
                    r[0] += 1; r[1] += len(fp)
                    for i in fp: r[2][i] += 1
        print(f"n={n} Av(321): {av321}  Av(132): {av132}")
        for c in cons:
            r = res[c]
            print(f"   321 + consec {''.join(map(str,c))}: count={r[0]} fp={r[1]} bypos={r[2]}")
        sys.stdout.flush()

main(int(sys.argv[1]) if len(sys.argv) > 1 else 9)
