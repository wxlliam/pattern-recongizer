# Attack 3, local OEIS snapshot: every sequence involved, with shifts/transforms.
import sys
sys.path.insert(0, '.')
from math import isqrt
from hunter.prior_art import oeis
C = 'S4-0002'
def gen(s, t, u, seed, N):
    a = [0] + list(seed)
    for n in range(len(seed) + 1, N + 1):
        a.append(a[a[n - s]] + a[n - t - a[n - u]])
    return a[1:]
a = gen(3, 1, 2, [2, 2, 2], 80)
assert a == [2 * (n - isqrt(n * n // 2)) for n in range(1, 81)]
b = [v // 2 for v in a]
seqs = {
 'a(n) (the sequence)': a,
 'a(n)/2 = n-floor(n/sqrt2)': b,
 'first differences of a/2 (0/1 word)': [b[i + 1] - b[i] for i in range(len(b) - 1)],
 'floor(n/sqrt2)': [isqrt(n * n // 2) for n in range(1, 81)],
 'positions where a/2 increases': [n for n in range(2, 81) if b[n - 1] > b[n - 2]],
 'run lengths of a': None,
 'm1 = a(n-3) index': [a[n - 4] for n in range(4, 60)],
 'm2 = n-1-a(n-2) index': [n - 1 - a[n - 3] for n in range(4, 60)],
 'n - a(n)': [n - a[n - 1] for n in range(1, 81)],
 'golden sibling (2,1,1) seed 1,1': gen(2, 1, 1, [1, 1], 80),
 'golden sibling (3,0,1) seed 1,1,1': gen(3, 0, 1, [1, 1, 1], 80),
 'golden sibling (2,1,2) seed 1,2': gen(2, 1, 2, [1, 2], 80),
 'dilation (6,2,4) seed 4^6': gen(6, 2, 4, [4] * 6, 80),
 'cubic sibling (2,1,1) seed 1,1,1': gen(2, 1, 1, [1, 1, 1], 80),
 '(4,2,2) seed 2^4': gen(4, 2, 2, [2] * 4, 80),
}
rl = []; cur = 1
for i in range(1, len(a)):
    if a[i] == a[i - 1]: cur += 1
    else: rl.append(cur); cur = 1
seqs['run lengths of a'] = rl
for k, s in seqs.items():
    r = oeis.lookup_local(s[:40], candidate=C, note='debunk sqrt2nest ' + k)
    print(k, s[:24])
    print('   qid', r['qid'], '->', [(h[0], h[1][:90], h[2]) for h in r['hits'][:8]])
