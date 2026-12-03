import sys, json; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from detect import *
from hunter.detect import match
from hunter.prior_art import oeis
S = json.load(open('areas/automata/data/seq1d_400.json'))
fam = sys.argv[1]
names = [k for k in S if k.startswith(fam)]
distinct = {}
for k in names:
    s = S[k]
    if match.is_boring(s[:60]): continue
    distinct.setdefault(tuple(s), []).append(k)
print(len(names), "seqs,", len(distinct), "distinct non-boring")
for s, ks in distinct.items():
    s = list(s)
    tags = summarize(s)
    hits = oeis.lookup_local(s[:30], candidate="S6-scan", note=ks[0])['hits']
    print(ks[0], "+%d" % (len(ks)-1) if len(ks)>1 else "", tags, [h[0]+":"+h[2] for h in hits[:4]], s[:14] if not hits else "")
    if len(ks) > 1: print("    same:", ks[1:8])
