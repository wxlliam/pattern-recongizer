# Rational-angle instances in the cyclotomic ring R = (Z/p^2)[x]/Phi_{2N}(x), zeta = x = exp(i pi/N).
# theta_j = pi a_j/N, gamma = pi g/N with a1+a2+g = N.  2i sin(pi a/N) = zeta^a - zeta^-a.
# u = sin^2(th2)/sin^2(gamma), v = sin^2(th1)/sin^2(gamma), sqrtD = s = 2i sin th1 sin th2 / sin gamma (up to sign).
# Prediction of proof.md (Theorem B): S_p(u,v) == phi(s)/s  (mod p^2) in R, phi: zeta -> zeta^p,
# which equals (D|p) in every component where D lies in Z_p.  Tested for every prime p not dividing 2N.
import sys, itertools
from sympy import cyclotomic_poly, Poly, symbols, primerange, n_order
x=symbols('x')
def mk(N,p):
    M=p*p
    phi=[int(c) for c in Poly(cyclotomic_poly(2*N,x),x).all_coeffs()][::-1]  # low->high, monic
    d=len(phi)-1
    def red(a):
        a=a[:]
        for i in range(len(a)-1,d-1,-1):
            c=a[i]%M
            if c:
                for j in range(d+1): a[i-d+j]=(a[i-d+j]-c*phi[j])%M
        a=a[:d]+[0]*(d-len(a))
        return [t%M for t in a[:d]]
    def mul(a,b):
        r=[0]*(2*d-1)
        for i,ai in enumerate(a):
            if ai:
                for j,bj in enumerate(b): r[i+j]+=ai*bj
        return red(r)
    def powr(a,e):
        r=[1]+[0]*(d-1)
        while e:
            if e&1: r=mul(r,a)
            a=mul(a,a); e>>=1
        return r
    f=n_order(p,2*N)
    def inv(a): return powr(a,p*(p**f-1)-1)
    def zpow(k):
        k%=2*N; a=[0]*(k+1); a[k]=1; return red(a+[0]*d)
    return M,d,mul,inv,zpow
def test(N,a1,a2,p):
    g=N-a1-a2
    M,d,mul,inv,zpow=mk(N,p)
    sub=lambda a,b:[(s-t)%M for s,t in zip(a,b)]
    add=lambda a,b:[(s+t)%M for s,t in zip(a,b)]
    sc=lambda k,a:[k*t%M for t in a]
    one=[1]+[0]*(d-1)
    def e(a,k=1): return sub(zpow(a*k),zpow(-a*k))   # 2i sin(pi a k/N)
    def uvs(k):
        ig=inv(e(g,k)); 
        u=mul(mul(e(a2,k),e(a2,k)),mul(ig,ig)); v=mul(mul(e(a1,k),e(a1,k)),mul(ig,ig))
        s=mul(mul(e(a1,k),e(a2,k)),ig)
        return u,v,s
    u,v,s=uvs(1)
    b=add(u,v); c=mul(u,v)
    bm1=sub(b,one); D=sub(mul(bm1,bm1),sc(4,c))
    assert D==mul(s,s), "D != s^2"
    dd=sub(mul(b,b),sc(4,c))
    t0,t1=one,b; S=add(t0,t1)
    for n in range(1,p-1):
        t2=sc(pow(n+1,-1,M),sub(sc(2*n+1,mul(b,t1)),sc(n,mul(dd,t0))))
        t0,t1=t1,t2; S=add(S,t2)
    _,_,sp=uvs(p)                       # phi(s): zeta -> zeta^p
    ok = mul(S,s)==sp
    rational = all(t==0 for t in b[1:]+c[1:])
    return ok, rational, S
if __name__=="__main__":
    P=int(sys.argv[1]); tot=0; bad=[]
    cases=[(5,1,1),(5,1,2),(7,1,2),(7,1,1),(7,2,3),(8,1,2),(8,1,3),(9,1,2),(9,2,3),(10,1,3),(11,1,3),(11,2,4),(12,1,2),(12,1,5),(13,1,3),(13,2,5),(15,1,4),(16,3,5),(20,3,7),(21,2,8),(24,5,7),(30,7,11)]
    for (N,a1,a2) in cases:
        nb=0;npr=0
        for p in primerange(3,P):
            if (2*N)%p==0: continue
            ok,rat,S=test(N,a1,a2,p); tot+=1; npr+=1
            if not ok: bad.append((N,a1,a2,p)); nb+=1
        print("N=%d angles pi*(%d,%d,%d)/N: primes tested %d, failures %d"%(N,a1,a2,N-a1-a2,npr,nb),flush=True)
    print("total",tot,"bad",bad)
