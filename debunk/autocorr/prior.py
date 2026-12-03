import json, sys
from hunter.prior_art import arxiv, oeis
C = "S6-0030"
qs = [
 'all:"Coven" AND all:"cellular automata" AND all:aperiodic',
 'all:"Coven cellular automata"',
 'all:"block maps" AND all:Coven AND all:entropy',
 'all:"cellular automata" AND all:autocorrelation AND all:"periodic points" AND all:word',
 'all:"cellular automaton" AND all:"autocorrelation" AND all:pattern AND all:flip',
 'all:"prevalence of odometers"',
 'all:"cellular automata" AND all:odometer AND all:Coven',
 'all:"Guibas" AND all:"Odlyzko" AND all:"cellular automata"',
 'all:"toggle" AND all:"cellular automaton" AND all:"cycle lengths" AND all:ring',
 'all:"periodic points" AND all:"cellular automata" AND all:"correlation polynomial"',
 'all:"autocorrelation" AND all:"binary word" AND all:"functional graph"',
 'all:"almost equicontinuous" AND all:"cellular automata" AND all:Coven',
]
for q in qs:
    try:
        res = arxiv.search(q, max_results=8, candidate=C)
    except Exception as e:
        print("ERR", q, e); continue
    print("Q:", q, "| qid:", res.get("qid") or res.get("id"))
    for h in (res.get("hits") or res.get("results") or [])[:8]:
        print("   ", h.get("id"), "|", h.get("title"), "|", (h.get("authors") or "")[:60] if isinstance(h.get("authors"), str) else h.get("authors"))
    sys.stdout.flush()
