"""Second method for the number of n-cycles in Av_n(23-1,32-1): transfer DP on (p, a).

State after the first p positions are filled by whole blocks (no cycle closed so far):
  a = number of unused values <= p  (= number of non-trivial open paths).
By the exchangeability of the labels > p (see proof.md, Lemma 2 and its remark) the set C of unused values > p is a uniform
(r-a)-subset of {p+1..n} (r = n-p) and the path map A -> B is a uniform bijection, so the number of ways to extend
by one block depends only on (p, a).  T[p][a] = number of (block structure prefix, x-choices) reaching (p,a), an exact rational
computation that must come out integral.  Transitions were derived by a full case analysis (BB/BC/CB/CC), independently of the
short argument in proof.md.  This is NOT an independent proof-free check (it uses the exchangeability lemma), but it is a
different computation from the enumeration in cyc.c and it agrees with it for n <= 21.
"""
import sys
from fractions import Fraction as Fr
from collections import defaultdict

def invol(N):
    I=[1,1]
    for n in range(2,N+1): I.append(I[-1]+(n-1)*I[-2])
    return I

def ncycles(n):
    if n==1: return 1
    if n==2: return 1
    T=[defaultdict(Fr) for _ in range(n+1)]
    T[2][1]=Fr(n-2)            # first block [x,1], x != 2
    total=Fr(0)
    for p in range(2,n):
        r=n-p
        for a,t in T[p].items():
            if t==0: continue
            c=r-a
            # singleton block
            if r==1:
                if a==1: total+=t
            else:
                T[p+1][a-1]+=t*Fr(a-1,r)
                T[p+1][a]+=t*Fr(c,r)
            # 2-block
            if r==2:
                total+=t*Fr(1,2)
            elif r>2:
                d=Fr(1,r*(r-1))
                pBB=a*(a-1)*d; pBC=a*c*d; pCC=c*(c-1)*d
                T[p+2][a-2]+=t*pBB*(a-1)*Fr(a-2,a)
                T[p+2][a-1]+=t*pBB*c*Fr(a-1,a)
                T[p+2][a-1]+=t*pBC*(a-1)*Fr(a-1,a)
                T[p+2][a-1]+=t*pBC*Fr(a-1,a)
                T[p+2][a]+=t*pBC*(c-1)
                T[p+2][a-1]+=t*pBC*(a-1)*Fr(a-1,a)
                T[p+2][a]+=t*pBC*(c-1)*Fr(a-1,a)
                T[p+2][a]+=t*pCC*a
                T[p+2][a+1]+=t*pCC*(c-2)
    for p in range(2,n):
        for a,t in T[p].items(): assert t.denominator==1 and t>=0, (n,p,a,t)
    assert total.denominator==1
    return int(total)

if __name__=="__main__":
    N=int(sys.argv[1])
    I=invol(N)
    ok=True
    for n in range(3,N+1):
        v=ncycles(n)
        if v!=I[n-2]: ok=False; print("MISMATCH",n,v,I[n-2])
        if n<=24 or n==N: print(n,v,v==I[n-2])
    print("all equal to I(n-2) for 3<=n<=%d:"%N,ok)
