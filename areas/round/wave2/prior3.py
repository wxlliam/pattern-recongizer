import json
from w2lib import *
from hunter.prior_art import oeis, arxiv
TAG = "S2-w2-gdet"; q = []
for name, terms in {"x=0": [1, 6, 280, 103488, 304432128, 7142306316288], "x=1": [1, 10, 840, 576576, 3203785728, 143495426899968], "x=2": [1, 14, 1848, 2114112, 20290642944],
                    "x=2 odd": [1, 7, 231, 33033, 19815081], "x=3": [1, 18, 3432, 6067776], "x=3 odd": [1, 9, 429, 94809, 91869921]}.items():
    r = oeis.lookup_local(terms, candidate=TAG, min_terms=4, note=name); w = oeis.search(",".join(map(str, terms[1:6])), candidate=TAG, note=name)
    q += [r["qid"], w["qid"]]
    print(name, [(a, n[:70]) for a, n, _ in r["hits"][:3]], [(x["number"], x["name"][:60]) for x in w["results"][:3]], w["error"])
for qq in ['all:determinant AND all:"trinomial" AND all:"alternating sign matrices"', 'all:"determinant" AND all:"1+2z+2z^2"', 'all:"2-enumeration" AND all:determinant AND all:"Schroder paths" AND all:"product"',
           'all:"Aztec" AND all:"Lindstrom-Gessel-Viennot" AND all:"quarter-turn"', 'all:"determinant evaluation" AND all:"Gegenbauer" AND all:"coefficients" AND all:"product formula"',
           'ti:"determinant" AND all:"Krattenthaler" AND all:"trinomial coefficients"']:
    w = arxiv.search(qq, max_results=6, candidate=TAG); q.append(w["qid"])
    print("arXiv", qq, "->", [(x["id"], x["title"][:70]) for x in w["results"][:4]], w["error"])
w = oeis.search("determinant trinomial coefficient 1+2x+2x^2", candidate=TAG, note="keyword"); q.append(w["qid"]); print("kw", [(x["number"], x["name"][:60]) for x in w["results"][:4]])
m = oeis.mentions("A006139", ["determinant", "Hankel", "Toeplitz"], candidate=TAG); print("A006139 mentions", m["found"], (m["entry"] or {}).get("name", "")[:80])
json.dump(q, open("out/prior3.json", "w"))
