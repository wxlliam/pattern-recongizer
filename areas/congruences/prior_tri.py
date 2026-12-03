import sys, json
sys.path.insert(0, ".")
from hunter.prior_art import oeis, arxiv
cid = "S5-0001"
out = {}
seqs = {"T(4,3)": [1, 4, 22, 136, 886, 5944, 40636, 281488, 1968934], "T(7,12)": [1, 7, 73, 847, 10321, 129367, 1651609],
        "T(5,4)": [1, 5, 33, 245, 1921, 15525, 127905], "T(4,2)": [1, 4, 20, 112, 664, 4064], "T(4,1)": [1, 4, 18, 88, 454, 2424]}
for nm, t in seqs.items():
    r = oeis.lookup_local(t, candidate=cid, note=nm)
    print(nm, r["qid"], [(h[0], h[1][:70]) for h in r["hits"][:3]])
    out[nm] = {"qid": r["qid"], "hits": [h[0] for h in r["hits"][:3]]}
    for h in r["hits"][:1]:
        m = oeis.mentions(h[0], ["mod p^2", "(mod p", "congruen", "Sun", "Tauraso", "p^2"], candidate=cid)
        print("   mentions", h[0], m["found"])
        if m["entry"]:
            txt = m["entry"]["text"]
            for line in txt.split("\n"):
                if "mod p" in line or "congruen" in line.lower():
                    print("     >", line[:300])
        out[nm]["mentions"] = m["found"]
qs = ['all:"generalized central trinomial coefficients" AND all:congruences',
      'all:"central trinomial" AND all:"modulo p^2" AND all:sum',
      'ti:"polynomial congruences" AND au:Tauraso',
      'all:Delannoy AND all:congruences AND au:Sun',
      'all:"Legendre polynomials" AND all:congruences AND all:"mod p^2" AND all:"sum_{k=0}^{p-1}"',
      'all:"central binomial coefficients" AND all:"Lucas sequences" AND all:congruences AND au:Tauraso']
for q in qs:
    r = arxiv.search(q, max_results=8, candidate=cid)
    print("ARXIV", q, r["qid"], r["error"])
    for x in r["results"]:
        print("    ", x["id"], x["year"], x["title"][:110], "|", ",".join(x["authors"][:2]))
    out[q] = r["qid"]
json.dump(out, open("areas/congruences/data/prior_tri.json", "w"))
