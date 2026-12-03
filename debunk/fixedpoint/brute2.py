"""Attack 1a': definition-level DFS (prune as soon as a prefix contains a classical 321
or a consecutive 132; both tests done naively on the prefix, no structure theory).
Prints n, |C_n|, total fixed points, by-position vector."""
import sys
def run(n):
    cnt = 0; bypos = [0]*n
    p = []; used = [False]*(n+1)
    def ok_new():
        m = len(p); z = p[-1]
        # consecutive 132 on last three
        if m >= 3 and p[-3] < z < p[-2]:
            return False
        # classical 321 ending at z: exists i<j<m-1 with p[i]>p[j]>z
        best = 0
        for j in range(m-1):
            if p[j] > z and best > p[j]:
                return False
            if p[j] > best: best = p[j]
        return True
    def rec():
        nonlocal cnt
        if len(p) == n:
            cnt += 1
            for i in range(n):
                if p[i] == i+1: bypos[i] += 1
            return
        for v in range(1, n+1):
            if not used[v]:
                p.append(v); used[v] = True
                if ok_new(): rec()
                p.pop(); used[v] = False
    rec()
    return cnt, bypos
N = int(sys.argv[1])
for n in range(1, N+1):
    c, b = run(n)
    print(n, c, sum(b), "EQUAL" if c == sum(b) else "DIFFERENT", b, flush=True)
