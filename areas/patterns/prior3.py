import sys
sys.path.insert(0, ".")
from hunter.prior_art import oeis, arxiv
T = {
 "S3-cycinv": [("terms", "1,2,4,10,26,76,232,764 cyclic permutations avoiding"), ("kw", '"cyclic permutations" vincular involutions avoiding')],
 "S3-uddu": [("terms", "1,2,4,9,23,63,178,514,1515,4545"), ("kw", '"321-avoiding" "consecutive pattern" fixed points')],
 "S3-X1": [("terms", "1,2,5,15,52,204,893,4313,22767,130299")],
 "S3-X2": [("terms", "1,2,5,14,45,164,669,3012,14789,78430"), ("terms", "1,2,5,14,44,154,597,2547,11880,60188")],
 "S3-X4": [("terms", "1,2,4,9,25,83,307,1242,5516,26659")],
 "S3-X5": [("terms", "1,2,5,14,44,153,582,2399,10633,50352"), ("terms", "1,2,5,14,44,152,572,2325,10142,47219"), ("terms", "1,2,5,15,51,190,762,3256,14718,69996")],
 "S3-X8": [("terms", "1,2,5,15,51,192,789,3504,16689,84717")],
 "S3-X9": [("terms", "1,2,6,20,67,223,742,2484,8399,28731")],
 "S3-X10": [("terms", "1,2,5,13,34,90,243,672,1906,5544")],
 "S3-X11": [("terms", "1,2,4,9,21,52,136,376,1096,3359")],
 "S3-schroder-der": [("kw", "derangements avoiding 4321 3421 Schroeder")],
 "S3-A207081": [("kw", "A207081 inversion sequences")],
}
for cand, qs in T.items():
    for kind, q in qs:
        r = oeis.search(q, candidate=cand)
        print("## oeis", cand, q, r["qid"], r["error"], [(x["number"], x["name"][:60]) for x in r["results"][:4]])
qs = [("S3-X8", 'all:"inversion sequences" AND all:"restricted growth" AND all:"consecutive"'),
      ("S3-X8", 'all:"set partitions" AND all:"consecutive patterns" AND all:"restricted growth"'),
      ("S3-X4", 'all:"inversion sequences" AND all:permutations AND all:"vincular" AND all:"consecutive" AND all:equinumerous'),
      ("S3-X9", 'all:"inversion sequences" AND all:"1342" AND all:"2341"'),
      ("S3-X9", 'all:"inversion sequences" AND all:"permutations avoiding" AND all:"four patterns of length four"'),
      ("S3-X1", 'all:"inversion sequences" AND all:"Fishburn" AND all:"vincular"'),
      ("S3-X10", 'all:"ascent sequences" AND all:"inversion sequences" AND all:"pairs of patterns" AND all:vincular'),
      ("S3-schroder-der", 'all:derangements AND all:"pattern-avoiding" AND all:"fixed points" AND all:"4321"'),
      ("S3-schroder-der", 'all:"fixed points" AND all:"Schroder" AND all:"pattern avoiding permutations"'),
      ("S3-A207081", 'all:"restricted growth" AND all:"vincular" AND all:"generating function"'),
      ("S3-A207081", 'all:"inversion sequences" AND all:"011" AND all:"vincular"'),
      ("S3-cycinv", 'all:"cyclic permutations" AND all:"avoiding" AND all:"consecutive patterns" AND all:"one-line"'),
      ]
for cand, q in qs:
    r = arxiv.search(q, max_results=6, candidate=cand)
    print("## arxiv", cand, q, r["qid"], r["error"])
    for x in r["results"]: print("     -", x["id"], x["year"], x["title"][:110])
