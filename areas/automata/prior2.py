import sys, json; sys.path.insert(0,'.')
from hunter.prior_art import oeis, arxiv
out = {}
AQ = [
 ("S6-coven", "cellular automaton autocorrelation word cycle structure periodic configurations toggle"),
 ("S6-coven", "Coven aperiodic cellular automata periodic points"),
 ("S6-coven", "block maps x_0 + product (x_i + b_i) autocorrelation polynomial conjugacy"),
 ("S6-1749", "three-color totalistic cellular automaton Gray code"),
 ("S6-1749", "cellular automaton single seed sum of cell values binary reflected Gray code 2-regular sequence"),
 ("S6-154", "elementary cellular automaton rule 154 cycle lengths periodic boundary"),
 ("S6-18", "rule 126 rule 18 cellular automaton factor map cycles periodic boundary"),
 ("S6-tree", "chip-firing infinite binary tree stable configuration binary expansion"),
 ("S6-moore", "outer totalistic cellular automaton single cell birth without survival neighbour counts Moore"),
]
for cid, q in AQ:
    r = arxiv.search(q, max_results=6, candidate=cid)
    print(cid, "|", q, "| qid", r.get("qid"), "| n", len(r.get("results", [])), r.get("error"))
    for x in r.get("results", [])[:6]: print("     ", str(x.get("id",""))[:40], "|", str(x.get("title",""))[:110].replace("\n"," "))
    out[q] = r.get("qid")
OQ = [("S6-coven", "cellular automaton toggle word autocorrelation ring cycles"),
      ("S6-coven", "256,512,1009,2048"),
      ("S6-coven", "32,55,128,256,500,1024,2048,4051,8192,16384,32720")]
for cid, q in OQ:
    r = oeis.search(q, candidate=cid)
    print(cid, "| OEIS |", q, "| count", r["count"], "qid", r["qid"], [(x["number"], x["name"][:60]) for x in r["results"][:4]])
    out[q] = r["qid"]
json.dump(out, open("areas/automata/data/prior2.json", "w"))
