import sys
sys.path.insert(0, "debunk/cyclicgap")
from hunter.prior_art import oeis, arxiv
from attack1 import A_dp, A_brute, B_count, partitions
qids = []
inst = [(3,6,(0,1,2)), (3,6,(0,4,2)), (3,6,(0,1,5)), (3,6,(0,4,5)), (2,4,(0,1)), (2,4,(0,3)), (2,6,(0,3)), (2,6,(0,1)),
        (3,9,(0,1,2)), (3,9,(0,4,8)), (4,8,(0,1,2,3)), (4,8,(0,5,2,7)), (5,10,(0,6,2,8,4)), (3,12,(0,1,2))]
for (m, M, r) in inst:
    a = A_dp(45, m, M, r)
    res = oeis.lookup_local(a[:40], candidate="S1-0001", note=f"debunk cyclicgap A(n) m={m} M={M} r={r[1:]}")
    qids.append(res["qid"])
    print((m, M, r[1:]), a[:16], res["qid"])
    for h in res["hits"][:5]: print("     ", h[0], h[1][:150], "|", h[2])
# Russell (arXiv:2307.16753) Theorem 8 dilated: partitions whose set of part sizes has no two neighbours
# in the linear order 1,3,2,4,6,5,7,9,8,...  ==  instance (3,6,(1,2))
def russell(n):
    c = 0
    for p in partitions(n):
        s = set(p); ok = True
        for x in s:
            k, t = divmod(x, 3)
            if t == 1 and x + 2 in s: ok = False
            if t == 0 and x - 1 in s: ok = False
            if t == 2 and x + 2 in s: ok = False
        c += ok
    return c
a = A_brute(30, 3, 6, (0, 1, 2))
assert [russell(n) for n in range(31)] == a
print("Russell Thm 8 (dilation j_a->3j-2, j_b->3j, j_c->3j-1) == A(n) for (3,6,(1,2)) to n=30: OK")
for q in ['id:2602.15232', 'id:2201.03015', 'id:2508.11766', 'all:"sequence-avoiding partitions"', 'all:"MacMahon\'s partition identity" AND all:refinement',
          'all:"alternating sum type" AND all:partitions', 'all:"Xiong" AND all:"Keith" AND all:"conjecture" AND all:partitions', 'all:Subbarao AND all:MacMahon AND all:Andrews AND all:bijective AND all:partition']:
    r = arxiv.search(q, max_results=8, candidate="S1-0001", note="debunk cyclicgap")
    qids.append(r["qid"]); print("##", q, r["qid"], r.get("error"))
    for o in r["results"]:
        print("   ", o["id"], o["year"], o["title"][:110], "|", ", ".join(o["authors"][:3]))
        if q.startswith("id:"): print("      ", o["summary"][:700])
print(qids)
