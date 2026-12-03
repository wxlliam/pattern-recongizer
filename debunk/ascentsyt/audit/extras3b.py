"""Referee: Remark 2 of proof 3 - set partitions of [9] with blocks of size <= 3, 3-noncrossing / 3-nonnesting."""
from itertools import combinations
def setparts(n):
    def rec(i, blocks):
        if i > n: yield [tuple(b) for b in blocks]; return
        for b in blocks:
            b.append(i); yield from rec(i + 1, blocks); b.pop()
        blocks.append([i]); yield from rec(i + 1, blocks); blocks.pop()
    yield from rec(1, [])
def arcs(p):
    return sorted((b[i], b[i + 1]) for b in p for i in range(len(b) - 1))
def has3(a, nest):
    for x, y, z in combinations(a, 3):       # sorted by left endpoint
        if nest:
            if x[0] < y[0] < z[0] < z[1] < y[1] < x[1]: return True
        else:
            if x[0] < y[0] < z[0] < x[1] < y[1] < z[1]: return True
    return False
for n in range(1, 10):
    nc_all = nn_all = nc3 = nn3 = nc2 = nn2 = 0
    for p in setparts(n):
        a = arcs(p); mx = max(len(b) for b in p)
        c = not has3(a, False); d = not has3(a, True)
        nc_all += c; nn_all += d
        if mx <= 3: nc3 += c; nn3 += d
        if mx <= 2: nc2 += c; nn2 += d
    print(f"n={n}: 3-noncrossing all={nc_all} 3-nonnesting all={nn_all} | blocks<=3: {nc3} / {nn3} | blocks<=2: {nc2} / {nn2}")
