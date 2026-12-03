"""Census: for non-square d <= D, is the Engel / Pierce / Lueroth expansion of frac(sqrt d) (and of 1 - frac(sqrt d))
sparse, i.e. certified digit count far below the generic count at this bracket width?   python census_quad.py BITS D"""
import sys, math, json, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
bits=int(sys.argv[1]); D=int(sys.argv[2])
gen=(bits/0.72)**0.5          # generic Engel/Pierce digit count at this width (digits grow like e^n)
res=collections.defaultdict(list); nd=0
for d in range(2,D+1):
    if math.isqrt(d)**2==d: continue
    nd+=1
    lo,hi=lib.arb_bracket(lambda f: f.arb(d).sqrt(), bits)
    l,h=lib.frac_bracket(lo,hi)
    if len(lib.engel(l,h))<0.5*gen: res['engel frac'].append(d)
    if len(lib.engel(1-h,1-l))<0.5*gen: res['engel 1-frac'].append(d)
    if len(lib.pierce(l,h))<0.5*gen: res['pierce frac'].append(d)
    if len(lib.pierce(1-h,1-l))<0.5*gen: res['pierce 1-frac'].append(d)
    if len(lib.lueroth(l,h,200))<100: res['lueroth frac'].append(d)
    if len(lib.lueroth(1-h,1-l,200))<100: res['lueroth 1-frac'].append(d)
print('non-square d <=',D,':',nd,' generic Engel/Pierce digit count ~',round(gen))
for k in ('engel frac','engel 1-frac','pierce frac','pierce 1-frac','lueroth frac','lueroth 1-frac'):
    v=res[k]
    print(k,'sparse:',len(v),' by range of 250:',[sum(1 for x in v if a<x<=a+250) for a in range(0,D,250)],' first:',v[:45])
json.dump({k:v for k,v in res.items()}, open(Path(__file__).resolve().parent/'data'/f'census_quad_{bits}_{D}.json','w'))
