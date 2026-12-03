"""OEIS prescreen of every distinct non-boring (class, statistic) sequence of the wave-2 census."""
import sys, json
from collections import defaultdict
from w2lib import *
sys.path.insert(0, str(ROOT))
from hunter.prior_art import oeis
seqs = load()
alias = json.load(open(HERE / "data" / "aliases.json"))
dist = defaultdict(list)
for name, s in seqs.items():
    p, f = name.split("|")
    if p not in alias or f == "maxord": continue
    if len(set(s[3:])) < 6 or max(s) < 100: continue
    dist[tuple(s)].append(name)
q = {v[0]: list(k) for k, v in dist.items()}
print("distinct non-boring sequences:", len(q))
hits = oeis.lookup_many(q, window=8, skip=(0, 1, 2, 3), note="S3 wave2 cycle-structure census")
out = {k: {"same": dist[tuple(q[k])], "terms": q[k], "hits": v} for k, v in hits.items()}
json.dump(out, open(HERE / "data" / "oeis_hits2.json", "w"), indent=0)
json.dump({"n_seqs": len(q), "n_hits": len(hits)}, open(HERE / "data" / "oeis_counts.json", "w"))
print("sequences with an OEIS match:", len(hits))
for k, v in sorted(out.items(), key=lambda kv: kv[0].split("|")[1]):
    if k.split("|")[1] == "all" : continue
    print(k, v["terms"][:12], "+%d same" % (len(v["same"]) - 1)); 
    for a, nm, how in v["hits"][:3]: print("      ", a, nm[:100], "|", how)
