"""Writes the S1-partitions ledger entries (run once; ids are assigned in order, survivors first).
Usage (repo root):  .venv/bin/python areas/partitions/record.py"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import gapdp
from hunter.ledger import Ledger
from hunter.detect import match

L = Ledger("S1-partitions")
if L.all():
    sys.exit("shard already has entries; not writing again")
AREA = "integer partitions: sum-side = product-side identities"
PY = ".venv/bin/python areas/partitions/"
H = sum(json.load(open(f)).get("rule_sets", 0) for f in glob.glob(HERE + "/out/*.json") if isinstance(json.load(open(f)), dict))
S1 = json.load(open(HERE + "/out/searches1.json")); S2 = json.load(open(HERE + "/out/searches2.json"))
PROD = {}
for f in glob.glob(HERE + "/out/*.json"):
    d = json.load(open(f))
    if isinstance(d, dict):
        for p in d.get("products", []):
            for nm in p["names"]:
                PROD[nm] = (os.path.basename(f), p)

def bits(terms, params):
    return round(match.surplus_bits(terms, fitted_params=params, hypotheses_tried=H), 1)

def gridbits(name):
    f, p = PROD[name]
    return bits(p["terms"][31:61], 1 + sum(1 for e in p["exponents"] if e))

def gapbits(D, m, smin, params, lo=31, hi=300):
    return bits(gapdp.count(D, m, hi, smin)[lo:], params)

def gapcmd(D, m, smin, N, M, res):
    return f"{PY}gapdp.py '{json.dumps(D)}' {m} {'v' if smin is None else smin} {N} {M} '{','.join(map(str, res))}'"

n_added = 0
def add(**kw):
    global n_added
    kw.setdefault("area", AREA); kw.setdefault("hypotheses_tried", H)
    c = L.add(**kw); n_added += 1
    print(c.id, c.status, "|", c.statement[:90])
    return c

OEIS_NOTE = "OEIS local snapshot (contiguous-run match) and OEIS web search on 20 consecutive terms: 0 hits; "
# ------------------------------------------------------------------ survivors
cyc_terms = gapdp.count([[0, 1, 2], [5, 0, 1], [4, 5, 0]], 3, 300)
add(kind="product",
    statement="Cyclic gap family: fix m >= 3, a multiple M of m and residues r_1..r_{m-1} in [1, M-1] with r_j = j (mod m), r_0 = 0. Partitions of n in which consecutive parts x <= y from different classes mod m satisfy y - x >= (r_{y mod m} - r_{x mod m}) mod M (and a smallest part not divisible by m is >= its r) are equinumerous with partitions of n into parts that are multiples of m or = r_j (mod M). Special case GEN(m,k): r_j = j, M = mk: 'a descent of the residue mod m between consecutive distinct parts forces a gap > m(k-1)' <-> parts = 0 (mod m) or = 1..m-1 (mod mk).",
    formal="A(n) = #{partitions x_1 <= ... <= x_l of n : x_1 >= r_{x_1 mod m}; for all i with x_i != x_{i+1} (mod m): x_{i+1} - x_i >= (r_{x_{i+1} mod m} - r_{x_i mod m}) mod M}, B(n) = [q^n] prod_{i>=1} 1/(1-q^{mi}) * prod_{j=1}^{m-1} prod_{i>=0} 1/(1-q^{Mi+r_j}). Claim A(n) = B(n) for all n >= 0, every admissible (m, M, r), m >= 3. Equivalent after conjugation to the chain-sum identity (*) of REPORT.md.",
    source="complete census G7 of gap matrices D[r][r'] on consecutive parts (g7.py, m = 3: 59049 matrices, m = 4: 196608), detector series.periodic_product on counts to n = 30, hits generalized by hand (an_gen.py, an_cyc.py)",
    discovery_range="n <= 30 (grid), confirmed n <= 100 in the grid's second stage",
    truth="Tested to N",
    truth_detail="N = 300: GEN(m,k) for m = 3..7, k = 1..5 and 40 random members (m in 3..6, M/m in 1..5), 0 failures (check_S1-0001.py, independent second implementation, also checked against direct enumeration to n = 22); earlier run: 80 random members to n = 150 (an_cyc.py); the equivalent chain-sum identity with generic exponents to degree 80 (an_chain.py). m = 2 is proved (S1-0003).",
    novelty="Not found by us",
    novelty_detail="OEIS: product sequences for (m,k) = (3,2), (3,3), (4,2) have 0 hits in the local snapshot and the web search. arXiv searches (partition identities with gap conditions depending on residues; MacMahon generalizations) returned MacMahon/Andrews/Russell 2023 (arXiv:2307.16753)/Uncu 2026 (arXiv:2602.15232), all of which concern m = 2; closest unread titles: arXiv:2201.03015 (generalizations of MacMahon and Subbarao), arXiv:2508.11766 (separable integer partition classes with restrictions on consecutive parts). The m = 2 members are Known in the symmetric case (Andrews 1967). Not checked against Russell's thesis in full.",
    status="survivor", surplus_bits=bits(cyc_terms[31:], 5), searches=S1["S1-GEN"] + S2["S1-GEN"],
    script=PY + "check_S1-0001.py 300 40",
    notes="provable in principle by: conjugation (multiplicity of j in the conjugate = pi_j - pi_{j+1}) turns the gap rule into a finite-state transfer over multiplicities, giving the chain-sum identity (*): sum over chains 0 < S_1 < ... < S_r with steps <= m-1 of prod z(S_t)/(1 - z(S_t)) = prod_{S not divisible by m} 1/(1 - z(S)); for fixed (m, M, r) both sides are generating functions of linked partition ideals, so equality is decidable through their q-difference systems (Andrews' linked partition ideal method / computer algebra). m = 2 is Cauchy's identity.")
lin_terms = gapdp.count([[0, 1, 2], [2, 3, 4], [4, 5, 6]], 3, 300)
add(kind="product",
    statement="Linear gap family: for m >= 2, K >= 1, partitions of n in which any two consecutive parts x <= y satisfy y - x >= (mK-1)(x mod m) + (y mod m) are equinumerous with partitions of n into multiples of m (unrestricted) and parts = 1 (mod mK) each used at most m-1 times; equivalently into parts = 1 (mod mK) or multiples of m not = m (mod m^2 K). Example m = 3, K = 1: gap >= 2(x mod 3) + (y mod 3) <-> parts = 0, 1, 4, 6, 7 (mod 9).",
    formal="A(n) = #{x_1 <= ... <= x_l partition of n : x_{i+1} - x_i >= (mK-1)*(x_i mod m) + (x_{i+1} mod m) for all i}; B(n) = [q^n] prod_{i>=1} 1/(1-q^{mi}) * prod_{j>=0} (1 + z_j + ... + z_j^{m-1}), z_j = q^{mKj+1}. Claim A(n) = B(n) for all n >= 0, all m >= 2, K >= 1.",
    source="G7 census hits D = [[0,1],[3,4]] (m = 2) and D = [[0,1,2],[2,3,4],[4,5,6]] (m = 3) recognised as D[r][r'] = c r + r'; family tested with an_lin.py",
    discovery_range="n <= 30 (grid), then n <= 120 for m = 2..5 (an_lin.py)",
    truth="Tested to N",
    truth_detail="N = 300 for all m = 2..7, K = 1..5 (30 instances, 0 failures; check_S1-0002.py, both product forms, direct enumeration to n = 24 for 4 instances). Proved only for (m,K) = (2,2) (S1-0004) and trivially for (2,1).",
    novelty="Not found by us",
    novelty_detail=OEIS_NOTE + "sequences for (m,K) = (3,1), (3,2), (4,1), (2,3). Four arXiv searches (gap conditions depending on the residue of the smaller part; parts = 1 mod 3 repeated at most twice; MacMahon-type generalizations) gave nothing on point; closest unread titles arXiv:2201.03015, arXiv:2508.11766. Found in the last 25 minutes of the budget: prior-art search is thinner than for S1-0001.",
    status="survivor", surplus_bits=bits(lin_terms[31:], 5), searches=S2["S1-LIN"],
    script=PY + "check_S1-0002.py 300",
    notes="provable in principle by the same route as S1-0004 (conjugation + finite-state transfer + a chain sum), or for fixed (m,K) by q-difference equations of linked partition ideals. m = 2 gives (-q;q^{2K})_inf/(q^2;q^2)_inf. Not an instance of S1-0001 (the product side omits a class of multiples of m).")
# ------------------------------------------------------------------ proved here
add(kind="product",
    statement="Parity-separation family (m = 2 case of the cyclic gap family): for a, b >= 0 and k = a+b+1, partitions in which consecutive parts even -> odd differ by >= 2a+1, odd -> even by >= 2b+1, and the smallest odd part is >= 2a+1, are equinumerous with partitions whose odd parts are all = 2a+1 (mod 2k).",
    formal="A_{a,b}(n) = #{partitions of n, repeats allowed, consecutive parts x < y of opposite parity: y - x >= 2a+1 if x even, >= 2b+1 if x odd; smallest odd part >= 2a+1} = [q^n] 1/((q^2;q^2)_inf (q^{2a+1};q^{2a+2b+2})_inf).",
    source="G7 census m = 2 (243 gap matrices) and G6 p = 1; generalized in an_mm.py",
    discovery_range="n <= 30", truth="Proven",
    truth_detail="proof in areas/partitions/proofs/PS.md (conjugation + Cauchy/Durfee-type identity); also checked for k = 2..8, all a, n <= 150",
    novelty="Not found by us",
    novelty_detail="symmetric members a = b are Known (Andrews 1967: odd multiplicities >= 2r+1 <-> parts even or = 2r+1 mod 4r+2, conjugated; a = b = 1 is MacMahon's identity conjugated); the k = 3 members follow from MacMahon + Uncu 2026 Thm 1.3 (arXiv:2602.15232). The asymmetric / even-k members were not found in OEIS (local + web) or in 8 arXiv/OEIS queries.",
    status="lemma", drop_reason="proved in half a page by conjugation and Cauchy's identity; a parametric extension of Andrews 1967",
    surplus_bits=gapbits([[0, 3], [5, 0]], 2, None, 4), searches=S1["S1-PS"] + S2["S1-PS"],
    script=PY + "an_mm.py ; " + gapcmd([[0, 3], [5, 0]], 2, None, 300, 8, [0, 2, 3, 4, 6]))
add(kind="product",
    statement="Partitions in which odd parts are distinct and no part exceeds an odd part by 1 or 2 are equinumerous with partitions into parts = 0, 1, 4, 5, 6 (mod 8); generating function (-q;q^4)_inf/(q^2;q^2)_inf.",
    formal="#{partitions of n : consecutive parts x <= y satisfy y - x >= 3 (x mod 2) + (y mod 2)} = [q^n] (-q;q^4)_inf/(q^2;q^2)_inf. Terms n = 0..17: 1,1,1,1,2,3,4,4,6,8,10,11,15,19,24,27,34,42.",
    source="G7 census m = 2, gap matrix [[0,1],[3,4]], smallest part >= 1; also G6 p = 1, m = 4, g = [0,3,0,3]",
    discovery_range="n <= 30", truth="Proven",
    truth_detail="proof in areas/partitions/proofs/X03.md (conjugate, two-state transfer, sum over finite subsets U of q^{sum_{j in U}(4j-3)}); refined check S_n(q)(q^2;q^2)_n = q^{n^2} in an_03.py; n <= 300 numerically",
    novelty="Not found by us",
    novelty_detail="terms not in OEIS (local snapshot + web search, 2 queries); it is the (m,K) = (2,2) member of S1-0002",
    status="lemma", drop_reason="proved by a one-page conjugation argument", surplus_bits=gapbits([[0, 1], [3, 4]], 2, 1, 6),
    searches=S1["S1-X03"], script=gapcmd([[0, 1], [3, 4]], 2, 1, 300, 8, [0, 1, 4, 5, 6]) + " ; " + PY + "an_03.py")
add(kind="product",
    statement="Companion of S1-0004: partitions with smallest part >= 2 whose consecutive parts x <= y satisfy y - x >= 3 if x even and y odd, >= 1 if x odd and y even, >= 4 if both odd (evens may repeat) are equinumerous with partitions into parts = 0, 2, 3, 4, 7 (mod 8).",
    formal="gap matrix D = [[0,3],[1,4]] (rows: class of the smaller part mod 2), smallest part >= 2; count = [q^n] prod over i = 0,2,3,4,7 (mod 8) of 1/(1-q^i)",
    source="G7 census m = 2", discovery_range="n <= 30", truth="Tested to N", truth_detail="n <= 300 (gapdp.py); the proof scheme of S1-0004 applies with the roles of the parities exchanged, not written out",
    novelty="Not found by us", novelty_detail="no separate search; sibling of S1-0004 whose terms have 0 OEIS hits",
    status="duplicate", drop_reason="boundary companion of S1-0004 (same mechanism with parities exchanged)",
    surplus_bits=gapbits([[0, 3], [1, 4]], 2, 2, 6), script=gapcmd([[0, 3], [1, 4]], 2, 2, 300, 8, [0, 2, 3, 4, 7]))
add(kind="equality",
    statement="Chain-sum identity (*): for m >= 2 and weights z(S) = q^{phi(S)} with phi(mi+rho) = e_rho + E i (e_0 = 0, generic positive exponents), the sum over all chains 0 < S_1 < ... < S_r with S_1 <= m-1 and steps <= m-1 of prod_t z(S_t)/(1 - z(S_t)) equals prod over S not divisible by m of 1/(1 - z(S)).",
    formal="sum_{r>=0} sum_{0<S_1<...<S_r, S_1<=m-1, S_{t+1}-S_t<=m-1} prod_t u(S_t) = prod_{S>=1, m does not divide S} 1/(1-z(S)), u = z/(1-z); tested as formal power series identity",
    source="conjugation of the cyclic gap family (an_chain.py)", discovery_range="degree <= 40",
    truth="Tested to N", truth_detail="degree 80 for m = 2..5 with several generic exponent choices (an_chain.py); m = 2 is Cauchy's identity (proved)",
    novelty="Not found by us", novelty_detail="no dedicated search; reformulation of S1-0001",
    status="duplicate", drop_reason="equivalent to S1-0001 under conjugation; kept as the form in which a proof should be attempted",
    surplus_bits=0.0, script=PY + "an_chain.py")
add(kind="product",
    statement="GEN(m,k): partitions in which, whenever consecutive distinct parts x < y have (y mod m) < (x mod m), the gap y - x exceeds m(k-1), are equinumerous with partitions into parts = 0 (mod m) or = 1, ..., m-1 (mod mk).",
    formal="gap matrix D[a][b] = (b - a) mod mk for a != b, D[a][a] = 0, virtual part 0; product residues {0 mod m} u {1..m-1 mod mk}. m = 3, k = 2: D = [[0,1,2],[5,0,1],[4,5,0]] <-> parts = 0,1,2,3 (mod 6).",
    source="G7 census m = 3, 4; an_gen.py", discovery_range="n <= 30", truth="Tested to N", truth_detail="n <= 300 for m = 3..7, k = 1..5 (check_S1-0001.py); n <= 120 for m = 2..7, k = 1..6 (an_gen.py)",
    novelty="Not found by us", novelty_detail="see S1-0001 (0 OEIS hits for (m,k) = (3,2), (3,3), (4,2))",
    status="duplicate", drop_reason="sub-family r_j = j of S1-0001", surplus_bits=bits(cyc_terms[31:], 3), searches=S1["S1-GEN"],
    script=gapcmd([[0, 1, 2], [5, 0, 1], [4, 5, 0]], 3, None, 300, 6, [0, 1, 2, 3]))
# ------------------------------------------------------------------ kills
for f, idx, guess in [("census_K1_w3_m2.json", 0, "parts = 2, 8, 12 (mod 14)"), ("g6_p5_m1.json", 0, "the first Rogers-Ramanujan product (parts = 1, 4 mod 5)"),
                      ("g6_p5_m1.json", 1, "the second Rogers-Ramanujan product (parts = 2, 3 mod 5)")]:
    k = json.load(open(HERE + "/out/" + f))["killed"][idx]
    add(kind="product",
        statement=f"Rule set {k['names'][0]} (defined in {'census.py' if f.startswith('census') else 'g6.py'}) is counted by {guess}.",
        formal=f"count(n) = [q^n] prod_i (1-q^i)^(-e_(i mod {k['modulus']})), Euler exponents for i = 1..{k['modulus']}: {k['exponents']}",
        source=("complete census of window-3 binary rules with period 2 (census.py 1 3 2)" if f.startswith("census") else "G6 grid: gap depends on the position of the part mod 5 (g6.py 5 1)") + ", detector periodic_product at n <= 30",
        discovery_range="n <= 30", truth="Refuted",
        truth_detail=f"fails at n = {k['fails_at']}: count {k['count']}, product {k['product']}",
        novelty="Not found by us", novelty_detail="not searched (refuted before prior-art stage)",
        status="killed", drop_reason=f"kill stage (n <= 100) breaks the product at n = {k['fails_at']}; the Euler exponents agreed for the first 30 terms only" + ("" if f.startswith("census") else " (the position-dependent rule coincides with the Rogers-Ramanujan difference condition until partitions with >= 6 parts appear)"),
        surplus_bits=0.0, script=PY + ("census.py 1 3 2" if f.startswith("census") else "g6.py 5 1"))
# ------------------------------------------------------------------ calibration / known
def known(statement, formal, source, ref, script, sb, status="known", drop=None, kind="product", truth="Proven", td=None):
    add(kind=kind, statement=statement, formal=formal, source=source, discovery_range="n <= 30", truth=truth,
        truth_detail=td or f"classical theorem ({ref}); recomputed here: count = product for all n <= 100 or more",
        novelty="Known", novelty_detail=ref, status=status, drop_reason=drop or ("rediscovery (calibration): " + ref), surplus_bits=sb, script=script)
known("Rogers-Ramanujan: partitions with parts differing by >= 2 (smallest part >= 1, resp. >= 2) <-> parts = +-1 (mod 5), resp. +-2 (mod 5).",
      "gap matrix [[2]], smin = 1 -> residues {1,4} mod 5; smin = 2 -> {2,3} mod 5", "grids G1, G2, G3, G6, G7 and the K=3 census (found in each)",
      "Rogers 1894, Ramanujan, Schur 1917; OEIS A003114, A003106", gapcmd([[2]], 1, 1, 300, 5, [1, 4]), gapbits([[2]], 1, 1, 3))
known("Schur 1926: parts differing by >= 3, multiples of 3 differing by > 3 <-> parts = +-1 (mod 6).",
      "gap matrix [[6,4,5],[5,3,4],[4,5,3]], smin = 1 -> residues {1,5} mod 6", "G1 (m=3: D=[{123},{12},{12}]) and G7 m=3", "Schur 1926; OEIS A003105",
      gapcmd([[6, 4, 5], [5, 3, 4], [4, 5, 3]], 3, 1, 300, 6, [1, 5]), gapbits([[6, 4, 5], [5, 3, 4], [4, 5, 3]], 3, 1, 3))
known("Goellnitz-Gordon: parts differing by >= 2, no consecutive even parts (smallest part >= 1, resp. >= 3) <-> parts = 1,4,7 (mod 8), resp. 3,4,5 (mod 8).",
      "gap matrix [[4,3],[3,2]], smin = 1 -> {1,4,7} mod 8; smin = 3 -> {3,4,5} mod 8", "G1 m=2, G6 p=1 m=4 (g=[3,2,3,2]), G7 m=2", "Goellnitz 1967, Gordon 1965",
      gapcmd([[4, 3], [3, 2]], 2, 1, 300, 8, [1, 4, 7]), gapbits([[4, 3], [3, 2]], 2, 1, 4))
known("Little Goellnitz: parts differing by >= 2 with no consecutive odd parts (smallest part >= 1, resp. >= 2) <-> parts = 1,5,6 (mod 8), resp. 2,3,7 (mod 8); twisted variants [[2,1],[5,4]] and [[2,5],[1,4]] give the same counts.",
      "gap matrix [[2,3],[3,4]] (also [[2,1],[5,4]]) with smin = 1 -> {1,5,6} mod 8; [[2,3],[3,4]] (also [[2,5],[1,4]]) with smin = 2 -> {2,3,7} mod 8", "G7 m=2, G6 p=1 m=4 (g=[2,3,2,3])",
      "Goellnitz 1967 (little Goellnitz identities) and their standard twists", gapcmd([[2, 3], [3, 4]], 2, 1, 300, 8, [1, 5, 6]), gapbits([[2, 3], [3, 4]], 2, 1, 4))
nm = "G3|m=1|c2:1f+1g<=2|none"
known("Gordon's theorem, k = 3 and k = 4: partitions with f_i + f_{i+1} <= k-1 and f_1 <= i-1 <-> parts not = 0, +-i (mod 2k+1); all i found (moduli 7 and 9).",
      "multiplicities f_i: f_i + f_{i+1} <= 2 -> residues {1,2,5,6}, {1,3,4,6}, {2,3,4,5} mod 7 by boundary condition on f_1; f_i + f_{i+1} <= 3 -> mod 9 analogues", "G2 m=1, G3 m=1, census K=2 and K=3 with window 2",
      "Gordon 1961; Andrews 1974 (analytic form)", "cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g3 1", gridbits(nm))
nm = "G3|m=1|c2:1f+1g<=2:top=>f%2=0|none"
known("Bressoud's even-modulus analogue of Gordon: f_i + f_{i+1} <= k-1 with a parity condition on saturated pairs <-> product (q^r, q^{2k-r}, q^{2k}; q^{2k})_inf/(q)_inf; found for 2k = 6 (r = 3, r = 1) and 2k = 10.",
      "rule G3|m=1|c2:1f+1g<=2:top=>f%2=0 (grid.py g3): Euler exponents mod 6 = +1 at 1,2,4,5 and -1 at 3; with f_1 = 0: parts = 2,3,4 (mod 6); c3:1f+1g<=4:top=>f%2=1: parts = 1,2,3,5,7,8,9 (mod 10)", "G3 m=1 and census K=3, w=2",
      "Bressoud 1979/1980 (even moduli analogue of the Rogers-Ramanujan-Gordon identities)", "cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g3 1", gridbits(nm))
nm = "G1w4|m=3|D=[{12},{123},{13}]|no1"
known("Capparelli: partitions into distinct parts > 1 with differences >= 2, where difference 2 or 3 is allowed only if the two parts sum to a multiple of 3 <-> parts = +-2, +-3 (mod 12).",
      "rule G1w4|m=3|D=[{12},{123},{13}]|no1 (forbidden differences by residue of the smaller part mod 3; no part 1) -> residues {2,3,9,10} mod 12", "G1 m=3, W=4",
      "Capparelli 1993 (conjecture), Andrews 1994, Alladi-Andrews-Gordon 1995", "cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g1 3 4", gridbits(nm))
nm = "G2|m=3|c2p2s2t2a1,c1p2s2t2,c1p1s2t2|none"
known("Kanade-Russell mod 9 identity I1: the multiplicity-<=2 difference conditions of I1 <-> parts = +-1, +-3 (mod 9).",
      "rule G2|m=3|c2p2s2t2a1,c1p2s2t2,c1p1s2t2 (grid.py g2b: window-3 sum bounds per residue plus one adjacency atom) -> residues {1,3,6,8} mod 9", "G2b m=3 (needed the adjacency atoms added after the first G2 run missed it)",
      "Kanade-Russell 2015 (IdentityFinder, conjecture I1); proved by Bringmann-Jennings-Shaffer-Mahlburg 2020", "cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g2b 3", gridbits(nm))
nm = "G6|p=2|m=1|g=[[0], [2]]|s=1|S"
known("Position-alternating gaps: partitions x_1 <= x_2 <= ... with x_2 - x_1 >= 2, x_3 - x_2 >= 0, x_4 - x_3 >= 2, ... <-> parts = +-1, +-4, +-6, +-7 (mod 16); with the pattern shifted (>= 0, >= 2, >= 0, ...) and x_1 >= 2 <-> parts = +-2, +-3, +-4, +-5 (mod 16).",
      "rules G6|p=2|m=1|g=[[0],[2]]|s=1|S and G6|p=2|m=1|g=[[2],[0]]|s=2|S (g6.py) -> Euler product mod 16 with the stated residues", "G6 p=2, m=1",
      "Hirschhorn 1979 / Rogers-Slater mod 16 identities; OEIS A069910, A069911 state the sum sides", PY + "g6.py 2 1", gridbits(nm))
nm = "G6|p=2|m=1|g=[[0], [1]]|s=1|L"
known("Position-alternating gaps from the largest part: l_1 - l_2 >= 1, l_2 - l_3 >= 0, l_3 - l_4 >= 1, ... <-> parts = 1,3,4,5,7,9,11,13,15,16,17,19 (mod 20); the shifted pattern (>= 0, >= 1, >= 0, ...) <-> parts = 1,2,5,6,8,9,11,12,14,15,18,19 (mod 20).",
      "rules G6|p=2|m=1|g=[[0],[1]]|s=1|L and g=[[1],[0]]|s=1|L (g6.py) -> Euler products mod 20", "G6 p=2, m=1",
      "Rogers 1894 mod 20 identities (Slater 79, 99 type); OEIS A122129, A122135 state the sum sides", PY + "g6.py 2 1", gridbits(nm))
known("Symmetric parity separation a = b = 1: partitions with smallest part >= 2 in which consecutive parts of opposite parity differ by >= 3 <-> parts = 0, 2, 3, 4 (mod 6).",
      "gap matrix [[0,3],[3,0]], smin = 2 -> residues {0,2,3,4} mod 6", "G7 m=2",
      "conjugate of MacMahon's identity (no part appears exactly once <-> parts = 0,2,3,4 mod 6); member r = 1 of Andrews 1967; cf. Russell arXiv:2307.16753, Uncu arXiv:2602.15232",
      gapcmd([[0, 3], [3, 0]], 2, 2, 300, 6, [0, 2, 3, 4]), gapbits([[0, 3], [3, 0]], 2, 2, 4))
for nm, prod, desc in [("G1w4|m=3|D=[{2},X,{13}]|none", "(-q^3;q^3)_inf (-q^2;q^6)_inf", "no parts = 1 (mod 3); a multiple of 3 is not followed by a part 2 larger; a part = 2 (mod 3) is not followed by a part 1 or 3 larger"),
                       ("G1w4|m=3|D=[{1},{23},X]|none", "(-q^3;q^3)_inf (-q;q^6)_inf", "no parts = 2 (mod 3); a multiple of 3 is not followed by a part 1 larger; a part = 1 (mod 3) is not followed by a part 2 or 3 larger")]:
    f, p = PROD[nm]
    known(f"Distinct parts with {desc} <-> generating function {prod}.",
          f"rule {nm} (grid.py g1: forbidden differences by residue of the smaller part mod 3, X = residue banned); Euler exponents mod {p['modulus']} for i = 1..: {p['exponents']}", "G1 m=3, W=4",
          "instance of Lebesgue's identity sum q^{n(n+1)/2}(-a;q)_n/(q;q)_n = (-aq;q^2)_inf(-q;q)_inf under q -> q^3 with a = q^{-1} resp. q^{-2} (classical parametric family; this dilation is not printed in the sources we checked)",
          "cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g1 3 4", gridbits(nm))
# ------------------------------------------------------------------ lemmas found by the filters
nm = "G1w4|m=3|D=[{3},{},{}]|none"
f, p = PROD[nm]
add(kind="product", statement="Distinct parts in which no two multiples of 3 differ by exactly 3 <-> parts = 1,3,5,7,11,12,13,17,18,19,23,25,27,29 (mod 30).",
    formal=f"rule {nm}; Euler exponents mod 30: {p['exponents']}", source="G1 m=3, W=4", discovery_range="n <= 30", truth="Proven",
    truth_detail="residue classes decouple: multiples of 3 form 3 x (Rogers-Ramanujan partitions) = 1/((q^3;q^15)(q^12;q^15)); the other parts are free distinct parts = prod over odd n not divisible by 3 of 1/(1-q^n); see proofs/lemmas.md section 2; checked to n = 100",
    novelty="Known", novelty_detail="Rogers-Ramanujan (dilated by 3) times Euler's distinct/odd theorem restricted to parts prime to 3",
    status="lemma", drop_reason="decoupling lemma: the rule never relates parts of different residue classes", surplus_bits=gridbits(nm),
    script="cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g1 3 4")
add(kind="product", statement="Partitions in which odd parts are distinct (evens unrestricted) <-> parts odd or = 0 (mod 4); likewise multiplicities <= 2 <-> parts not divisible by 3 (Glaisher). All 'rectangular' rule tables give such products.",
    formal="gap matrix [[0,1],[1,2]] -> residues {0,1,3} mod 4; in general a rule that constrains each multiplicity separately has generating function prod_i (sum over allowed f of q^{if})",
    source="every grid (G6 p=1 m=4 g=[0,1,0,1]; G3 c2:1f+1g<=4; census tables that are rectangular were filtered before counting)", discovery_range="n <= 30", truth="Proven",
    truth_detail="order-1 partition ideal: generating function factorises part by part (proofs/lemmas.md section 1); n <= 100", novelty="Known", novelty_detail="Euler, Glaisher; Andrews' partition ideals of order 1",
    status="lemma", drop_reason="order-1 partition ideal (single-multiplicity conditions)", surplus_bits=gapbits([[0, 1], [1, 2]], 2, 1, 3, hi=100),
    script=gapcmd([[0, 1], [1, 2]], 2, 1, 100, 4, [0, 1, 3]))
# binary-digit decoupling, verified against the stored census sequence
def odd_adjacent(N):
    # multiplicities <= 3, no two consecutive sizes both of odd multiplicity
    st = {0: [1] + [0] * N, 1: [0] * (N + 1)}
    for i in range(1, N + 1):
        new = {0: [0] * (N + 1), 1: [0] * (N + 1)}
        for par, vec in st.items():
            for fm in range(4):
                if fm % 2 and par:
                    continue
                for n in range(N + 1 - i * fm):
                    if vec[n]:
                        new[fm % 2][n + i * fm] += vec[n]
        st = new
    return [a + b for a, b in zip(st[0], st[1])]
nm = "C|K=3|w=2|m=1|T=[24415]|none"
f, p = PROD[nm]
oa = odd_adjacent(60)
match_bd = oa == p["terms"][:61]
add(kind="product", statement="Census rule C|K=3|w=2|m=1|T=[24415] (multiplicities <= 3, nearest-neighbour rule) has Euler product mod 20 with exponents 2 at 6 and 14: it equals (first Rogers-Ramanujan product) x (-q^2;q^2)_inf." + (" The rule is: no two consecutive sizes both have odd multiplicity." if match_bd else ""),
    formal=f"rule {nm} (census.py); Euler exponents mod 20: {p['exponents']}" + ("; equals #{f_i in 0..3, not (f_i odd and f_{i+1} odd)}, verified term by term to n = 60" if match_bd else ""),
    source="complete census of nearest-neighbour rules with multiplicities <= 3 (census.py 3 2 1: 65408 rule sets, 21 products)", discovery_range="n <= 30", truth="Proven",
    truth_detail="write f_i = e_i + 2 g_i with e_i, g_i in {0,1}: the rule constrains only the e_i (Rogers-Ramanujan condition) and leaves g free, so the gf is RR_1(q) * prod (1 + q^{2i}) (proofs/lemmas.md section 3); checked to n = 100",
    novelty="Known", novelty_detail="Rogers-Ramanujan times distinct even parts (binary-digit decoupling of multiplicities)",
    status="lemma", drop_reason="binary-digit decoupling: the rule is a product of a rule on f mod 2 and a free rule on floor(f/2)", surplus_bits=gridbits(nm), script=PY + "census.py 3 2 1")
nm = "G4|m=1|AB:d1{aa}d2{}|none"
f, p = PROD[nm]
add(kind="product", statement="Two-coloured distinct parts (a size may carry both colours) in which a-coloured parts do not differ by 1: Euler product mod 10 with exponent 2 at 1 and 9 = (first Rogers-Ramanujan product) x (-q;q)_inf.",
    formal=f"rule {nm} (grid.py g4); Euler exponents mod 10: {p['exponents']}", source="G4 m=1 (1050 two-colour rule sets)", discovery_range="n <= 30", truth="Proven",
    truth_detail="the two colours never interact: a-parts are Rogers-Ramanujan partitions, b-parts are arbitrary distinct parts (proofs/lemmas.md section 2); n <= 100",
    novelty="Known", novelty_detail="Rogers-Ramanujan times Euler", status="lemma", drop_reason="colour decoupling", surplus_bits=gridbits(nm),
    script="cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g4 1")
nm = "G4|m=1|AB:d1{ab,ba}d2{aa}|none"
f, p = PROD[nm]
add(kind="product", statement="Two-colour rule G4|m=1|AB:d1{ab,ba}d2{aa}: Euler product mod 8 with exponents 2,1,1,1,1 at residues 1,4,5,6,7 = (Goellnitz-Gordon product 1,4,7) x (little Goellnitz product 1,5,6).",
    formal=f"rule {nm} (grid.py g4); Euler exponents mod 8: {p['exponents']}", source="G4 m=1", discovery_range="n <= 30", truth="Tested to N",
    truth_detail="n <= 100 (grid second stage)", novelty="Known", novelty_detail="product of the Goellnitz-Gordon and little Goellnitz identities after recolouring parts by parity (colour, parity) -> two independent one-colour rules",
    status="weak", drop_reason="explained during the hunt by a recolouring-by-parity argument that splits the rule into two classical one-colour rules; the argument was not written out, so not labelled Proven",
    surplus_bits=gridbits(nm), script="cd areas/partitions && S1_SCRATCH=/tmp/s1 ../../.venv/bin/python grid.py g4 1")
nm = "C|K=3|w=2|m=1|T=[261]|none"
add(kind="product", statement="Census rules whose allowed sizes are confined to one residue class and whose rule is a dilated classical rule, e.g. C|K=3|w=2|m=1|T=[261] <-> parts = 2, 8 (mod 10) and T=[4105] <-> parts = 3, 12 (mod 15).",
    formal="rule C|K=3|w=2|m=1|T=[261] counts Rogers-Ramanujan partitions with every part doubled (multiplicity 2 playing the role of a part 2i); Euler exponents mod 10: +1 at 2 and 8",
    source="census K=3, w=2, m=1", discovery_range="n <= 30", truth="Proven", truth_detail="q -> q^2 (resp. q^3) in the Rogers-Ramanujan identities (proofs/lemmas.md section 4); n <= 100",
    novelty="Known", novelty_detail="Rogers-Ramanujan under q -> q^d", status="lemma", drop_reason="trivial rescaling", surplus_bits=gridbits(nm), script=PY + "census.py 3 2 1")
# ------------------------------------------------------------------ aggregated structural entries
cen = {m: json.load(open(HERE + f"/out/census_K1_w2_m{m}.json")) for m in range(2, 7)}
tot_rules = sum(c["rule_sets"] for c in cen.values()); tot_prod = sum(len(c["products"]) for c in cen.values())
add(kind="structure", statement=f"Complete census of binary nearest-neighbour rules (distinct parts; whether sizes i and i+1 may both occur depends on i mod m, with residues optionally banned), m = 2..6: {tot_rules} rule sets give {tot_prod} Euler products, all inspected hits being of 'merging' type.",
    formal="census.py 1 2 m, m = 2..6: all primitive, non-rectangular allowed-window sets; product hits verified to n = 100",
    source="census.py", discovery_range="n <= 30", truth="Tested to N", truth_detail="n <= 100 for every product hit; hits for m <= 3 inspected in full, m = 4, 5 by sample, the 115 hits for m = 6 not inspected",
    novelty="Known", novelty_detail="each inspected hit reduces to an order-1 statement: a forced pair (i, i+1) is merged into one composite part 2i+1, after which sizes are independent",
    status="weak", drop_reason="no surprise: explained by merging accompanied parts into composite parts (order 1 after merging); m = 6 hits only sampled",
    surplus_bits=0.0, script=PY + "census.py 1 2 5")
hints = [json.load(open(f)) for f in sorted(glob.glob(HERE + "/out/hints_*.json"))]
add(kind="structure", statement="All equinumerous clusters of distinct-part difference rules with different core rules in the G1 grids (159 + 414 + 1327 clusters, m <= 5) remain equinumerous when refined by the number of parts; no coarse-only coincidence (bijection hint without a part-count-preserving explanation) occurs.",
    formal="for each cluster found by match.cluster_equal on counts to n = 40, the refined counts by number of parts (refined.py) agree for all members",
    source="hints.py on G1 grids (m = 1..4 with W = 4, m = 1..3 with W = 5, m = 5 with W = 4)", discovery_range="n <= 40", truth="Tested to N",
    truth_detail="n <= 40, refined by the number of parts: 1900 of 1900 cross-rule cluster pairs agree in the refinement, 0 coarse-only (out/hints_*.json)", novelty="Known",
    novelty_detail="sampled clusters are explained by the standard 'twist' (subtract a staircase, reorder the residue classes, add it back), which preserves the number of parts; cf. Alladi-Gordon orderings for Schur's theorem",
    status="weak", drop_reason="explained (for the sampled clusters) by the twist/reorder lemma; yields no bijection_hint candidates", surplus_bits=0.0, script=PY + "hints.py")
g7k = json.load(open(HERE + "/out/g7_kill_m123.json"))
def cyclic_form(h):
    D, m = h["D"], h["m"]
    if m < 2 or any(D[a][a] for a in range(m)): return False
    M = D[0][1] + D[1][0]
    return all(D[a][b] == (D[0][b] - D[0][a]) % M for a in range(m) for b in range(m) if a != b)
def linear_form(h):
    D, m = h["D"], h["m"]
    return m >= 2 and all(D[a][b] == D[1][0] * a + b for a in range(m) for b in range(m))
other = [h for h in g7k if h["m"] == 3 and not cyclic_form(h) and not linear_form(h)]
add(kind="structure", statement=f"Gap-matrix census, m = 3: {sum(1 for h in g7k if h['m'] == 3)} interacting rule sets have an Euler product; {len(other)} of them are neither of cyclic form (S1-0001) nor of linear form (S1-0002) nor classical as far as we checked, e.g. D = [[0,4,2],[2,0,4],[4,2,6]] with smallest part >= 2 <-> parts = 0,2,3,6,8,9,10 (mod 12), and several mod 12 products with one exponent -1.",
    formal="list with D, smallest part, modulus and Euler exponents in areas/partitions/out/g7_kill_m123.json (exponent index i <-> parts = i+1 mod modulus); each recomputed to n = 300 by kill_g7.py",
    source="g7.py 3 3 (59049 gap matrices, entries from the 3 smallest admissible values per cell); g7_triage.py", discovery_range="n <= 30", truth="Tested to N",
    truth_detail="n = 300 for all 64 hits with m <= 3, 0 failures (kill_g7.py 300); the 40 hits with m = 4 only to n = 100",
    novelty="Not found by us", novelty_detail="no search was made for the individual members (only the family-level searches of S1-0001 and S1-0002); Rogers-Ramanujan written mod 3, Schur's theorem and their companions are among them and are Known",
    status="weak", drop_reason="not examined individually within the time budget (no explanation attempt, no prior-art search per member); recorded as a lead: the hits suggest a common generalization of S1-0001 and S1-0002 in which each residue class is of 'cyclic' or 'distinct/linear' type",
    surplus_bits=0.0, script=PY + "kill_g7.py 300")
print(n_added, "entries written; hypotheses_tried =", H, "; binary-digit rule verified:", match_bd)
