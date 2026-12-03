import sys, json
sys.path.insert(0, '.')
from hunter.prior_art import arxiv, oeis
CAND = "S3-0002"
qs = [
 'all:"321-avoiding" AND all:"consecutive pattern"',
 'all:"321-avoiding" AND all:"fixed points" AND all:"consecutive"',
 'all:"consecutive patterns" AND all:"restricted permutations"',
 'all:"fixed points" AND all:"pattern-avoiding permutations" AND all:"Dyck paths" AND all:"hills"',
 'all:"321-avoiding permutations" AND all:"fixed points"',
 'all:"vincular" AND all:"321" AND all:"fixed points"',
 'all:"expected number of fixed points" AND all:"pattern"',
 'all:"UDDU" AND all:"Dyck paths"',
 'all:"consecutive pattern" AND all:"classical pattern" AND all:"Dyck paths" AND all:"permutations"',
 'all:"snow leopard permutations"',
 'all:"Dyck paths" AND all:"no ascents of length 2"',
 'all:"fixed points and excedances" AND all:"restricted permutations"',
 'all:"321-avoiding" AND all:"132" AND all:"consecutive" AND all:"generating function"',
 'all:"pattern-avoiding" AND all:"fixed points" AND all:"vincular patterns"',
]
qids = []
for q in qs:
    r = arxiv.search(q, max_results=12, candidate=CAND, note="debunk fixedpoint")
    qids.append(r["qid"])
    print("##", q, "qid", r["qid"], "err", r["error"])
    for o in r["results"]:
        print("   ", o["id"], o["year"], o["title"][:110], "|", ", ".join(o["authors"][:3]))
json.dump(qids, open("debunk/fixedpoint/qids_arxiv.json", "w"))
