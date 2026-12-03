# Does the claim split?  O(n)=sum over odd entries, E(n)=sum over even entries of C(n,k)^(2m).
from math import comb
def v2(x): return (x & -x).bit_length()-1 if x else 999
bo=be=0; mine=999
for n in range(0,600):
    row=[comb(n,k) for k in range(n+1)]; s=bin(n).count('1')
    for m in (1,2,3,4,5,6,7,8,50):
        O=sum(x**(2*m) for x in row if x&1); E=sum(x**(2*m) for x in row if not x&1)
        if v2(O)!=s: bo+=1
        if v2(E)<s+1: be+=1
        mine=min(mine,v2(E)-s)
print("odd-part v2 != s:",bo," even-part v2 < s+1:",be," min excess of even part:",mine)
# special n, huge exponents (exact integers)
import random
random.seed(1)
bad=0
for a in range(1,12):
    for n in (2**a-1,2**a,2**a+1,2**a-2, 3*2**a, 2**a+2**(a//2)):
        row=[comb(n,k) for k in range(n+1)]; s=bin(n).count('1')
        for r in (2,6,10,12,100,128,1024,2**20+2, 2*3**7, 2*random.randrange(1,10**6)):
            M=1<<(s+8)
            S=sum(pow(x,r,M) for x in row)%M
            if v2(S)!=s: bad+=1; print("FAIL",n,r)
print("special-case failures:",bad)
