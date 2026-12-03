# Machine check of every intermediate step of proof.md, for several r, on the true mirrored tree.
import sys
def run(r, N):
    F=[0]*(N+1)
    for n in range(1,N+1):
        x=n-1
        for _ in range(r): x=F[x]
        F[n]=n-x
    dep=[0]*(N+1); dep[1]=1
    for n in range(2,N+1): dep[n]=dep[F[n]]+1
    md=dep[N]; s={};e={}
    for n in range(1,N+1):
        s.setdefault(dep[n],n); e[dep[n]]=n
    M=e[md-1]
    mir=lambda n: s[dep[n]]+e[dep[n]]-n
    g=[0]*(M+1); g[1]=1
    for m in range(2,M+1): g[m]=mir(F[mir(m)])
    # merge height h in ORIGINAL tree -> type; transported to mirror labels
    def h(x):
        a,b,j=x-1,x,0
        while a!=b: a,b,j=F[a],F[b],j+1
        return j
    typ=[None]*(M+1)
    for x in range(2,M+1):
        hh=h(x); typ[mir(x)] = 0 if hh>=r else hh
    kids={}
    for m in range(2,M+1): kids.setdefault(g[m],[]).append(m)
    L=e[md-2]  # nodes whose children are all present
    for x in range(2,L+1):
        k=kids[x]; t=typ[x]
        if t==0: assert len(k)==2 and typ[k[0]]==1 and typ[k[1]]==0,(r,x)
        else: assert len(k)==1 and typ[k[0]]==(t+1)%r,(r,x)
    for i in range(2,r+1): assert typ[i]==i-1
    assert typ[r+1]==0
    # psi: (r-1)-th ancestor of j-th binary node is j+1
    j=0
    for q in range(2,M+1):
        if typ[q]==0:
            j+=1; x=q
            for _ in range(r-1): x=g[x]
            assert x==j+1,(r,q,j,x)
    first=lambda m: g[m]!=g[m-1]
    # R1, R0 for m=n+1>=r+2
    for m in range(r+2,M-2):
        if first(m):
            assert first(m+2)==first(g[m]+1),("R1",r,m)
        else:
            assert first(m+2)==first(m-g[m]+2),("R0",r,m)
    # seed
    assert [g[i+2]-1 for i in range(1,r+2)]==list(range(1,r+1))+[r]
    # final: b
    b=[0]*(M+1)
    for n in range(1,M-1):
        b[n]= n if n<=r else b[b[n-2]]+b[n-1-b[n-2]]
        assert b[n]==g[n+2]-1
    print("r=%d: all lemmas OK through node %d"%(r,M))
for r in (2,3,4,5,6,7,9,12,16,23):
    run(r,int(sys.argv[1]))
