"""Match slow grid sequences against Hofstadter-type F_r(n) = n - F_r^(r)(n-1) (G, H, ...), up to shift/constant/complement."""
import collections
def F(r, N):
    f=[0]*(N+1)
    for n in range(1,N+1):
        x=n-1
        for _ in range(r): x=f[x]
        f[n]=n-x
    return f
N=400
Fs={r:F(r,N) for r in range(1,9)}
rows=[]
for line in open("data/nested_out.txt"):
    tag, death, mind, maxd, terms, p2, p3, freq, tail = line.rstrip("\n").split(";")
    if int(death)==0 and int(mind)>=0 and int(maxd)<=1:
        rows.append((tag,[int(x) for x in terms.split(",") if x],int(tail.split(",")[2])))
hits=collections.defaultdict(list)
for tag,t,tl in rows:
    if tl<1000: continue
    L=len(t)
    found=None
    for r in range(2,9):
        f=Fs[r]
        for sh in range(-12,13):
            for start in (0,10,30):
                # a(n) = F(n+sh)+c for n>start  or a(n) = n - F(n+sh) + c
                n0=max(start+1,1-sh+0, 13)
                c=t[n0-1]-f[n0+sh]
                if all(t[n-1]==f[n+sh]+c for n in range(n0,L+1)): found=(r,"F",sh,c,n0); break
                c=t[n0-1]-(n0-f[n0+sh])
                if all(t[n-1]==n-f[n+sh]+c for n in range(n0,L+1)): found=(r,"n-F",sh,c,n0); break
            if found: break
        if found: break
    if found: hits[found[:2]].append((tag,found))
for k,v in sorted(hits.items()):
    print(k,len(v))
    for tag,f in v: print("    ",tag,f)
