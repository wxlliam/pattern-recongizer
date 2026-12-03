"""3-noncrossing / 3-nonnesting set partitions of [n] with all blocks of size <= k, by brute force."""
import sys, itertools
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
def rgfs(n):
    def rec(w, mx):
        if len(w) == n: yield w; return
        for v in range(mx + 2): yield from rec(w + [v], max(mx, v))
    yield from rec([0], 0)
res = {}
for n in range(1, N + 1):
    cnt = {}
    for w in rgfs(n):
        last = {}; arcs = []; size = {}
        for i, v in enumerate(w):
            if v in last: arcs.append((last[v], i))
            last[v] = i; size[v] = size.get(v, 0) + 1
        mb = max(size.values()); arcs.sort()
        cr = ne = False
        for a, b, c in itertools.combinations(arcs, 3):
            if a[0] < b[0] < c[0] < a[1] < b[1] < c[1]: cr = True
            if a[0] < b[0] < c[0] < c[1] < b[1] < a[1]: ne = True
            if cr and ne: break
        for k in range(mb, 6):
            if not cr: cnt[("cr", k)] = cnt.get(("cr", k), 0) + 1
            if not ne: cnt[("ne", k)] = cnt.get(("ne", k), 0) + 1
    for key, v in cnt.items(): res.setdefault(key, []).append(v)
for key in sorted(res): print(key, res[key])
