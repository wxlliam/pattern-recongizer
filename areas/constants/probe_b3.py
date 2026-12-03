"""Scan quadratic irrationals (a + b sqrt d)/q in (0,1) for sparse (super-exponentially growing) Lueroth expansions."""
import sys, math, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
from gmpy2 import mpq
bits=int(sys.argv[1])
def short(x):
    s=str(x); return s if len(s)<=10 else s[:4]+'..('+str(len(s))+'d)'
pat=collections.Counter(); ex={}
n=0
for d in [2,3,5,6,7,10,11,13,14,15,17,19,21,22,23]:
    lo,hi=lib.arb_bracket(lambda f: f.arb(d).sqrt(), bits)
    for q in range(1,8):
        for b in range(1,5):
            if math.gcd(b,q)!=1: continue
            l0,h0=lo*b/q, hi*b/q
            fb=lib.frac_bracket(l0,h0)
            if not fb: continue
            for a in range(q):
                l,h=fb[0]+mpq(a,q), fb[1]+mpq(a,q)
                if h>=1: l,h=l-1,h-1
                n+=1
                lu=lib.lueroth(l,h,120)
                if len(lu)<100 and len(lu)>=8:
                    big=[i for i,t in enumerate(lu) if t>10**5]
                    if len(big)<3: key='?'
                    else:
                        gaps=tuple(tuple(lu[big[i]+1:big[i+1]]) for i in range(len(big)-1))
                        key=str(collections.Counter(gaps).most_common(1)[0][0])
                    pat[key]+=1
                    ex.setdefault(key,[]).append((a,b,d,q,[short(t) for t in lu[:24]]))
print('scanned',n)
for k,v in pat.most_common():
    print(k,v)
    for e in ex[k][:3]: print('    (a+b*sqrt(d))/q with a,b,d,q =',e[:4],e[4])
