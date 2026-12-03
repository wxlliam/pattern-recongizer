from hunter.prior_art import arxiv
qs = ['all:"flat partitions"', 'all:"Stockhofe-Keith"', 'all:"Xiong" AND all:"Keith" AND all:"MacMahon"',
      'all:"MacMahon" AND all:"Russell" AND all:partition AND all:"modulo 6"',
      'all:"partitions with modular multiplicities"', 'all:"length type" AND all:"alternating sum type"',
      'all:"m-regular partitions" AND all:"m-flat partitions"', 'all:partitions AND all:"gap conditions" AND all:"residue classes" AND all:"infinite product"',
      'all:"Glaisher" AND all:"weighted words"', 'all:"Rogers-Ramanujan-MacMahon type"']
qids = []
for q in qs:
    r = arxiv.search(q, max_results=8, candidate="S1-0001", note="debunk cyclicgap round 2")
    qids.append(r["qid"]); print("##", q, r["qid"], r.get("error"))
    for o in r["results"]:
        print("   ", o["id"], o["year"], o["title"][:110], "|", ", ".join(o["authors"][:3]))
print(qids)
