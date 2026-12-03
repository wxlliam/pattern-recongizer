import sys
from hunter.prior_art import arxiv
qs = [
 'all:"flat partitions" AND all:residue',
 'all:"Euler\'s partition theorem for all moduli"',
 'all:"m-flat" AND all:partitions',
 'all:Stockhofe AND all:partitions',
 'all:"parts separated by parity"',
 'all:partitions AND all:"different residue classes" AND all:"differ by at least"',
 'all:"gap conditions" AND all:partitions AND all:residue AND all:"major index"',
 'all:"partition identity" AND all:"major index" AND all:"difference conditions" AND all:modulo',
 'all:"weighted words" AND all:"degree one"',
 'all:"grounded partitions"',
 'all:partitions AND all:"consecutive parts" AND all:"residue classes" AND all:identity',
 'all:"Schur\'s partition theorem" AND all:"repeated parts"',
 'all:"partitions with residue" AND all:"difference conditions"',
 'ti:"partition" AND all:"congruence conditions on consecutive parts"',
 'all:"regular partitions" AND all:"flat partitions" AND all:bijection',
 'all:"Xiong" AND all:"Keith" AND all:partition',
 'all:"Glaisher" AND all:"residue" AND all:"flat"',
 'all:"partitions with parity" AND all:"gap" AND all:MacMahon',
]
qids=[]
for q in qs:
    r = arxiv.search(q, max_results=8, candidate="S1-0001", note="debunk cyclicgap")
    qids.append(r["qid"])
    print("##", q, r["qid"], r.get("error"))
    for o in r["results"]:
        print("   ", o["id"], o["year"], o["title"][:110], "|", ", ".join(o["authors"][:3]))
print(qids)
