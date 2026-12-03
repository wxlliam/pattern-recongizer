"""Sibling statements: for a classical pattern class Av(321) or Av(132) plus one
consecutive pattern tau (length 3 or 4): is total #fixed points == class size for all n<=NMAX?"""
import sys
from itertools import permutations
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 11

def av321(n):
    out = []
    def rec(p, used, M, lo):
        if len(p) == n: out.append(tuple(p)); return
        # record
        for v in range(M + 1, n + 1):
            p.append(v); used.add(v); rec(p, used, v, lo); used.discard(v); p.pop()
        # non-record: smallest unused, must be < M
        l = lo
        while l in used: l += 1
        if l < M:
            p.append(l); used.add(l); rec(p, used, M, l); used.discard(l); p.pop()
    rec([], set(), 0, 1); return out
def av132(n):
    # sigma = L n R with all of L > all of R, both 132-avoiding
    memo = {}
    def gen(vals):
        vals = tuple(vals)
        if vals in memo: return memo[vals]
        if not vals: return [()]
        m = len(vals); res = []
        for k in range(m):          # position of max
            left_vals = vals[m - 1 - k: m - 1]; right_vals = vals[: m - 1 - k]
            for L in gen(left_vals):
                for R in gen(right_vals):
                    res.append(L + (vals[-1],) + R)
        memo[vals] = res; return res
    return gen(range(1, n + 1))
def contains_classical(p, pat):
    from itertools import combinations
    k = len(pat); order = sorted(range(k), key=lambda i: pat[i])
    return any(all(p[idx[order[j]]] < p[idx[order[j+1]]] for j in range(k-1)) for idx in combinations(range(len(p)), k))
def matcher(pat):
    k = len(pat); order = sorted(range(k), key=lambda i: pat[i])
    def has(p):
        for i in range(len(p) - k + 1):
            if all(p[i + order[j]] < p[i + order[j+1]] for j in range(k-1)): return True
        return False
    return has
pats = [q for k in (3, 4) for q in permutations(range(1, k+1))]
for name, gen, base in (("321", av321, (3,2,1)), ("132", av132, (1,3,2))):
    for n in range(1, 8):   # sanity of the generators against the definition
        assert sorted(gen(n)) == sorted(p for p in permutations(range(1, n+1)) if not contains_classical(p, base))
    classes = {n: gen(n) for n in range(1, NMAX + 1)}
    print(f"=== classical {name}: sizes {[len(classes[n]) for n in range(1, NMAX+1)]}")
    tot = [sum(sum(1 for i, v in enumerate(p) if v == i + 1) for p in classes[n]) for n in range(1, NMAX + 1)]
    print(f"    no consecutive pattern: fixed points {tot}  equal={tot == [len(classes[n]) for n in range(1, NMAX+1)]}")
    for pat in pats:
        if contains_classical(pat, base):   # vacuous
            continue
        has = matcher(pat)
        cnt = []; fp = []
        for n in range(1, NMAX + 1):
            c = f = 0
            for p in classes[n]:
                if not has(p):
                    c += 1; f += sum(1 for i, v in enumerate(p) if v == i + 1)
            cnt.append(c); fp.append(f)
        eq = cnt == fp
        first = next((n + 1 for n in range(NMAX) if cnt[n] != fp[n]), None)
        print(f"    + consecutive {''.join(map(str, pat))}: {'EQUAL for all n<=%d' % NMAX if eq else 'fails first at n=%d (count %d, fixed %d)' % (first, cnt[first-1], fp[first-1])}   counts {cnt[:9]}")
