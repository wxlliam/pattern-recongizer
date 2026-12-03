"""Second pass over the ledger after both families were proved (appends updated records; run once after record.py)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from hunter.ledger import Ledger
from hunter.prior_art import arxiv
L = Ledger("S1-partitions")
qids = []
for q in ["partition identity gap conditions residue classes major index MacMahon conjugate multiplicities",
          "partitions consecutive parts difference depends on residues modulo m equinumerous parts congruent multiples of m"]:
    r = arxiv.search(q, max_results=8, candidate="S1-0001")
    qids.append(r.get("qid"))
    print(q[:50], [(x.get("id"), x.get("title", "")[:70]) for x in r.get("results", [])])
c = L.get("S1-0001")
L.update("S1-0001", status="lemma", truth="Proven",
         truth_detail="proof in areas/partitions/proofs/S1-0001.md (conjugation; the gap rule becomes m_j = g_j + m t_j; Abel summation; MacMahon's major-index theorem for words; Euler). Key step checked by an_proof.py; statement checked to n = 300 on 65 instances (check_S1-0001.py) and to n = 150 on 80 random instances.",
         drop_reason="proved in half a page (found while writing up): conjugation reduces it to MacMahon's equidistribution of the major index over rearrangements of a word; kept as the main result of this hunt, statement not found in the literature searched",
         searches=c.searches + qids,
         notes="Was a survivor until the proof was found at minute 52. Holds for all m >= 2 (m = 2 is S1-0003). The proof shows more: only 'r_i distinct in [0, M-1], r_i = i mod m' is used.")
c = L.get("S1-0002")
L.update("S1-0002", status="lemma", truth="Proven",
         truth_detail="proof in areas/partitions/proofs/S1-0002.md (conjugation; the exponent sum_j j (c rho_{j+1} + rho_j) = sum_j rho_j (mK(j-1)+1) is additive in independent residues rho_j). Key step checked by an_proof.py; statement checked to n = 300 for m = 2..7, K = 1..5 (check_S1-0002.py).",
         drop_reason="proved in ten lines (found while writing up): after conjugation the residues of the parts are independent and the weight is additive; statement not found in the literature searched",
         notes="Was a survivor for 15 minutes. Same argument covers every additive gap matrix D[a][b] = u(a) + v(b).")
L.update("S1-0003", truth_detail="m = 2 case of proofs/S1-0001.md (r_1 = 2a+1, M = 2a+2b+2); direct version: strict chain sums + the Durfee-rectangle identity sum_s x^s Q^{s^2}/((Q;Q)_s (x;Q)_{s+1}) = 1/(x;Q)_inf. Checked for k = 2..8, all a, n <= 150 (an_mm.py) and n <= 300 (gapdp.py).")
L.update("S1-0004", truth_detail="(m,K) = (2,2) case of proofs/S1-0002.md; refined check S_n(q)(q^2;q^2)_n = q^{n^2} in an_03.py; n <= 300 numerically (gapdp.py)")
L.update("S1-0005", truth="Proven", truth_detail="additive gap matrix u = (0,1), v = (0,3): proofs/S1-0002.md, last paragraph, gives (-q^3;q^4)_inf/(q^2;q^2)_inf; checked to n = 300")
L.update("S1-0006", notes="The transfer sum W of proofs/S1-0001.md is this chain sum before MacMahon's theorem is applied, so the proof of S1-0001 implies it via the reduction used in an_chain.py; that reduction was not re-derived in writing, hence the label stays Tested.")
L.update("S1-0007", truth="Proven", truth_detail="r_j = j, M = mk in proofs/S1-0001.md; checked to n = 300 for m = 3..7, k = 1..5")
g = json.load(open(HERE + "/out/g7_interacting.json"))
L.update("S1-0032", notes="Classification by the two proved mechanisms (cyclic: D[a][b] = (r_b - r_a) mod M; additive: D[a][b] = u(a) + v(b)): m = 2: 19 hits = 5 cyclic + 2 additive + 12 other (Rogers-Ramanujan, Goellnitz-Gordon, little Goellnitz and twists); m = 3: 43 = 6 + 2 + 35 other (of which RR mod 3, Schur and 5 Schur companions, Capparelli [[3,4,5],[5,6,4],[4,2,6]] are classical; about 24 are mixed matrices, e.g. [[0,1,2],[2,0,1],[4,2,0]] <-> parts not = 5 mod 6); m = 4: 40 = 3 + 0 + 37 other, not inspected. All are inside the class handled by lemma 5 of proofs/lemmas.md (gf = 1/(q^m;q^m)_inf times a transfer sum over residue sequences), so each is provable in principle by evaluating that sum.")
from collections import Counter
print(Counter(c.status for c in L.all()), Counter(c.truth for c in L.all()), Counter(c.novelty for c in L.all()))
json.dump(qids, open(HERE + "/out/searches3.json", "w"))
