# Does the distribution of (multiset of maximal increasing-run lengths) on 02-1-avoiding ascent sequences
# equal the distribution of (multiset of block sizes) on 3-noncrossing / 3-nonnesting set partitions?
import sys
from collections import Counter
def asc_avoid(n):
    def rec(w, asc):
        if len(w) == n: yield tuple(w); return
        for v in range(asc+2):
            # 02-1 check: v strictly inside an earlier ascent interval (excluding the pair ending at last letter? no: k>i+1 so pair (len-2,len-1) allowed too)
            if any(w[i] < v < w[i+1] for i in range(len(w)-1)): continue
            w.append(v); yield from rec(w, asc + (v > w[-2])); w.pop()
    yield from rec([0], 0)
def runs(w):
    out = []; r = 1
    for i in range(1, len(w)):
        if w[i] > w[i-1]: r += 1
        else: out.append(r); r = 1
    out.append(r); return tuple(sorted(out))
def setparts(n):
    def rec(i, blocks):
        if i > n: yield [list(b) for b in blocks]; return
        for b in blocks:
            b.append(i); yield from rec(i+1, blocks); b.pop()
        blocks.append([i]); yield from rec(i+1, blocks); blocks.pop()
    yield from rec(1, [])
def arcs(p): return [(b[t], b[t+1]) for b in p for t in range(len(b)-1)]
def has3cross(A):
    A = sorted(A)
    for x in range(len(A)):
        for y in range(x+1, len(A)):
            if A[x][0] < A[y][0] < A[x][1] < A[y][1]:
                for z in range(y+1, len(A)):
                    if A[y][0] < A[z][0] < A[x][1] and A[y][1] < A[z][1]: return True
    return False
def has3nest(A):
    A = sorted(A)
    for x in range(len(A)):
        for y in range(x+1, len(A)):
            if A[x][0] < A[y][0] and A[y][1] < A[x][1]:
                for z in range(y+1, len(A)):
                    if A[y][0] < A[z][0] and A[z][1] < A[y][1]: return True
    return False
N = int(sys.argv[1])
for n in range(1, N+1):
    R = Counter(runs(w) for w in asc_avoid(n))
    C = Counter(); Ne = Counter()
    for p in setparts(n):
        A = arcs(p); key = tuple(sorted(len(b) for b in p))
        if not has3cross(A): C[key] += 1
        if not has3nest(A): Ne[key] += 1
    print(n, sum(R.values()), 'runs==blocks(3-noncrossing):', R == C, ' runs==blocks(3-nonnesting):', R == Ne, ' NC==NN:', C == Ne)
    if n <= 6 and R != C: print('   R', sorted(R.items())); print('   C', sorted(C.items())); print('   N', sorted(Ne.items()))
print('diff at n=%d (type: runs, NC blocks, NN blocks):' % N)
for k in sorted(set(R) | set(C) | set(Ne)):
    if not (R[k] == C[k] == Ne[k]): print('  ', k, R[k], C[k], Ne[k])
for r in range(1, N+1):
    print('max<=%d:' % r, sum(v for k, v in R.items() if max(k) <= r), sum(v for k, v in C.items() if max(k) <= r), sum(v for k, v in Ne.items() if max(k) <= r))
print('by number of runs/blocks:')
for b in range(1, N+1):
    print('  ', b, sum(v for k, v in R.items() if len(k) == b), sum(v for k, v in C.items() if len(k) == b), sum(v for k, v in Ne.items() if len(k) == b))
