"""Engel and Pierce expansions of frac(sqrt d): how many are sparse (doubly exponential) vs generic?"""
import sys, math, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
def short(x):
    s=str(x); return s if len(s)<=9 else s[:4]+'.('+str(len(s))+')'
bits=int(sys.argv[1]); D=int(sys.argv[2])
gen_len = None
stat=collections.defaultdict(list)
for d in range(2,D+1):
    if math.isqrt(d)**2==d: continue
    lo,hi=lib.arb_bracket(lambda f: f.arb(d).sqrt(), bits)
    l,h=lib.frac_bracket(lo,hi)
    for kind,fn in (('engel',lib.engel),('pierce',lib.pierce)):
        e=fn(l,h)
        sparse = len(e) < 0.5*(bits/0.72)**0.5
        stat[kind].append((d,len(e),sparse))
        if d<=40 or (not sparse and d<=80): print(d,kind,len(e),'SPARSE' if sparse else 'generic',[short(t) for t in e[:14]])
for k,v in stat.items():
    print(k,'sparse',sum(1 for x in v if x[2]),'of',len(v),'generic d:',[x[0] for x in v if not x[2]][:60])
