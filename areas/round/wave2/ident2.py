"""Normalise all round T+-H determinant sequences found so far (strip sign, zeros, powers of 2) and look them up in the local OEIS snapshot."""
import json, sys, glob
from w2lib import *
from fractions import Fraction as F
from hunter.prior_art import oeis
def oddpart(v):
    v = F(v); n, d = abs(v.numerator), v.denominator
    while n % 2 == 0: n //= 2
    while d % 2 == 0: d //= 2
    return F(n, d)
fam = {}
for fn in sys.argv[1:]:
    for l in open(fn):
        d = json.loads(l)
        vals = [F(x) for x in d["vals"]]
        nz = [oddpart(v) for v in vals if v != 0]
        if any(x.denominator != 1 for x in nz): continue
        key = tuple(int(x) for x in nz)
        fam.setdefault(key, []).append(f'{d["name"]}|{d["a0"]}|{"+" if d["eps"]>0 else "-"}H{d["c"]}' + ("" if len(nz) == len(vals) else " (zeros)"))
print(len(fam), "distinct odd-part sequences")
seqs = {}
for i, (k, v) in enumerate(sorted(fam.items(), key=lambda kv: kv[0])):
    seqs[f"f{i}"] = list(k)
hits = oeis.lookup_many(seqs, window=5, skip=(0, 1, 2, 3))
for i, (k, v) in enumerate(sorted(fam.items(), key=lambda kv: kv[0])):
    h = hits.get(f"f{i}", [])
    print(f"f{i}", list(k)[:7], "|", len(v), "instances e.g.", v[:3], "| OEIS:", [(a, nm[:70]) for a, nm, _ in h[:3]])
