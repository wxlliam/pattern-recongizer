import sys, json
sys.path.insert(0, ".")
from hunter.prior_art import oeis, arxiv
W = ["avoid", "pattern", "cyclic perm", "derangement", "vincular", "ascent sequence", "inversion sequence", "consecutive", "Claesson", "fixed point"]
out = {}
for an, cand in [("A000085","S3-cycinv"),("A005043","S3-riordan"),("A135307","S3-uddu"),("A001037","S3-lyndon"),("A006603","S3-schroder-der"),
                 ("A098569","S3-A101"),("A047970","S3-A021v"),("A030186","S3-der3412"),("A162970","S3-totdes"),("A187306","S3-riordan"),("A002026","S3-riordan")]:
    r = oeis.mentions(an, W, candidate=cand)
    e = r["entry"]
    print("==", an, e["name"][:90] if e else None, "FOUND:", r["found"])
    if e:
        for line in e["text"].split("\n"):
            if any(w in line.lower() for w in ("avoid", "cyclic", "derange", "ascent seq", "inversion seq")):
                print("     |", line[:230])
qs = [("S3-cycinv", 'all:"cyclic permutations" AND all:"vincular"'),
      ("S3-cycinv", 'all:"cyclic permutations" AND all:"pattern" AND all:"involutions" AND all:avoiding'),
      ("S3-lyndon", 'all:"cyclic permutations" AND all:avoiding AND all:"Lyndon"'),
      ("S3-lyndon", 'all:"cyclic permutations" AND all:"consecutive pattern"'),
      ("S3-uddu", 'all:"fixed points" AND all:"consecutive patterns" AND all:"321-avoiding"'),
      ("S3-uddu", 'all:"pattern-avoiding" AND all:"consecutive" AND all:"classical" AND all:"Dyck paths" AND all:"UDDU"'),
      ("S3-schroder-der", 'all:derangements AND all:"pattern-avoiding" AND all:"Schroder"'),
      ("S3-riordan", 'all:derangements AND all:"vincular patterns"')]
for cand, q in qs:
    r = arxiv.search(q, max_results=8, candidate=cand)
    print("## arxiv", q, r["qid"], r["error"])
    for x in r["results"]: print("     -", x["id"], x["year"], x["title"][:110])
