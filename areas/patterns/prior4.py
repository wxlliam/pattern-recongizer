import sys
sys.path.insert(0, ".")
from hunter.prior_art import oeis, arxiv
W = ["avoid", "Cayley", "ordered set partition", "ballot", "pattern", "vincular", "weak order", "preferential"]
for an, cand in [("A151498","S3-C1"),("A059715","S3-C2"),("A151128","S3-C3"),("A026671","S3-C4"),("A035009","S3-C5"),("A086972","S3-C6"),
                 ("A207556","S3-C7"),("A207433","S3-C7"),("A158691","S3-C9"),("A226316","S3-Ccal")]:
    r = oeis.mentions(an, W, candidate=cand)
    e = r["entry"]
    print("==", an, e["name"][:150] if e else None, "FOUND:", r["found"])
    if e:
        k = 0
        for line in e["text"].split("\n"):
            if any(w in line.lower() for w in ("cayley", "avoid", "ordered set", "g.f.", "ballot")) and k < 6:
                print("     |", line[:210]); k += 1
qs = [("S3-C", 'all:"Cayley permutations" AND all:"vincular"'),
      ("S3-C", 'all:"Cayley permutations" AND all:"pattern avoidance"'),
      ("S3-C", 'all:"ordered set partitions" AND all:"vincular patterns"'),
      ("S3-C2", 'all:"multi-directed animals" AND all:"pattern"'),
      ("S3-C2", 'all:"Cayley permutations" AND all:"heaps"'),
      ("S3-C1", 'all:"Cayley permutations" AND all:"quadrant" AND all:walks'),
      ("S3-C1", 'all:"pattern-avoiding" AND all:"words" AND all:"walks in the quarter plane" AND all:bijection'),
      ("S3-C9", 'all:"Cayley permutations" AND all:"Fishburn"')]
for cand, q in qs:
    r = arxiv.search(q, max_results=8, candidate=cand)
    print("## arxiv", cand, q, r["qid"], r["error"])
    for x in r["results"]: print("     -", x["id"], x["year"], x["title"][:110])
