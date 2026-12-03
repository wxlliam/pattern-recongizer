import sys
sys.path.insert(0, ".")
from hunter.prior_art import oeis, arxiv
W = ["avoid", "ascent sequence", "inversion sequence", "restricted growth", "vincular", "consecutive", "set partition", "Fishburn", "derangement", "Cayley"]
for an, cand in [("A000110","S3-A21-0"),("A108304","S3-A02-1"),("A005425","S3-A12-0_21-0"),("A207081","S3-I011_12-0"),("A121690","S3-A121690"),
                 ("A124380","S3-A124380"),("A026898","S3-A026898"),("A106228","S3-A106228"),("A160181","S3-A160181"),("A279555","S3-A279555"),
                 ("A249560","S3-A249560"),("A105633","S3-A105633"),("A025242","S3-A025242"),("A034943","S3-A034943"),("A122584","S3-sq231"),
                 ("A000957","S3-fine"),("A087626","S3-A087626"),("A102407","S3-A102407"),("A187256","S3-A187256"),("A114465","S3-A114465")]:
    r = oeis.mentions(an, W, candidate=cand)
    e = r["entry"]
    print("==", an, e["name"][:90] if e else None, "FOUND:", r["found"])
    if e:
        k = 0
        for line in e["text"].split("\n"):
            if any(w in line.lower() for w in ("ascent seq", "inversion seq", "restricted growth", "vincular", "derange", "squares", "avoid")) and k < 7:
                print("     |", line[:200]); k += 1
qs = [("S3-xIA", 'all:"inversion sequences" AND all:"ascent sequences" AND all:"vincular"'),
      ("S3-xIA", 'all:"ascent sequences" AND all:"vincular patterns"'),
      ("S3-xIR", 'all:"inversion sequences" AND all:"set partitions" AND all:"011" AND all:avoiding'),
      ("S3-xIR", 'all:"restricted growth functions" AND all:"consecutive patterns"'),
      ("S3-xIR", 'all:"set partitions" AND all:"vincular patterns"'),
      ("S3-cycinv", 'all:"cyclic permutations" AND all:"pattern avoidance" AND all:"consecutive"'),
      ("S3-cycinv", 'all:"cycle type" AND all:"vincular pattern" AND all:permutations'),
      ("S3-uddu", 'all:"321-avoiding" AND all:"consecutive pattern" AND all:"fixed points"'),
      ("S3-uddu", 'all:"classical and consecutive" AND all:"pattern avoidance"'),
      ]
for cand, q in qs:
    r = arxiv.search(q, max_results=8, candidate=cand)
    print("## arxiv", q, r["qid"], r["error"])
    for x in r["results"]: print("     -", x["id"], x["year"], x["title"][:110])
