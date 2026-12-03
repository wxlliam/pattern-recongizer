"""Prior-art lookups for the linear gap family (S1-LIN) and remaining logging; qids stored in out/searches2.json."""
import json, sys
sys.path.insert(0, "areas/partitions"); sys.path.insert(0, ".")
import gapdp
from hunter.prior_art import oeis, arxiv
q = {"S1-LIN": [], "S1-GEN": [], "S1-PS": []}
def lin(m, K, N=40):
    c = m * K - 1
    return gapdp.count([[c * r + rp for rp in range(m)] for r in range(m)], m, N)
for (m, K) in [(3, 1), (3, 2), (4, 1), (2, 3)]:
    t = lin(m, K)
    r = oeis.lookup_local(t[1:30], candidate="S1-LIN", note=f"LIN m={m} K={K} local")
    print("local", m, K, {k: (v if k != "hits" else v[:5]) for k, v in r.items()})
    q["S1-LIN"].append(r.get("qid"))
    r = oeis.search(",".join(map(str, t[4:24])), candidate="S1-LIN", note=f"LIN m={m} K={K} terms 4..23")
    print("web", m, K, {k: (v if k != "hits" else v[:5]) for k, v in r.items()})
    q["S1-LIN"].append(r.get("qid"))
for query in ['partition identity difference conditions depending on residue of smaller part modulo m',
              'partitions "gap" "residue" consecutive parts congruent multiples of m parts repeated at most m-1 times identity',
              'partitions parts congruent 1 modulo 3 repeated at most twice multiples of 3 difference conditions',
              'MacMahon partition identity no consecutive parts generalization modulus gap conditions residue classes']:
    r = arxiv.search(query, max_results=8, candidate="S1-LIN")
    print("arxiv:", query[:60], "|", [(h.get("id"), h.get("title", "")[:70]) for h in r.get("hits", [])][:8])
    q["S1-LIN"].append(r.get("qid"))
qq = arxiv.log_external("arxiv-pdf-read", "arXiv:2602.15232 (A. K. Uncu, refinement of MacMahon's partition identity)",
    "Read pages 1-3. Thm 1.3 refines MacMahon's identity (no part appears exactly once <-> parts = 0,2,3,4 mod 6) by the number of odd parts; Thm 1.5 an overpartition companion. Implies the k=3 members of our parity-separation family; does not state the asymmetric members (a != b) nor any residue-class gap family with m >= 3.",
    candidate="S1-PS")
q["S1-PS"].append(qq); q["S1-GEN"].append(qq)
json.dump(q, open("areas/partitions/out/searches2.json", "w"))
print(q)
