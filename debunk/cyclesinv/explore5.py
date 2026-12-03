"""Test H(a;i): rho' uniform in Av_r(S'), phi uniform in D_a (increasing on a+1..r). Marked strand i<=a.
T = cycle of i under (rho' o phi).  Is the law of (T cap [a], |T cap (a,r]|) the same as for phi uniform in S_r
 (i.e. |T| uniform on 1..r and T\{i} a uniform subset of the others)?"""
import sys
from itertools import permutations
from math import comb
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from explore1 import gen

R=int(sys.argv[1])
for r in range(2,R+1):
    byS=defaultdict(list)
    for w,b in gen(r):
        byS[tuple(len(t) for t in b)].append(w)
    for a in range(1,r+1):
        phis=[ph for ph in permutations(range(1,r+1)) if all(ph[i]<ph[i+1] for i in range(a,r-1))]
        res={}
        for i in range(1,a+1):
            ok=True
            for S,ws in byS.items():
                c=Counter()
                for w in ws:
                    for ph in phis:
                        comp=[w[ph[k]-1] for k in range(r)]
                        T=set(); j=i
                        while j not in T:
                            T.add(j); j=comp[j-1]
                        key=(frozenset(t for t in T if t<=a), sum(1 for t in T if t>a))
                        c[key]+=1
                tot=len(ws)*len(phis)
                # expected: P(T = given set of size s) = 1/(r*C(r-1,s-1))
                for (old,k),v in c.items():
                    s=len(old)+k
                    exp=Fr(comb(r-a,k),r*comb(r-1,s-1))
                    if Fr(v,tot)!=exp: ok=False
                # also check missing keys count: total prob sums to 1 automatically if all present match and sum=1
                if sum(Fr(comb(r-a,k),r*comb(r-1,len(old)+k-1)) for (old,k) in c)!=1: ok=False
            res[i]=ok
        print("r=%d a=%d  H(a;i) for i=1..a:"%(r,a),res)
