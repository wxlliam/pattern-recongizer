# Stage 2 of the sibling scan: for every ALIVE case with bounded deviation from linear, decide whether
# a(n)/c is EXACTLY a Beatty sequence floor(n*alpha+beta) on 1..N (2-D LP feasibility by convexity), and
# classify the slope (rational / which quadratic / other).
import re, sys, math
import numpy as np
from fractions import Fraction

def gen(s,t,u,seed,N):
    a=[0]+list(seed)
    for n in range(len(seed)+1,N+1):
        i1=a[n-s]; i2=n-t-a[n-u]
        if not (1<=i1<n and 1<=i2<n): return a,n
        a.append(a[i1]+a[i2])
    return a,0

def beatty_fit(b):
    # b[1..N] ints. minimise g(alpha)=max(b-alpha n)-min(b-alpha n); Beatty iff min g < 1.
    n0=min(100,len(b)//4)   # ignore a transient: 'eventually Beatty'
    n=np.arange(n0,len(b)); y=np.array(b[n0:],dtype=np.float64)
    lo=(y[-1]-y[0]-2)/(n[-1]-n[0]); hi=(y[-1]-y[0]+2)/(n[-1]-n[0])
    g=lambda al: (y-al*n).max()-(y-al*n).min()
    for _ in range(200):
        m1=lo+(hi-lo)/3; m2=hi-(hi-lo)/3
        if g(m1)<g(m2): hi=m2
        else: lo=m1
    al=(lo+hi)/2
    return al,g(al)

def quad_guess(x, H=12, tol=3e-6):
    best=None
    for A in range(0,H+1):
        for B in range(-H,H+1):
            for C in range(-H,H+1):
                if A==0 and B<=0: continue
                if math.gcd(math.gcd(A,abs(B)),abs(C))!=1: continue
                v=A*x*x+B*x+C
                d=abs(2*A*x+B)
                if d>1e-9 and abs(v)/d<tol:
                    key=(A!=0, abs(A)+abs(B)+abs(C))
                    if best is None or key<best[0]: best=(key,(A,B,C))
    return best[1] if best else None

N=int(sys.argv[2]) if len(sys.argv)>2 else 200000
seen={}
for l in open(sys.argv[1]):
    if 'ALIVE' not in l: continue
    m=re.search(r's=(\d+) t=(\d+) u=(\d+) seed=(\S+) .*lam=([-\d.]+) dev=\[([-\d.]+),([-\d.]+)\] diffs=(\S+)',l)
    s,t,u=int(m.group(1)),int(m.group(2)),int(m.group(3)); seed=[int(v) for v in m.group(4).split(',')]
    lam=float(m.group(5)); lo=float(m.group(6)); hi=float(m.group(7))
    c=math.gcd(*seed)
    if hi-lo>8*max(seed): continue
    a,d=gen(s,t,u,seed,N)
    c=0
    for v in a[1:]: c=math.gcd(c,v)
    b=[v//c for v in a]
    al,g=beatty_fit(b)
    slope=c*al
    q=quad_guess(al)
    kind='BEATTY(n>=100)' if g<1-1e-7 else 'bounded-not-Beatty'
    if q and q[0]==0: sl='rational %s'%Fraction(-q[2],q[1])
    elif q: sl='quadratic %dx^2%+dx%+d disc=%d'%(q[0],q[1],q[2],q[1]*q[1]-4*q[0]*q[2])
    else: sl='unidentified'
    print(f"s={s} t={t} u={u} seed={m.group(4)} c={c} alpha={al:.8f} width={g:.4f} {kind} | {sl} | {' '.join(map(str,a[1:25]))}")
