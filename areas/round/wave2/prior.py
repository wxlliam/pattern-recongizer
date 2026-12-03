"""Prior-art lookups for the wave-2 quarter-Jacobi cluster (all logged in ledger/queries.jsonl with candidate tag S2-w2-cluster)."""
import json, sys
from w2lib import *
from hunter.prior_art import oeis, arxiv
TAG = "S2-w2-cluster"
seqs = {
 "X  |det[D|i-j| - D(i+j+2)]|/4^n": [3, 15, 385, 33033, 12821523, 17945858359, 109079821431009, 2465062847089301745],
 "C  odd part of det[P|i-j|(0)+P(i+j)(0)]": [1, 1, 7, 147, 14553, 5054049, 7747696671, 43604271643075],
 "E  odd part of FH +H1": [3, 21, 539, 53361, 20711691, 31750364789, 192987376377939],
 "s  sqrt|W_(2m+1)|/2^(2m+1)": [1, 5, 429, 600457, 13569551385, 4932325929149325],
 "s' sqrt of Schroeder +H0 /4": [1, 21, 7293, 41045225],
 "B  odd part A059488": [1, 3, 35, 1617, 297297, 217965891, 637893692579],
 "Xratio numerators": [5, 77, 429, 2717, 4199, 66861],
}
out = {}
for k, v in seqs.items():
    r = oeis.lookup_local(v, candidate=TAG, min_terms=4, note=k)
    w = oeis.search(",".join(map(str, v[1:6])), candidate=TAG, note=k)
    out[k] = {"local": [(a, n[:80]) for a, n, _ in r["hits"][:4]], "local_qid": r["qid"], "web": [(x["number"], x["name"][:80]) for x in w["results"][:4]], "web_qid": w["qid"], "web_err": w["error"]}
    print(k, "| local:", out[k]["local"], "| web:", out[k]["web"], w["error"])
for q in ["Toeplitz Hankel determinant Schroeder numbers", "Toeplitz Hankel determinant Legendre polynomials", "Delannoy Toeplitz determinant", "2-enumeration alternating sign matrices Jacobi Hankel determinant"]:
    w = oeis.search(q, candidate=TAG, note="keyword"); out["kw:" + q] = {"web": [(x["number"], x["name"][:80]) for x in w["results"][:6]], "web_qid": w["qid"]}
    print("OEIS kw", q, "->", out["kw:" + q]["web"][:4], w["error"])
for q in ['all:"Toeplitz" AND all:"Hankel" AND all:"Schroder numbers"', 'all:"Toeplitz+Hankel" AND all:"Fisher-Hartwig" AND all:"exact"', 'all:"Toeplitz plus Hankel" AND all:"Jacobi" AND all:determinant',
          'all:"Hankel determinant" AND all:"Delannoy" AND all:"Schroder"', 'all:"Toeplitz" AND all:"Legendre polynomials" AND all:determinant AND all:"product formula"',
          'all:"2-enumeration" AND all:"alternating sign matrices" AND all:"Hankel"', 'all:"Toeplitz minus Hankel" AND all:determinant AND all:"nonintersecting"']:
    w = arxiv.search(q, max_results=8, candidate=TAG)
    out["arxiv:" + q] = {"qid": w["qid"], "hits": [(x["id"], x["title"][:90]) for x in w["results"]], "err": w["error"]}
    print("arXiv", q, "->", out["arxiv:" + q]["hits"][:5], w["error"])
json.dump(out, open("out/prior.json", "w"), indent=1)
