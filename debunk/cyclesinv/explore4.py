"""Is P(u in cycle of 1) = 1/2 for each individual u>=3 and each S?  And P(U subset cyc(1)) = 1/(|U|+1) for each U?"""
import sys
from itertools import combinations
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from explore1 import gen
n=int(sys.argv[1])
W=Counter(); cnt=defaultdict(Counter)
for w,b in gen(n):
    S=tuple(len(t) for t in b)
    if S[0]!=2: continue
    W[S]+=1
    cyc=set(); j=1
    while j not in cyc:
        cyc.add(j); j=w[j-1]
    rest=tuple(sorted(cyc-{1,2}))
    for k in (1,2):
        for U in combinations(rest,k): cnt[S][U]+=1
dev1=Counter(); dev2=Counter()
for S in W:
    for u in range(3,n+1):
        dev1[Fr(cnt[S][(u,)],W[S])]+=1
    for U in combinations(range(3,n+1),2):
        dev2[Fr(cnt[S][U],W[S])]+=1
print("n",n,"singletons: distribution of P(u in cyc(1)) over (S,u):",sorted(dev1.items())[:12])
print("pairs:",sorted(dev2.items())[:12])
for S in list(W)[:6]:
    print(S,[str(Fr(cnt[S][(u,)],W[S])) for u in range(3,n+1)])
