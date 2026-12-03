# Independent check of S5-0001: sum_{n<p} T_n(b,c) == (D|p) mod p^2, D=(b-1)^2-4c.
# Method A: three-term recurrence (n+1)T_{n+1}=(2n+1)b T_n - n(b^2-4c)T_{n-1} mod p^2.
# Method B (cross-check, small p): exact rational [t^n](t^2+bt+c)^n via Fraction.
import sys
from fractions import Fraction as F
from sympy import primerange

def leg(a,p):
    a%=p
    if a==0: return 0
    return 1 if pow(a,(p-1)//2,p)==1 else -1

def S_rec(bn,bd,cn,cd,p):
    M=p*p
    b=bn*pow(bd,-1,M)%M; c=cn*pow(cd,-1,M)%M
    d=(b*b-4*c)%M
    t0,t1=1,b
    s=(t0+t1)%M
    for n in range(1,p-1):
        t2=((2*n+1)*b*t1-n*d*t0)*pow(n+1,-1,M)%M
        t0,t1=t1,t2
        s=(s+t2)%M
    return s

def T_exact(n,b,c):
    from math import comb
    return sum(comb(n,2*k)*comb(2*k,k)*b**(n-2*k)*c**k for k in range(n//2+1))

def S_exact(b,c,p):
    s=sum(T_exact(n,b,c) for n in range(p))
    M=p*p
    return s.numerator*pow(s.denominator,-1,M)%M

inst=[(2,1,1,1),(1,1,1,4),(2,3,1,9),(3,1,2,1),(4,1,3,1),(7,1,12,1),(5,3,4,9),(2,1,1,2),(4,3,1,9),(1,1,1,16),(1,1,1,8),(1,1,3,16)]
if __name__=="__main__":
    N=int(sys.argv[1])
    # cross-check methods
    for (bn,bd,cn,cd) in inst:
        for p in (5,7,11,13):
            if (bd*cd)%p==0: continue
            assert S_rec(bn,bd,cn,cd,p)==S_exact(F(bn,bd),F(cn,cd),p),(bn,bd,cn,cd,p)
    print("methods agree")
    for (bn,bd,cn,cd) in inst:
        fails=[];tested=0;skipped=[]
        for p in primerange(3,N):
            Dn=(bn*cd-bd*cd)**2*cd-4*cn*bd*bd*cd*cd  # D * bd^2 cd^3 ... sign-safe below
            D=F(bn,bd); D=(D-1)**2-4*F(cn,cd)
            if bd%p==0 or cd%p==0 or cn%p==0 or D.numerator%p==0 or D.denominator%p==0:
                skipped.append(p); continue
            l=leg(D.numerator*D.denominator,p)
            s=S_rec(bn,bd,cn,cd,p); tested+=1
            if (s-l)%(p*p)!=0: fails.append(p)
        print((bn,bd,cn,cd),"D=",D,"tested",tested,"skipped",skipped,"fails",fails[:30],len(fails))
