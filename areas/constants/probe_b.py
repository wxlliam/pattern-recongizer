import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq, mpz
import lib
def short(x):
    s=str(x); return s if len(s)<=12 else s[:4]+'..('+str(len(s))+'d)'
bits=int(sys.argv[1])
res={}
for d in range(2,61):
    import math
    if math.isqrt(d)**2==d: continue
    lo,hi=lib.arb_bracket(lambda f: f.arb(d).sqrt(), bits)
    l,h=lib.frac_bracket(lo,hi)
    lu=lib.lueroth(l,h)
    big=[t for t in lu if t>50]
    # tail structure: after the first big term, is it (2,2,big) repeating with big' = 2(big-1)^2 ?
    i=next((i for i,t in enumerate(lu) if t>50), None)
    ok=None
    if i is not None:
        tail=lu[i:]
        ok=all((tail[j]>50 if j%3==0 else tail[j]==2) for j in range(len(tail))) and all(tail[j+3]==2*(tail[j]-1)**2 for j in range(0,len(tail)-3,3))
    res[d]=ok
    print(d, ok, len(lu), [short(t) for t in lu[:22]])
print({k:v for k,v in res.items() if not v})
