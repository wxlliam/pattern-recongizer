import sys
sys.path.insert(0, 'debunk/ascentsyt'); sys.path.insert(0, '.')
from attack1 import a_dp
from fractions import Fraction
N = 300
b = a_dp(N, cons=0)            # 02-1 only, b[n-1] = count for length n
# A108304 by the Bousquet-Melou--Xin recurrence quoted in the OEIS entry (offset 0, a(0)=a(1)=1):
A = [1, 1]
for n in range(0, N):
    v = Fraction(-(9*n*n+27*n)*A[n] - (-10*n*n-64*n-84)*A[n+1], n*n+13*n+42)
    assert v.denominator == 1; A.append(int(v))
print("A108304 recurrence:", A[:12])
print("02-1-avoiding ascent sequences == A108304 for 1<=n<=%d:" % N, all(b[n-1] == A[n] for n in range(1, N+1)))
# refined claim a(n,k) = C(n,2k) (C_k C_{k+2} - C_{k+1}^2) via a DP that also tracks the number of ascents
from math import comb
from collections import defaultdict
def cat(i): return comb(2*i, i)//(i+1)
cur = {(0, 1, 0, 0): 1}; ok = True
for n in range(1, 41):
    by = defaultdict(int)
    for (u, d, f, k), c in cur.items(): by[k] += c
    for k in range(n//2+2):
        if by[k] != comb(n, 2*k)*(cat(k)*cat(k+2)-cat(k+1)**2): ok = False
    nxt = defaultdict(int)
    for (u, d, f, k), c in cur.items():
        for j in range(u+1): nxt[(u-j, d+j, 0, k)] += c
        if not f:
            for dd in range(1, d+1): nxt[(u+1, dd, 1, k+1)] += c
    cur = nxt
print("refined: #(length n, k ascents) == C(n,2k)(C_k C_{k+2}-C_{k+1}^2) for n<=40, all k:", ok)
from hunter.prior_art import oeis
for name, s in [('0123c+02-1', [1,2,5,14,46,165,634,2597,11143,49745,229853,1092883,5328197]),
                ('01234c+02-1', [1,2,5,15,51,195,809,3585,16758,81956,416049,2180554]),
                ('012c only', [1,2,4,10,27,84,285,1077,4415,19754,95097,492900]),
                ('012c+20-1', [1,2,4,10,27,82,268,942,3505,13715,56010]),
                ('012c+12-0', [1,2,4,10,26,76,236,794,2834,10758,43036]),
                ('cores U_k', [1,3,14,84,594,4719,40898])]:
    r = oeis.lookup_local(s, candidate='S3-0051', note='debunk ascentsyt sibling ' + name)
    print(name, '->', [h[:2] for h in r['hits'][:4]], r['qid'])
