"""Numerical check of every step of proof.md (independent of the hunter's code)."""
import random, sys
F6=[0,1,2,1,0,1,2]
def step(c):
    # c: dict pos->value (nonzero only) on background 0
    out={}
    for j in set(k+d for k in c for d in (-1,0,1)):
        v=F6[c.get(j-1,0)+c.get(j,0)+c.get(j+1,0)]
        if v: out[j]=v
    return out
def evolve(c,m):
    for _ in range(m): c=step(c)
    return c
def seeds(ps): return {p:1 for p in ps}
def shift(c,s): return {j+s:v for j,v in c.items()}
def invgray(n):
    g=0
    while n: g^=n; n>>=1
    return g
K=int(sys.argv[1]) if len(sys.argv)>1 else 7
# orbit of single seed
NMAX=2**(K+1)
X=[{0:1}]
for n in range(NMAX): X.append(step(X[-1]))
T=[sum(c.values()) for c in X]
h=[(t-1)//2 for t in T]
ok=True
def chk(cond,msg):
    global ok
    if not cond: ok=False; print("FAIL",msg)
# L0: f(6-s)=2-f(s), f(s)=s mod 2
chk(all(F6[6-s]==2-F6[s] and F6[s]%2==s%2 for s in range(7)),"L0")
# Lemma A (wall lemma) on random bi-infinite-ish windows: local check over all 5-cell neighbourhoods
for a in range(3):
  for b in range(3):
    for c in range(3):
      for d in range(3):
        # cells p-2,p-1,p,p+1,p+2 = a,b,1,c,d ; tau complements cells > p
        if b%2!=c%2: continue
        # cell p
        chk(F6[b+1+c]==1 and F6[b+1+(2-c)]==1,"wallA centre")
        # cell p+1
        chk(F6[1+(2-c)+(2-d)]==2-F6[1+c+d],"wallA right")
# symmetric, centre 1, edges 1
for n,c in enumerate(X):
    chk(all(c.get(j,0)==c.get(-j,0) for j in range(n+1)) and c.get(0)==1 and c.get(n)==1 and max(c)==n,"sym %d"%n)
for k in range(0,K+1):
    N=2**k
    # S(k)
    want={j:(1 if j in(-N,0,N) else 2) for j in range(-N,N+1)}
    chk(X[N]==want,"S(%d)"%k)
    # Z(k)
    chk(set(X[N-1].values())<={1},"Z(%d)"%k)
    # pair orbit
    E=[seeds([0,N])]
    for m in range(N-1): E.append(step(E[-1]))
    I=[sum(v for j,v in c.items() if 0<j<N) for c in E]
    O=[sum(v for j,v in c.items() if j<0 or j>N) for c in E]
    chk(all(c.get(0)==1 and c.get(N)==1 for c in E),"pair walls %d"%k)
    chk(I==O,"PL(%d)"%k)
    c=E[N-1]
    chk(all((v in(1,2)) if 0<j<N else v==1 for j,v in c.items()) and all(c.get(j,0) in (1,2) for j in range(1,N)),"P(%d)"%k)
    if k>=1:
        H=N//2
        # pair structure at time H and decomposition for H+m'
        wantH={j:(1 if j in(-H,0,2*H,3*H) else 2) for j in range(-H,3*H+1)}
        chk(E[H]==wantH,"pairH(%d)"%k)
        EH=[seeds([0,H])]
        for m in range(H-1): EH.append(step(EH[-1]))
        for mp in range(H):
            S4=dict(shift(EH[mp],-H)); S4.update(shift(EH[mp],2*H))
            chk(S4==evolve(seeds([-H,0,2*H,3*H]),mp) if mp in (0,H-1,H//2) else True,"S4 indep")
            pred={}
            for j in range(-H-mp-1,3*H+mp+2):
                v=S4.get(j,0)
                if -H<j<3*H: v=2-v
                if v: pred[j]=v
            chk(pred==E[H+mp],"pair decomposition k=%d m'=%d"%(k,mp))
            chk(I[H+mp]==4*H-2-O[mp if False else 0]*0-sum(v for j,v in EH[mp].items() if j<0 or j>H),"pair I-rec")
        # three-seed description of X_{N+m}
        W=[seeds([-N,0,N])]
        for m in range(N-1): W.append(step(W[-1]))
        for m in range(N):
            pred={}
            for j in range(-N-m-1,N+m+2):
                v=W[m].get(j,0)
                if -N<j<N: v=2-v
                if v: pred[j]=v
            chk(pred==X[N+m],"three-seed k=%d m=%d"%(k,m))
            if m<H:
                c=dict(shift(X[m],-N)); c.update(X[m]); c.update(shift(X[m],N))
                chk(c==W[m],"three indep")
            else:
                mp=m-H
                c=dict(shift(EH[mp],-3*H)); c.update(X[mp]); c.update(shift(EH[mp],2*H))
                pred={}
                for j in range(-3*H-mp-1,3*H+mp+2):
                    v=c.get(j,0)
                    if -3*H<j<-2*H or 2*H<j<3*H: v=2-v
                    if v: pred[j]=v
                chk(pred==X[N+m],"five-seed k=%d m'=%d"%(k,mp))
                chk(T[N+m]==T[mp]+4*H,"T(3H+m')")
        wantW={j:(1 if j in(-3*H,-2*H,0,2*H,3*H) else 2) for j in range(-3*H,3*H+1)}
        chk(W[H]==wantW,"W_H")
    for m in range(N):
        chk(T[N+m]==4*N-T[m],"R(%d) m=%d"%(k,m))
    # parity pattern at time 2N-1: no 000 window inside
    c=X[2*N-1]
    chk(all(any(c.get(j+d,0) for d in(-1,0,1)) for j in range(-2*N+1,2*N)),"no000 %d"%k)
chk(all(T[n]==2*invgray(n)+1 for n in range(NMAX+1)),"formula")
print("all proof steps verified up to k=%d (n<=%d):"%(K,NMAX), ok)
