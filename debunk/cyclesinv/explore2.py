"""Per-block-structure checks:
 (a) number of n-cycles with block structure S equals W(S)/(n-1)  (W(S) = number of class members with structure S)
 (b) length of the cycle containing 1 is uniform on {2..n} within each S starting with a 2-block
 (c) Lemma: over non-closing prefixes up to a block boundary p (1<=p<n), f(m) is uniform on {p+1..n}
     (m = least unused value, f(m) = end of the path starting at m in the partial functional graph)
 (d) H_p = W_p * (n-p)/(n-1)
"""
import sys
from fractions import Fraction as Fr
from collections import Counter, defaultdict
from explore1 import gen

def len1(w):
    j=0; L=0
    while True:
        j=w[j]-1; L+=1
        if j==0: return L

def prefix_state(w,p,n):
    """partial map positions 1..p -> values; return None if a cycle is closed, else f(m)"""
    nxt={i+1:w[i] for i in range(p)}
    used=set(w[:p])
    # cycle check
    for i in range(1,p+1):
        j=i; steps=0
        while j in nxt:
            j=nxt[j]; steps+=1
            if j==i: return None
    m=min(v for v in range(1,n+1) if v not in used)
    j=m
    while j in nxt: j=nxt[j]
    return j

if __name__=="__main__":
    N=int(sys.argv[1])
    for n in range(3,N+1):
        W=Counter(); cyc=Counter(); L1=defaultdict(Counter)
        prefixes=defaultdict(dict)   # (structure prefix tuple) -> {prefix word: f(m) or None}
        for w,b in gen(n):
            S=tuple(len(t) for t in b)
            W[S]+=1
            l=len1(w); L1[S][l]+=1
            if l==n: cyc[S]+=1
            p=0
            for i,bl in enumerate(S[:-1]):
                p+=bl
                key=S[:i+1]
                if w[:p] not in prefixes[key]:
                    prefixes[key][w[:p]]=prefix_state(w,p,n)
        okA=all(Fr(W[S],n-1)==cyc[S] for S in W if S[0]==2) and all(cyc[S]==0 for S in W if S[0]==1)
        okB=all(L1[S][l]*(n-1)==W[S] for S in W if S[0]==2 for l in range(2,n+1))
        okC=True; okD=True
        for key,d in prefixes.items():
            if key[0]!=2: 
                assert all(v is None for v in d.values()); continue
            p=sum(key)
            cnt=Counter(v for v in d.values() if v is not None)
            H=sum(cnt.values())
            if any(cnt[j]*(n-p)!=H for j in range(p+1,n+1)): okC=False
            if H*(n-1)!=len(d)*(n-p): okD=False
        print(n,"(a) cyc=W/(n-1) per S:",okA,"| (b) len(cycle of 1) uniform per S:",okB,"| (c) f(m) uniform:",okC,"| (d) H_p formula:",okD, "| #S:",len(W))
