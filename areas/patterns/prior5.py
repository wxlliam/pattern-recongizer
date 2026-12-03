import sys
sys.path.insert(0, ".")
from hunter.prior_art import oeis, arxiv
W = ["avoid", "inversion sequence", "ascent sequence", "pattern", "vincular"]
for an, cand in [("A001181","S3-baxter"),("A254314","S3-somos"),("A254316","S3-somos"),("A121988","S3-multi"),("A129442","S3-multi"),("A049401","S3-syt5"),
                 ("A084261","S3-A084261"),("A127782","S3-A127782"),("A138265","S3-A138265"),("A225588","S3-A225588"),("A229046","S3-A229046")]:
    r = oeis.mentions(an, W, candidate=cand)
    e = r["entry"]
    print("==", an, e["name"][:110] if e else None, "FOUND:", r["found"])
    if e:
        k = 0
        for line in e["text"].split("\n"):
            if any(w in line.lower() for w in ("inversion seq", "ascent seq", "vincular")) and k < 4:
                print("     |", line[:230]); k += 1
for cand, q in [("S3-baxter", 'all:"inversion sequences" AND all:"Baxter numbers"'), ("S3-baxter", 'all:"inversion sequences" AND all:"Baxter" AND all:"vincular"'),
                ("S3-somos", 'all:"ascent sequences" AND all:"Hankel" AND all:"Somos"'), ("S3-multi", 'all:"inversion sequences" AND all:"multiplihedron"')]:
    r = arxiv.search(q, max_results=6, candidate=cand)
    print("## arxiv", cand, q, r["qid"], r["error"])
    for x in r["results"]: print("     -", x["id"], x["year"], x["title"][:110])
