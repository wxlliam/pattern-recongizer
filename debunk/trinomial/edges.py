# Edge / sibling tests for S5-0001.
import sys, random, math
from fractions import Fraction as F
from sympy import primerange, primitive_root
from formula_check import S_rec
from own_check import leg
def Sfrac(b,c,p):
    M=p*p
    return S_rec(b.numerator*pow(b.denominator,-1,M)%M, c.numerator*pow(c.denominator,-1,M)%M, p)
def admissible(b,c,p):
    D=(b-1)**2-4*c
    return not(b.denominator%p==0 or c.denominator%p==0 or c.numerator%p==0 or D.numerator%p==0 or D.denominator%p==0)
def holds(b,c,primes):
    D=(b-1)**2-4*c
    for p in primes:
        if not admissible(b,c,p): continue
        if (Sfrac(b,c,p)-leg(D.numerator*D.denominator,p))%(p*p): return p
    return None
# (1) split-prime embeddings for irrational instances, large p: p == 1 mod 2N, zeta in Z/p^2 of exact order 2N
print("(1) embeddings into Z_p at primes p == 1 (mod 2N), 6000 < p < 14000")
for (N,a1,a2) in [(7,1,2),(9,1,2),(11,1,3),(13,2,5),(5,1,1),(8,1,2),(17,3,5)]:
    g=N-a1-a2; t=0; bad=[]
    for p in primerange(6000,14000):
        if p%(2*N)!=1: continue
        M=p*p; r=primitive_root(p)
        z=pow(r,p*(p-1)//(2*N),M)          # Teichmuller lift of an element of order 2N
        assert pow(z,N,M)==M-1
        e=lambda a:(pow(z,a,M)-pow(z,-a,M))%M
        ig=pow(e(g),-1,M)
        u=e(a2)**2*ig*ig%M; v=e(a1)**2*ig*ig%M
        b=(u+v)%M; c=u*v%M; D=((b-1)**2-4*c)%M
        t+=1
        if (S_rec(b,c,p)-leg(D,p))%M: bad.append(p)
    print("  N=%d (%d,%d,%d): primes %d, failures %s"%(N,a1,a2,g,t,bad))
# (2) negative control for the same code path: perturb u by p (same residue mod p)
N,a1,a2=7,1,2; g=4; bad=0;t=0
for p in primerange(29,3000):
    if p%14!=1: continue
    M=p*p; z=pow(primitive_root(p),p*(p-1)//14,M); e=lambda a:(pow(z,a,M)-pow(z,-a,M))%M
    ig=pow(e(g),-1,M); u=(e(a2)**2*ig*ig+p)%M; v=e(a1)**2*ig*ig%M
    b=(u+v)%M; c=u*v%M; D=((b-1)**2-4*c)%M; t+=1
    if (S_rec(b,c,p)-leg(D,p))%M: bad+=1
print("(2) control u -> u+p (N=7): primes %d, congruence FAILS at %d of them"%(t,bad))
# (3) siblings: only the angle gamma rational, i.e. (b-1)^2/c in {0,1,2,3} but (b,c) not in the list
P=list(primerange(5,200))
print("(3) siblings with (b-1)^2 = k c only (Lucas term u_{p-(D|p)}(b-1,c) vanishes) : first failing prime")
for (b,c) in [(F(3),F(4)),(F(5),F(16)),(F(3),F(4,3)),(F(5),F(8)),(F(1),F(1)),(F(1),F(1,2)),(F(1),F(1,3)),(F(3,2),F(1,4)),(F(4),F(9)),(F(1),F(-1)),(F(1),F(1,12))]:
    print("   (b,c)=(%s,%s)  first failure at p=%s"%(b,c,holds(b,c,P)))
# (4) blind scan reproduction: all rationals of height <= H
H=int(sys.argv[1]) if len(sys.argv)>1 else 12
rats=sorted({F(n,d) for d in range(1,H+1) for n in range(-H,H+1) if math.gcd(n,d)==1})
P1=list(primerange(5,24)); P2=list(primerange(24,400))
surv=[];cnt=0
for b in rats:
    for c in rats:
        if c==0 or (b-1)**2-4*c==0: continue
        cnt+=1
        if sum(admissible(b,c,p) for p in P1)<3: 
            pass
        if holds(b,c,P1) is None and holds(b,c,P2) is None: surv.append((str(b),str(c)))
print("(4) blind scan, heights <= %d: %d pairs (b,c); survivors of all admissible primes 5..400:"%(H,cnt))
print("   ",surv)
