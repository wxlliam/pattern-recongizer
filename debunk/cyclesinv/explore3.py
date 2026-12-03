"""Test G(a): rho' uniform in Av_r with structure S', phi uniform among permutations of [r] increasing on {a+1..r}.
Is the length of the cycle of (rho' o phi) containing 1 uniform on 1..r ?  Also: is P(rho' o phi is an r-cycle) = 1/r ?"""
import sys
from itertools import permutations
from collections import Counter, defaultdict
from explore1 import gen

def len1(w):
    j=0; L=0
    while True:
        j=w[j]-1; L+=1
        if j==0: return L

R=int(sys.argv[1])
for r in range(1,R+1):
    byS=defaultdict(list)
    for w,b in gen(r):
        byS[tuple(len(t) for t in b)].append(w)
    for a in range(0,r+1):
        phis=[ph for ph in permutations(range(1,r+1)) if all(ph[i]<ph[i+1] for i in range(a,r-1))]
        bad=[]; badc=[]
        for S,ws in byS.items():
            c=Counter()
            for w in ws:
                for ph in phis:
                    comp=tuple(w[ph[i]-1] for i in range(r))   # (rho o phi)(i)
                    c[len1(comp)]+=1
            tot=len(ws)*len(phis)
            if any(c[l]*r!=tot for l in range(1,r+1)): bad.append((S,dict(c)))
            if c[r]*r!=tot: badc.append(S)
        print("r=%d a=%d: uniform len(1) for all S': %s ; P(r-cycle)=1/r for all S': %s"%(r,a,not bad,not badc), bad[:2] if bad else "")
