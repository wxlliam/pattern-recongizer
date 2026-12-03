import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq, mpz
import lib, zoo
bits=int(sys.argv[1]); name=sys.argv[2]
lo,hi=zoo.ZOO[name][1](bits)
c=lib.cf(lo,hi,10**7)
print(name,'cf terms',len(c),'max',max(c[1:]), 'head',c[:30])
import collections
print('largest', sorted(set(c[1:]))[-12:])
def blocks(s,minlen=40):
    n=len(s); out=[]
    for l0 in range(n):
        for gap in range(0,6):
            l,r=l0,l0+gap+1
            if r>=n: break
            while l>=0 and r<n and s[l]==s[r]: l-=1; r+=1
            L=r-l-1
            if L>=minlen and (l0-l)>=15: out.append((l+1,L,gap,l0,(l<0),(r>=n)))
    return out
bl=blocks(c)
# keep maximal by center
best={}
for b in bl:
    key=(b[3]*2+b[2])
    if key not in best or best[key][1]<b[1]: best[key]=b
for b in sorted(best.values(), key=lambda b:-b[1])[:40]:
    st,L,gap,l0,hitleft,hitright=b
    print(f'  block start={st} len={L} core_gap={gap} core_at={l0+1}..{l0+gap} core={c[l0+1:l0+1+gap]} left_edge={hitleft} right_edge={hitright}')
