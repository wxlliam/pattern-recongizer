# Verify the general mod p^2 formula (proof.md, Theorem A):
#   S_p(b,c) := sum_{n<p} T_n(b,c) == u_p(b-1,c) + p*sum_{n=1}^{p-1} u_n(b-1,c) V_{p-n}(b,c)/n   (mod p^2)
# for ALL b,c mod p^2 (small p) and random b,c (larger p).  u_n = Lucas U-sequence, V_m(b,c)=u^m+v^m.
import random, sys
from sympy import primerange
def S_rec(b,c,p):
    M=p*p; d=(b*b-4*c)%M
    t0,t1=1,b%M; s=(t0+t1)%M
    for n in range(1,p-1):
        t2=((2*n+1)*b*t1-n*d*t0)*pow(n+1,-1,M)%M
        t0,t1=t1,t2; s=(s+t2)%M
    return s
def rhs(b,c,p):
    M=p*p
    U=[0,1]
    for n in range(2,p+1): U.append(((b-1)*U[-1]-c*U[-2])%M)
    V=[2,b%M]
    for n in range(2,p+1): V.append((b*V[-1]-c*V[-2])%M)
    corr=sum(U[n]*V[p-n]*pow(n,-1,p) for n in range(1,p))%p
    return (U[p]+p*corr)%M
if __name__=="__main__":
    bad=0;tot=0
    for p in (3,5,7,11,13):
        M=p*p
        for b in range(M):
            for c in range(M):
                tot+=1
                if S_rec(b,c,p)!=rhs(b,c,p): bad+=1
    print("exhaustive p in 3..13: pairs",tot,"mismatches",bad)
    random.seed(1); bad=0;tot=0
    for p in primerange(17,700):
        for _ in range(6):
            b=random.randrange(p*p); c=random.randrange(p*p); tot+=1
            if S_rec(b,c,p)!=rhs(b,c,p): bad+=1
    print("random, 17<=p<700: pairs",tot,"mismatches",bad)
