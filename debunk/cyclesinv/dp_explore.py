"""DP over (p, a) from the exchangeability lemma; exact rationals. Compare with brute force per block-structure S."""
import sys
from fractions import Fraction as Fr
from collections import Counter, defaultdict
from explore1 import gen, is_cyc

def compositions(n):
    """block structures: tuples of 1/2 summing to n"""
    if n==0: yield (); return
    for t in compositions(n-1): yield t+(1,)
    if n>=2:
        for t in compositions(n-2): yield t+(2,)

def dp(n, blocks, trace=False):
    """return number of n-cycles with given block structure, via the (p,a) recursion"""
    if n==1: return Fr(1)
    T={0:Fr(1)}  # a -> count of non-closing histories
    p=0
    out=[]
    for bi,bl in enumerate(blocks):
        r=n-p
        last=(bi==len(blocks)-1)
        NT=defaultdict(Fr)
        if last:
            tot=Fr(0)
            for a,t in T.items():
                c=r-a
                if bl==1:
                    if a==1: tot+=t
                else:
                    if n==2: tot+=t   # p=0,a=0: x=2: 1->2->1
                    elif a==2: tot+=t*Fr(1,2)
                    elif a==1: tot+=t*Fr(1,2)
            return (tot,out) if trace else tot
        for a,t in T.items():
            c=r-a
            if a==0:
                if bl==2:
                    NT[1]+=t*(r-2)
                continue
            if bl==1:
                NT[a-1]+=t*Fr(a-1,r)
                NT[a]+=t*Fr(c,r)
            else:
                d=Fr(1,r*(r-1))
                pBB=a*(a-1)*d; pBC=a*c*d; pCC=c*(c-1)*d
                # BB
                NT[a-2]+=t*pBB*(a-1)*Fr(a-2,a)
                NT[a-1]+=t*pBB*c*Fr(a-1,a)
                # BC
                NT[a-1]+=t*pBC*(a-1)*Fr(a-1,a)
                NT[a-1]+=t*pBC*1*Fr(a-1,a)
                NT[a]+=t*pBC*(c-1)
                # CB
                NT[a-1]+=t*pBC*(a-1)*Fr(a-1,a)
                NT[a]+=t*pBC*(c-1)*Fr(a-1,a)
                # CC
                NT[a]+=t*pCC*(a-1)
                NT[a]+=t*pCC*1
                NT[a+1]+=t*pCC*(c-2)
        T={a:t for a,t in NT.items() if t!=0}
        p+=bl
        out.append((p,dict(T)))
    return None

if __name__=="__main__":
    N=int(sys.argv[1])
    for n in range(1,N+1):
        bf=Counter()
        for w,b in gen(n):
            if is_cyc(w): bf[tuple(len(t) for t in b)]+=1
        ok=True
        for bl in compositions(n):
            v=dp(n,bl)
            if v!=bf.get(bl,0):
                ok=False; print("MISMATCH",n,bl,v,bf.get(bl,0))
        print(n,"dp==brute per S:",ok, "total",sum(bf.values()))
    # normalized distribution
    n=N
    for bl in list(compositions(n))[:]:
        if bl[0]!=2: continue
        tot,out=dp(n,bl,trace=True)
        # normaliser: number of all histories up to p
        s=""
        p=0; norm=Fr(1)
        idx=0
        for b in bl[:-1]:
            if b==2: norm*= (n-p-1)
            p+=b
            pp,T=out[idx]; idx+=1
            s+=" p=%d:{%s}"%(pp,",".join("%d:%s"%(a,T[a]/norm) for a in sorted(T)))
        if n<=7: print(bl,tot,s)
