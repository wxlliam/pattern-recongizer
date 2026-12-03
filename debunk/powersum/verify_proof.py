# Numerical check of every step of proof.md
from math import comb
from itertools import product
MOD=1<<80
def v2(x):
    x%=MOD
    return (x & -x).bit_length()-1 if x else 999
def anf(vals,L):
    # Moebius transform over the cube: a_T = sum_{B subset T} (-1)^{|T|-|B|} f(B)
    a=list(vals)
    for i in range(L):
        for N in range(1<<L):
            if N>>i&1: a[N]=(a[N]-a[N^(1<<i)])%MOD
    return a
def in_1_plus_2R(vals,L,extra=0):
    # f in 1+2^(1+extra) R  <=>  a_0 == 1 mod 2^(1+extra), v2(a_T) >= |T|+1+extra for T != 0
    a=anf(vals,L)
    if (a[0]-1)%(1<<(1+extra)): return False
    return all(v2(a[T])>=bin(T).count('1')+1+extra for T in range(1,1<<L))
# Step 0: Legendre form  C(n,k) = 2^carries * prod_i O(n>>i)/(O(k>>i) O((n-k)>>i))
def O(N):
    p=1
    for j in range(1,N+1,2): p*=j
    return p
def carries(n,k): return bin(k).count('1')+bin(n-k).count('1')-bin(n).count('1')
for n in range(0,80):
    for k in range(n+1):
        num=den=1; i=0
        while n>>i:
            num*=O(n>>i); den*=O(k>>i)*O((n-k)>>i); i+=1
        assert comb(n,k)*den==num<<carries(n,k)
print("step 0 (Legendre/Kummer factorisation) ok for n<80")
# Lemma H: N -> O(N)^2 on the bits of N lies in 1+2R
Lmax=13
h=[1]*(1<<Lmax); o=1
for N in range(1,1<<Lmax):
    if N&1: o=o*N%MOD
    h[N]=o*o%MOD
for L in range(0,Lmax+1):
    assert in_1_plus_2R(h[:1<<L],L), L
print("Lemma H ok for L<=",Lmax)
# sharpness: O(N) itself (odd power) is NOT in 1+2R
oo=[1]*16; o=1
for N in range(1,16):
    if N&1: o*=N
    oo[N]=o
print("O(N)^1 in 1+2R on 4 bits?",in_1_plus_2R(oo,4), "  O(N)^3?",in_1_plus_2R([x**3 for x in oo],4))
# Induction step: Q_L(N') = O(2^L)^2 * prod_{odd j<=N'} (1+2^L/j)^2 = h(2^L+N')/h(N') lies in 1+4R for L>=2
for L in range(2,Lmax):
    Q=[h[(1<<L)+Np]*pow(h[Np],-1,MOD)%MOD for Np in range(1<<L)]
    assert in_1_plus_2R(Q,L,extra=1), L
print("induction step Q_L in 1+4R ok for 2<=L<",Lmax)
# Carry classes: for each carry pattern c, the k's form a cube of dimension f(c); the class sum of
# C(n,k)^(2m) has valuation exactly 2m|c|+f(c); and 2m|c|+f(c) >= s+1 unless c=0.
def carry_seq(n,k):
    r=n-k; c=0; seq=[]
    for i in range(n.bit_length()+1):
        t=(k>>i&1)+(r>>i&1)+c; c=t>>1; seq.append(c)
    return tuple(seq)
import collections
for n in range(0,700):
    s=bin(n).count('1'); cls=collections.defaultdict(list)
    for k in range(n+1): cls[carry_seq(n,k)].append(k)
    for c,ks in cls.items():
        f=len(ks).bit_length()-1; assert len(ks)==1<<f
        # f(c) from the digit table
        ff=0; cin=0
        for i,co in enumerate(c):
            ni=n>>i&1
            if (ni,cin,co) in ((0,1,1),(1,0,0)): ff+=1
            cin=co
        assert ff==f
        for m in (1,2,3,5):
            tot=sum(pow(comb(n,k),2*m,MOD) for k in ks)%MOD
            w=2*m*sum(c)+f
            if w<70: assert v2(tot)==w,(n,c,m)
            if sum(c): assert w>=s+1
print("carry-class statement ok for n<700, m in 1,2,3,5")
# U in 1+2R on each class cube (direct ANF check, small n)
for n in range(0,260):
    cls=collections.defaultdict(list)
    for k in range(n+1): cls[carry_seq(n,k)].append(k)
    for c,ks in cls.items():
        # free positions
        free=[]; cin=0
        for i,co in enumerate(c):
            if (n>>i&1,cin,co) in ((0,1,1),(1,0,0)): free.append(i)
            cin=co
        base=min(ks) if False else None
        # index cube by bits of k at free positions
        vals=[0]*(1<<len(free))
        for k in ks:
            idx=sum(((k>>p)&1)<<j for j,p in enumerate(free))
            x=comb(n,k)>>sum(c); assert x&1
            vals[idx]=x*x%MOD
        assert in_1_plus_2R(vals,len(free)),(n,c)
print("U=(odd part)^2 in 1+2R on every carry class, n<260")
