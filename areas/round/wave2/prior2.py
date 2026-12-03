"""Prior-art lookups, part 2: central-binomial atoms, Delannoy a0=3, Schroeder a0=0, one-sided FH, trinomial determinants."""
import json
from w2lib import *
from hunter.prior_art import oeis, arxiv
out = {}
def L(tag, name, terms):
    r = oeis.lookup_local(terms, candidate=tag, min_terms=4, note=name)
    w = oeis.search(",".join(map(str, terms[1:6])), candidate=tag, note=name)
    out.setdefault(tag, []).extend([r["qid"], w["qid"]])
    print(tag, name, "| local:", [(a, n[:60]) for a, n, _ in r["hits"][:3]], "| web:", [(x["number"], x["name"][:60]) for x in w["results"][:3]], w["error"], flush=True)
L("S2-w2-atoms", "num cbin a0=1 +H0", [1, 7, 693, 1062347, 25663369065])
L("S2-w2-atoms", "num cbin a0=1 +H1 (J1)", [3, 77, 29887, 181661337])
L("S2-w2-atoms", "num cbin a0=1 -H1 (s')", [1, 21, 7293, 41045225, 3721188514425])
L("S2-w2-atoms", "num cbin a0=1 -H2 (s)", [5, 429, 600457, 13569551385])
L("S2-w2-del3", "D a0=3 +H0", [6, 60, 3080, 528528, 410288736])
L("S2-w2-del3", "D a0=3 +H1", [6, 140, 12936, 4756752, 6974908512])
L("S2-w2-del3", "D a0=3 -H2", [10, 420, 72072, 50059152, 140132252832])
L("S2-w2-del3", "D a0=3 -H1 nonzero", [100, 2944656, 23075110966336])
L("S2-w2-schr", "R a0=0 +H1", [2, 20, 840, 144144, 100118304])
L("S2-w2-schr", "R a0=0 -H1", [2, 28, 1176, 232848, 161729568])
L("S2-w2-schr", "R a0=0 +H0 nonzero", [16, 28224, 13616089344])
for tag, q in [("S2-w2-atoms", 'all:"central binomial coefficients" AND all:"Toeplitz" AND all:determinant'),
               ("S2-w2-atoms", 'all:"associated Jacobi polynomials" AND all:"Hankel determinant"'),
               ("S2-w2-atoms", 'all:"Toeplitz+Hankel" AND all:determinant AND all:"binomial"'),
               ("S2-w2-atoms", 'all:"Toeplitz plus Hankel" AND all:"exact" AND all:"determinant" AND all:"Fisher-Hartwig"'),
               ("S2-w2-del3", 'all:"Delannoy numbers" AND all:determinant AND all:"alternating sign matrices"'),
               ("S2-w2-del3", 'all:"Schroder paths" AND all:"Toeplitz"'),
               ("S2-w2-schr", 'all:"Schroder numbers" AND all:"Hankel" AND all:"Toeplitz" AND all:determinant'),
               ("S2-w2-onesided", 'all:"Toeplitz" AND all:"Hankel" AND all:"determinant" AND all:"triangular" AND all:"binomial"'),
               ("S2-w2-onesided", 'all:"Basor" AND all:"Ehrhardt" AND all:"Toeplitz+Hankel" AND all:"determinant computations"'),
               ("S2-w2-trinomial", 'all:"trinomial coefficients" AND all:determinant AND all:"product formula"'),
               ("S2-w2-trinomial", 'all:determinant AND all:"central trinomial" AND all:"closed form"')]:
    w = arxiv.search(q, max_results=6, candidate=tag)
    out.setdefault(tag, []).append(w["qid"])
    print("arXiv", tag, q, "->", [(x["id"], x["title"][:70]) for x in w["results"][:4]], w["error"], flush=True)
for a in ["A007341", "A059490", "A059488"]:
    m = oeis.mentions(a, ["square", "Toeplitz", "Delannoy", "Hankel"], candidate="S2-w2-misc")
    print(a, m["found"], (m["entry"] or {}).get("name", "")[:80]); out.setdefault("S2-w2-misc", [])
json.dump(out, open("out/prior2.json", "w"), indent=1)
