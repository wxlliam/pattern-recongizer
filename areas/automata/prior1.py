import sys, json; sys.path.insert(0,'.')
from hunter.prior_art import oeis, arxiv
Q = [
 ("S6-154cyc", "8,10,32,56,128,226,512,992,2048,4000,8192,16256"),
 ("S6-154long", "6,4,20,12,28,8,72,40,88,24,104,56,120,16,272"),
 ("S6-26seed", "6,1,20,2,28,1,72,6,88,4,104,14,120"),
 ("S6-1749", "1,3,7,5,15,13,9,11,31,29,25,27,17,19"),
 ("S6-tree", "0,1,2,4,5,7,8,11,12,14,15,18,19,21,22,26"),
 ("S6-tree", "1,2,7,8,13,14,29,30,35,36,51,52,57,58,95"),
 ("S6-18cyc", "1,5,11,7,1,29,73,81,89,191,287,197,101,557"),
 ("S6-154", "\"rule 154\" cellular automaton"),
 ("S6-1749", "totalistic cellular automaton Gray code"),
 ("S6-tree", "sandpile tree bijective base"),
]
out = {}
for cid, q in Q:
    r = oeis.search(q, candidate=cid)
    print(cid, "|", q, "| count", r["count"], "err", r["error"], "qid", r["qid"])
    for x in r["results"][:5]: print("     ", x["number"], x["name"][:110])
    out[q] = (r["qid"], [(x["number"], x["name"]) for x in r["results"][:5]])
json.dump(out, open("areas/automata/data/prior1.json","w"))
