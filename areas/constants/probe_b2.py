import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
def short(x):
    s=str(x); return s if len(s)<=10 else s[:4]+'..('+str(len(s))+'d)'
bits=int(sys.argv[1]); D=int(sys.argv[2])
good=[]
for d in range(2,D+1):
    if math.isqrt(d)**2==d: continue
    lo,hi=lib.arb_bracket(lambda f: f.arb(d).sqrt(), bits)
    l,h=lib.frac_bracket(lo,hi)
    lu=lib.lueroth(l,h)
    if len(lu)<150:
        i=next((i for i,t in enumerate(lu) if t>10**6), len(lu))
        j=i
        while j>=3 and lu[j-3]>2 and lu[j-1]==2 and lu[j-2]==2 and lu[j]==2*(lu[j-3]-1)**2: j-=3
        tail=lu[j:]
        ok=all((tail[k]>2 if k%3==0 else tail[k]==2) for k in range(len(tail))) and all(tail[k+3]==2*(tail[k]-1)**2 for k in range(0,len(tail)-3,3))
        good.append(d)
        print(d, 'pattern(2,2,c+1)' if ok else 'OTHER', 'preperiod',lu[:j-2] if ok else '', 'first c', (tail[0]-1) if ok else '', len(lu), '' if ok else [short(t) for t in lu[:30]])
print(good)
