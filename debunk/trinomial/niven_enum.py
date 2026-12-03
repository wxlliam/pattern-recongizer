# Which rational-angle triangles give rational (b,c)?  Lemma (proof.md): then 4 sin^2(gamma) in {1,2,3,4} and
# cos(2 theta_j) has degree <= 2, so all angles are multiples of pi/120.  Enumerate exactly that grid (and pi/240, pi/420 as sanity).
from mpmath import mp, sin, pi, mpf
from fractions import Fraction as F
mp.dps=40
def rat(x):
    f=F(float(x)).limit_denominator(2000)
    return f if abs(mpf(f.numerator)/f.denominator-x)<mpf(10)**(-25) else None
for N in (120,240,420):
    found=set()
    s2=[sin(pi*a/N)**2 for a in range(N+1)]
    for a1 in range(1,N):
        for a2 in range(a1,N-a1):
            g=N-a1-a2
            b=(s2[a1]+s2[a2])/s2[g]; 
            rb=rat(b)
            if rb is None: continue
            rc=rat(s2[a1]*s2[a2]/s2[g]**2)
            if rc is None: continue
            found.add((rb,rc))
    print("N=%d: %d rational pairs:"%(N,len(found)),sorted((str(b),str(c)) for b,c in found))
