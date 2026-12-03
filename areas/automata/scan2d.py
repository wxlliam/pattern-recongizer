import sys, json; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from detect import *
from hunter.detect import match
from hunter.prior_art import oeis
fn = sys.argv[1]; pref = sys.argv[2] if len(sys.argv)>2 else ""
S = json.load(open(fn))
distinct = {}
for k, s in S.items():
    if not k.startswith(pref): continue
    if match.is_boring(s[:60]): continue
    distinct.setdefault(tuple(s), []).append(k)
print(len(S), "seqs,", len(distinct), "distinct non-boring")
for s, ks in distinct.items():
    s = list(s)
    tags = summarize(s)
    hits = oeis.lookup_local(s[:24], candidate="S6-scan", note=ks[0])['hits'] if (tags or "--all" in sys.argv) else []
    print(ks[0], "+%d" % (len(ks)-1) if len(ks)>1 else "", tags, [h[0]+":"+h[2] for h in hits[:3]], s[:16] if not hits else "")
    if len(ks) > 1: print("    same:", ks[1:10])
