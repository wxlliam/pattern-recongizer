import itertools, sys
sys.path.insert(0,'.')
def run(f,seed,N):
    W=2*N+len(seed)+4; a=[0]*W
    for i,c in enumerate(seed): a[N+2+i]=c
    out=[]
    for n in range(N+1):
        out.append((sum(a),a.count(1),a.count(2)))
        a=[0]+[f[a[i-1]+a[i]+a[i+1]] for i in range(1,W-1)]+[0]
    return out
def G(n):
    g=0
    while n: g^=n; n>>=1
    return g
N=64
target=[2*G(n)+1 for n in range(N+1)]
same=[];perm=[]
for f in itertools.product(range(3),repeat=6):
    f=(0,)+f
    T=[t for t,_,_ in run(f,[1],N)]
    code=sum(v*3**i for i,v in enumerate(f))
    if T==target: same.append((code,f))
    # block-permutation property: {T(n): 2^k<=n<2^(k+1)} = odd numbers in (2^(k+1), 2^(k+2))
    if all(sorted(T[2**k:2**(k+1)])==list(range(2**(k+1)+1,2**(k+2),2)) for k in range(1,6)): perm.append((code,f))
print("codes (f(0)=0) with T == 2*A006068+1 for n<=64:",same)
print("codes whose T permutes the odd numbers blockwise like the claim:",perm)
# other seeds, code 1749
f=(0,1,2,1,0,1,2)
A071053=[c1 for _,c1,_ in run((0,1,0,1,0,1,0),[1],200)]  # rule 150 as totalistic parity
r=run(f,[1,1],200); print("seed 11: T == 2*A071053 :",[t for t,_,_ in r]==[2*x for x in A071053])
r=run(f,[2],200);   print("seed 2 : T == 2*A071053 :",[t for t,_,_ in r]==[2*x for x in A071053])
r=run(f,[1,2],200); print("seed 12: T == 2n+3      :",[t for t,_,_ in r]==[2*n+3 for n in range(201)])
r=run(f,[1,1,1],200); print("seed 111: T(n) == T_1(n+1):",[t for t,_,_ in r][:200]==[2*G(n+1)+1 for n in range(200)])
r=run((0,1,0,1,2,1,2),[1],200); print("code 1893 seed 1: T == A071053, no 2s:",[t for t,_,_ in r]==A071053, all(c2==0 for _,_,c2 in r))
r=run(f,[1],200); print("code 1749: N1 == A071053:",[c1 for _,c1,_ in r]==A071053)
# product formula remark: X_n = fold( prod_{bits i of n} P_i mod 4 ), P_i = 1 2..2 1 2..2 1
def P(i):
    Nn=2**i; return [1 if j in (0,Nn,2*Nn) else 2 for j in range(2*Nn+1)]
def mul(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): c[i+j]=(c[i+j]+x*y)%4
    return c
ok=True
W=2*128+6; a=[0]*W; a[131]=1
for n in range(129):
    row=a[131-n:131+n+1]
    y=[1]
    for i in range(8):
        if n>>i&1: y=mul(y,P(i))
    if [min(v,4-v) for v in y]!=row: ok=False; print("product formula fails at",n); break
    a=[0]+[f[a[i-1]+a[i]+a[i+1]] for i in range(1,W-1)]+[0]
print("product formula X_n = fold(prod P_i mod 4), n<=128:",ok)
from hunter.prior_art import arxiv
q1=arxiv.log_external("websearch",'3-color totalistic cellular automaton "code 1749" OR "inverse Gray code" sum of cell values single cell',"Only Wolfram Atlas index pages for 3-colour totalistic codes; nothing on Gray code or cell sums.",candidate="S6-0016")
q2=arxiv.log_external("websearch",'OEIS Robert Price "3-color totalistic" cellular automaton "sum of" OR "number of" cells nested pattern Gray code A006068',"Wolfram Atlas, NetLogo model, NKS pp. 62-70 demo; no OEIS entry or statement linking a totalistic rule to A006068.",candidate="S6-0016")
print(q1,q2)
