"""Write the S5-congruences ledger shard (44 examined candidates, fixed order so that ids are stable).

    .venv/bin/python areas/congruences/record.py          # validates everything first, then appends

Refuses to run if the shard already has records.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from hunter import Ledger
from hunter.candidate import Candidate

STRAT = "S5-congruences"
AREA = "congruences, divisibility and p-adic patterns of combinatorial and arithmetic sequences"
PY = ".venv/bin/python areas/congruences/"
H_SUPER, H_RESID, H_VAL, H_LUCAS, H_RAMA, H_ARITH, H_TRI = 30569, 4720, 17526, 1416, 3993912, 234, 806 + 40825
FAM = ("S(n) = sum_{k=0}^n C(n,k)^a C(n+k,k)^b C(2k,k)^c x^k, written B(a,b,c,x); grid a in 0..3 (a = 4 only with b = c = 0), b in 0..2, "
       "c in 0..2, x in {1,-1,2,-2,3,4}")
SRC_SUPER = ("detect.py super: congr.prime_congruence on the forms a(p), a(p-1), a(2p)-a(2), a(2p-1), "
             "sum_{k<p} a(k)/m^k (m in 1,-1,2,4,-4,8,16) against 11-12 targets, 237-sequence zoo (" + FAM + ")")
SRC_RESID = "detect.py resid: residues never taken modulo 20 prime powers (2..64, 3..27, 5, 25, 7, 49, 11..31), 237-sequence zoo, n = 4..329"
SRC_VAL = "detect.py val: v_p(a(n)) against 18 digit rules and 17 'p does not divide a(n) iff ...' rules, p = 2,3,5, 237-sequence zoo, n <= 329"
SRC_LUCAS = "detect.py lucas: a(pn+k) == a(n) a(k) (mod p) for p = 2,3,5,7,11,13 over the 237-sequence zoo"
SRC_RAMA = ("partlike.py: a(An+B) == 0 (mod M), A = 2..49, M in {2,3,4,5,7,8,9,11,13,16,25,27,49}, coefficients of "
            "f1^a f2^b f3^c (a in -4..2, b in -3..3, c in -2..2), l-regular, l-core and multipartition functions")
SRC_ARITH = ("arith.py: residues never taken mod m (m in 3,4,5,7,8,9,12,16,24) by phi, sigma, d, rad, Pillai gcd-sum, "
             "their Dirichlet squares, compositions and simple combinations, n = 3..20000")


def bits_primes(lo, hi, k):
    """sum over primes lo..hi of k*log2(p): the chance-level information of a congruence mod p^k at each prime."""
    s = bytearray([1]) * (hi + 1)
    s[:2] = b"\0\0"
    for i in range(2, int(hi ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return sum(k * math.log2(p) for p in range(lo, hi + 1) if s[p])


def sb(bits, hyp, params=0):
    return round(bits - 8 * params - math.log2(hyp), 1)


B3 = bits_primes(331, 2999, 3)       # mod p^3 evidence beyond the discovery range (primes 331..2999)
B2 = bits_primes(331, 2999, 2)
C = []


def add(**f):
    f.setdefault("area", AREA)
    f.setdefault("kind", "congruence")
    C.append(f)


# ---------------------------------------------------------------------------------------------- 1
add(
    statement=("Take a triangle whose three angles are rational multiples of 180 degrees, scale it so one side has length 1, "
               "and let u, v be the squares of the other two sides. Then for every prime p >= 5 (not dividing the numbers "
               "involved) the sum of the first p 'trinomial' numbers T_n = sum_k C(n,k)^2 u^k v^(n-k) leaves remainder +1 or -1 "
               "on division by p^2, the sign being a Legendre symbol."),
    formal=("Let theta1, theta2 in pi*Q with sin(theta1) sin(theta2) sin(theta1+theta2) != 0, u = sin^2(theta2)/sin^2(theta1+theta2), "
            "v = sin^2(theta1)/sin^2(theta1+theta2), b = u+v, c = uv, T_n(b,c) = [t^n](t^2+bt+c)^n = sum_k C(n,k)^2 u^k v^(n-k), "
            "D = (b-1)^2 - 4c (= -4uv sin^2 of the angle between the sides sqrt(u), sqrt(v)). For every prime p >= 5 and every "
            "embedding of Q(u,v) into Q_p with b, c, D p-adic units (c, D units; b integral): sum_{n=0}^{p-1} T_n(b,c) == (D|p) (mod p^2). "
            "Rational instances (b,c): (2,1), (1,1/4), (2/3,1/9), (3,2), (4,3), (7,12), (5/3,4/9), (2,1/2), (4/3,1/9), (1,1/16), (1,1/8), (1,3/16). "
            "Special case u = 1: sum_{n<p} sum_k C(n,k)^2 x^k == (x(x-4)|p) (mod p^2) for x = 4cos^2(r*pi), r rational."),
    source=("Started from detector hits 'sum_{k<p} a(k) == Legendre (mod p^2)' for B(2,0,0,x) (" + SRC_SUPER + "); then explore_trinomial.py "
            "(all integer |b|,|c| <= 14), scan_trinomial_rational.py (40825 rational pairs B/m, C/m^2), a first guess (S5-0002) that was "
            "refuted, and explore_triangle_enum.py (the law reproduces the scan exactly)."),
    discovery_range="primes 5..97 for integer (b,c), primes 5..79 for the rational scan",
    truth="Tested to N",
    truth_detail=("12 rational instances: all primes 5 <= p <= 6000 (781 primes each, minus bad primes), no failure. 6 irrational instances "
                  "in Q(sqrt5), Q(sqrt2), Q(sqrt3) predicted by the law before testing: all split primes p <= 3000, both embeddings "
                  "(414-420 (prime, embedding) pairs each), no failure; two controls off the law fail at p = 7 and p = 11. Blind scan of 40596 "
                  "rational pairs with primes 5..79: the pairs with b != 0 that pass are exactly the 12 pairs given by the law. Supporting "
                  "identity checked for p < 80, x in -6..7 (280 cases): sum_{n<p} sum_k C(n,k)^2 x^k == p * sum_{k<p} x^k/((2k+1)C(2k,k)) (mod p^2)."),
    novelty="Not found by us",
    novelty_detail=("Instances (2,1), (1,1/4), (2/3,1/9) are Sun-Tauraso congruences for sum C(2k,k)/m^k and (3,2) is Sun's 2011 congruence for "
                    "central Delannoy numbers, so the law has exactly the shape of the Sun / Sun-Tauraso / Mattarei-Tauraso results and may "
                    "well follow from their methods (the truncated arcsin series sum x^k/((2k+1)C(2k,k)) mod p is Lucas-sequence territory: "
                    "Mattarei-Tauraso arXiv:1012.1308, Sun arXiv:1008.3887 read as abstract only). Not found: the general rational-angle "
                    "statement, and the instances (4,3) [A069835], (7,12) [A084768], (5/3,4/9) [A084771/3^n], (2,1/2) [A080609/2^n], "
                    "(4/3,1/9) [A081671/3^n]; those five OEIS entries mention only Gauss-type congruences. arXiv searches: generalized central "
                    "trinomial coefficients + congruences (8 hits, none on partial sums at these parameters), central trinomial + modulo p^2, "
                    "Legendre polynomials + mod p^2 partial sums, Delannoy + Sun, Tauraso polynomial congruences, Chebyshev / roots of unity "
                    "variants (0 relevant). Wang-Cui arXiv:2607.08300 (read) treats sum C(2k,k) T_2k(b,c^2)/..., a different sum. Z.-W. Sun's "
                    "conjecture lists were not searched exhaustively; a Sun-type statement for individual (b,c) cannot be ruled out."),
    status="survivor",
    surplus_bits=sb(6 * 414 / 428 * bits_primes(7, 3000, 2), H_SUPER + H_TRI, params=2),
    hypotheses_tried=H_SUPER + H_TRI,
    searches=["7413524832ff", "3beb538849c0", "9cb5a0905d0e", "3a29f6c8168e", "ffb8ee362a10", "a139a7a3a861", "1de4da3b7a36",
              "5812cef239e2", "47ce337f5d67", "4447ebd538cf", "08f16f7a021c", "0d02d327be16", "ce17aae8f90d", "d1bfae14447b",
              "6f2724fba025", "d5e08bf4a948", "1d19a592a046", "1a65ca8c2689", "83c38529995e", "9eb587905d7e", "5853fdb86037",
              "140850bd61f1", "98e7f1db1bff", "e64ca5f6a27f"],
    script=PY + "check_S5-0001.py 3000 1",
    scores={"surprise": 4, "simplicity": 4, "evidence": 5},
    notes=("surplus_bits counts only the irrational predictions (Part B), which were not used to formulate the law. Mechanism (numerically "
           "verified, not proven): the partial sum reduces mod p^2 to p times a truncated arcsin-type series, parallel to Sun's theorem for "
           "g_n(x) at x = -tan^2. Three more pairs with b = 0, c in {1/16, 1/8, 3/16} pass the scan; they are statements about "
           "sum_{k<=(p-1)/2} C(2k,k) c^k and are outside the law as stated. A proof along the Sun-Tauraso route looks feasible."),
)
# ---------------------------------------------------------------------------------------------- 2
add(
    statement=("First guess for the rule behind S5-0001: the partial-sum congruence holds exactly when (b-1)^2 equals c, 2c or 3c. "
               "It fits all integer cases but is false for fractions."),
    formal="Claim: sum_{n<p} T_n(b,c) == ((b-1)^2-4c | p) (mod p^2) for all good primes p whenever (b-1)^2 in {c, 2c, 3c}, b, c rational.",
    source="explore_trinomial.py (integer box |b|,|c| <= 14, 806 pairs, primes <= 97): the passing pairs (2,1), (3,2), (4,3), (7,12) all satisfy it.",
    discovery_range="integer pairs |b|,|c| <= 14, primes 5..97",
    truth="Refuted",
    truth_detail="explore_conic.py: (u,v) = (4/7, 9/7), i.e. (b,c) = (13/7, 36/49), has (b-1)^2 = c but the congruence fails at p = 11.",
    novelty="Not found by us", novelty_detail="Own intermediate guess; not searched.",
    status="killed", drop_reason="Counterexample (b,c) = (13/7, 36/49) at p = 11; replaced by the rational-angle law S5-0001.",
    hypotheses_tried=H_TRI, script=PY + "explore_conic.py",
)
# ---------------------------------------------------------------------------------------------- 3
add(
    statement=("Add up the 2m-th powers of the numbers in row n of Pascal's triangle (m = 1, 2, 3, ...). The exact power of 2 dividing the "
               "result is 2^(number of 1s in the binary expansion of n), for every even exponent; for odd exponents this is false."),
    formal=("For every integer m >= 1 and n >= 0: v_2( sum_{k=0}^n C(n,k)^(2m) ) = s_2(n) (binary digit sum). For m = 1 this is Kummer's theorem "
            "for C(2n,n). For odd exponents 3 and 5 it fails at n = 3 (v_2 = 3 > s_2(3) = 2)."),
    source=SRC_VAL + "; hit for B(4,0,0,1) = A005260, then extended to other even exponents in val_far.py.",
    discovery_range="exponent 4, n <= 329",
    truth="Tested to N",
    truth_detail=("Exponent 4: all n <= 30000 (exact big integers from the order-2 recurrence, which is itself verified against the definition for n <= 329 "
                  "and by exact divisibility at every step). Exponents 2, 4, 6, 8, 10, 12: all n <= 300 from the definition."),
    novelty="Not found by us",
    novelty_detail=("OEIS A005260 (exponent 4): no comment on 2-adic valuation. arXiv searches: 'sums of powers of binomial coefficients' + 2-adic/divisibility "
                    "(0 hits), '2-adic valuation' + 'binomial sums' (1 irrelevant hit), '2-adic' + Franel (0), Calkin (0), 'sums of even powers' binomial (1 hit: "
                    "arXiv:2110.09906, abstract only, a divisibility theorem for sums of even powers of q-binomial coefficients, i.e. a lower-bound type "
                    "result). The inequality v_2 >= s_2(n) is of the kind covered by Delaygue's theorems on p-adic valuations of Apery-like "
                    "multisums (recalled, not re-read); the exact equality for all even exponents, and the even/odd dichotomy, were not found."),
    status="survivor",
    surplus_bits=sb(29670, H_VAL),
    hypotheses_tried=H_VAL,
    searches=["106cd55a4838", "a80bddc1d74c", "ba291f845c22", "09e8986c11b5", "e5d2a7cbc720", "0aafb6bea8fb", "3e62563c800d"],
    script=PY + "check_S5-0003.py",
    scores={"surprise": 3, "simplicity": 5, "evidence": 4},
    notes=("surplus_bits counts 1 bit per n in 330..30000 for exponent 4 only. Partial explanation: C(n,k) is odd for exactly 2^s_2(n) values of k and an even "
           "power of an odd number is 1 mod 8, so the claim says the correction terms cancel to one more binary digit than is obvious; a proof probably "
           "goes through Granville-type refinements of Lucas' theorem modulo powers of 2. Evidence for exponents >= 6 is thin (n <= 300)."),
)
# ---------------------------------------------------------------------------------------------- 4
add(
    statement=("The numbers a(n) = sum_k (-1)^k C(n,k)^2 C(2k,k) (OEIS A244973) are, modulo 16, always +1 or -1, and the sign is the Thue-Morse "
               "sequence: +1 if n has an even number of binary 1s, -1 otherwise."),
    formal="a(n) = sum_{k=0}^n (-1)^k C(n,k)^2 C(2k,k). For all n >= 0: a(n) == (-1)^(s_2(n)) (mod 16). Not true mod 32 (a(3) = 17).",
    source=SRC_RESID + "; hit: B(2,0,1,-1) takes only the residues 1 and 15 mod 16; the sign pattern was then identified by hand.",
    discovery_range="n <= 329",
    truth="Tested to N",
    truth_detail="All n <= 100000 (order-2 recurrence with exact divisibility check; direct from the definition for n <= 400).",
    novelty="Not found by us",
    novelty_detail=("OEIS A244973 entry: only Sun's mod p and mod p^2 statements, nothing mod 16. arXiv: Thue-Morse + binomial + 'modulo 16' (0 hits); "
                    "Sun arXiv:1407.0967 pages 1-3 read: nothing 2-adic. The Lucas congruence a(2n+e) == a(n) a(e) mod 2 is the classical "
                    "Gessel-Lucas family; the lift to modulus 16 (a(2n) == a(n), a(2n+1) == -a(n) mod 16) was not found. "
                    "Provable in principle by Rowland-Yassawi (a(n) is a diagonal of a rational function, so a(n) mod 16 is 2-automatic and the "
                    "statement is a finite automaton check)."),
    status="survivor",
    surplus_bits=sb(3 * 12 * 64, H_RESID),
    hypotheses_tried=H_RESID,
    searches=["a207d3baa3a2", "646945bfbce3", "01df56d552cf"],
    script=PY + "check_S5-0004.py",
    scores={"surprise": 3, "simplicity": 5, "evidence": 4},
    notes=("provable in principle by Rowland-Yassawi. Nominal evidence is 3 bits per n up to 10^5, but an automatic sequence has far fewer independent "
           "terms; surplus_bits is a deliberately low figure. Same phenomenon one level down: A002893 and central Delannoy numbers take only "
           "the residues 1, 3, 13, 15 mod 16 (S5-0021)."),
)
# ---------------------------------------------------------------------------------------------- 5
add(
    statement="Calibration: C(2p-1, p-1) leaves remainder 1 on division by p^3 for every prime p >= 5 (Wolstenholme).",
    formal="B(0,1,0,1)(n) = sum_{k<=n} C(n+k,k) = C(2n+1,n). a(p-1) == 1 (mod p^3), a(2p-1) = C(4p-1,2p-1) == 3 (mod p^3), p >= 5.",
    source=SRC_SUPER, discovery_range="primes 5..329 (a(p-1)), 5..163 (a(2p-1))",
    truth="Proven", truth_detail="Wolstenholme 1862; Jacobsthal-Kazandzidis C(pa,pb) == C(a,b) mod p^3. Re-checked for all primes 5..2999 (verify_super.py).",
    novelty="Known", novelty_detail="Wolstenholme's theorem; Ljunggren/Jacobsthal congruence.",
    status="known", drop_reason="Calibration target; the detector found it at the full modulus p^3.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 6
add(
    statement="Calibration: the Apery numbers A(n) = sum_k C(n,k)^2 C(n+k,k)^2 satisfy A(p) == 5 and A(2p) == 73 modulo p^3 for primes p >= 5.",
    formal="A = B(2,2,0,1) = A005259. For primes p >= 5: A(p) == A(1) = 5, A(2p) == A(2) = 73 (mod p^3).",
    source=SRC_SUPER, discovery_range="primes 5..329 (A(p)), 5..163 (A(2p))",
    truth="Proven", truth_detail="Gessel 1982 (J. Number Theory 14); Coster 1988 mod p^(3r). Re-checked for 428 primes 5..2999.",
    novelty="Known", novelty_detail="Gessel, Some congruences for Apery numbers (cited in OEIS A005259); Beukers 1985; Coster 1988.",
    status="known", drop_reason="Calibration target, found at modulus p^3.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, searches=["82375c0d1eea"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 7
add(
    statement=("The alternating cousin of the Apery numbers, a(n) = sum_k (-1)^k C(n,k)^2 C(n+k,k) (1, -1, -5, 35, -29, ...; not in the OEIS), "
               "satisfies a(p) == -1 and a(2p) == -5 modulo p^3 for primes p >= 5; the same holds across the whole family with exponents a >= 2."),
    formal=("For B(a,b,0,e) with e = +-1 and (a,b) in {(2,1),(2,2),(1,2)...} as found: a(p) == a(1), a(2p) == a(2) (mod p^3), p >= 5. Verified members: "
            "B(2,1,0,-1): a(p) == -1, a(2p) == -5; B(2,2,0,-1): a(p) == -3; B(1,2,0,-1) = (-1)^n A005258(n): a(p) == -3; B(2,1,0,1) = A005258: a(p) == 3."),
    source=SRC_SUPER, discovery_range="primes 5..329",
    truth="Tested to N", truth_detail="428 primes 5..2999 for each listed member and form (verify_super.py); no failure.",
    novelty="Known",
    novelty_detail=("Instance of a classical parametric family: Coster's supercongruences (thesis, Leiden 1988) for sum_k C(n,k)^a C(n+k,k)^b e^k, e = +-1, "
                    "A(mp^r) == A(mp^(r-1)) mod p^(3r), as cited in Osburn-Sahu-Straub arXiv:1312.2195 (found by the arXiv search on sporadic sequences; "
                    "Coster's statement is recalled, not re-read). The sequence B(2,1,0,-1) itself is not in the local OEIS."),
    status="known", drop_reason="Instance of Coster's family of supercongruences.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, searches=["2c7e24aec9aa", "8ed6397d4677"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 8
add(
    statement=("For sums of cubes or higher powers of binomial coefficients (with any of the extra factors of the family and sign +-1) the value at "
               "a prime p agrees with the value at 1 modulo p^3. Example: Franel numbers f(p) == 2 (mod p^3)."),
    formal="For a >= 3, x in {1,-1}, any b, c >= 0, p >= 5, m >= 1: B(a,b,c,x)(mp) == B(a,b,c,x)(m) (mod p^3).",
    source=SRC_SUPER + "; 60+ hits 'a(p) == a(1) (mod p^3)' with a >= 3.", discovery_range="primes 5..329",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0008.md (terms with p not dividing k vanish mod p^a; Jacobsthal for the rest). Checked for primes up to 2999 on B(3,0,0,1) (Franel).",
    novelty="Known", novelty_detail="Folklore consequence of the Jacobsthal-Kazandzidis congruence; for Franel numbers stated e.g. by Sun (Congruences for Franel numbers).",
    status="lemma", drop_reason="Three-line proof from Jacobsthal's congruence; explains the bulk of the a(p) hits.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, searches=["6f3ed3fba9df"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 9
add(
    statement=("For a(n) = sum_k (-1)^k C(n,k) C(n+k,k)^b C(2k,k) (b = 1 or 2), a(p) agrees with a(1) = 1 - 2^(b+1) modulo p^2 for primes p >= 5."),
    formal="B(1,b,1,-1)(p) == 1 - 2^(b+1) (mod p^2) for b in {1,2}, p >= 5. (b = 1: a(p) == -3; also a(p-1) == 1 mod p^2.)",
    source=SRC_SUPER, discovery_range="primes 5..329",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0009.md: reduces to sum_{k=1}^{p-1} C(2k,k)/k == 0 (mod p) (Sun-Tauraso 2010, cited). Checked for 428 primes 5..2999.",
    novelty="Known", novelty_detail="Direct corollary of the Sun-Tauraso congruence for sum C(2k,k)/k (Adv. Appl. Math. 45, 2010).",
    status="lemma", drop_reason="One-line reduction to a published congruence.",
    surplus_bits=sb(B2, H_SUPER), hypotheses_tried=H_SUPER, script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 10
add(
    statement=("For every sum of the family that contains the factor C(n+k,k)^2 (no central binomial factor, sign +-1), the value at p-1 is 1 modulo p^3. "
               "This includes A(p-1) == 1 (mod p^3) for the Apery numbers."),
    formal="For any a >= 0, x in {1,-1}, p >= 5: B(a,2,0,x)(p-1) == 1 (mod p^3).",
    source=SRC_SUPER + "; hits at modulus p^3 for B(a,2,0,+-1) with a = 0, 1, 2, 3 (all eight).", discovery_range="primes 5..329",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0010.md (C(p-1+k,k)^2 == p^2/k^2 and sum (+-1)^k/k^2 == 0 mod p). Checked for 428 primes 5..2999.",
    novelty="Known", novelty_detail="For the Apery numbers this is Beukers 1985 (A(p-1) == 1 mod p^3); the general statement is the same elementary computation.",
    status="lemma", drop_reason="Elementary proof in a few lines.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 11
add(
    statement="In the same family the value at 2p-1 agrees with the value at 1 modulo p^3 (Apery numbers: A(2p-1) == 5).",
    formal=("a(2p-1) == a(1) (mod p^3), p >= 5, for B(2,2,0,1) (5), B(2,2,0,-1) (-3), B(0,2,0,1) (5), B(3,1,0,-1) (-1), B(0,1,0,1) (3)."),
    source=SRC_SUPER, discovery_range="primes 5..163",
    truth="Tested to N", truth_detail="428 primes 5..2999 for each of the five sequences; no failure.",
    novelty="Known",
    novelty_detail=("Instance of the Beukers 1985 / Coster 1988 family A(mp^r - 1) == A(mp^(r-1) - 1) (mod p^(3r)) for Apery-type sums; for the two truncated "
                    "sums with a = 0 it follows from the expansion used in S5-0010 (not written out)."),
    status="known", drop_reason="Instance of the Beukers-Coster family.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 12
add(
    statement=("For a(n) = sum_k (-1)^k C(n,k)^2 C(n+k,k) C(2k,k) (1, -3, 13, -27, -599, ...; not in the OEIS): a(p) == -3 (mod p^3) for every "
               "prime p >= 7 but not for p = 5, while a(2p) == 13 (mod p^3) for every prime p >= 5."),
    formal="B(2,1,1,-1): a(p) == a(1) = -3 (mod p^3) for primes 7 <= p <= 2999, fails at p = 5 (holds mod 25 only); a(2p) == a(2) = 13 (mod p^3) for 5 <= p <= 2999.",
    source=SRC_SUPER + " (prime_congruence tolerates small-prime exceptions, which is how this one surfaced with k = 3).", discovery_range="primes 5..329",
    truth="Tested to N", truth_detail="428 primes 5..2999; the only failure of a(p) == -3 mod p^3 is p = 5.",
    novelty="Not found by us",
    novelty_detail=("Sequence not in the local OEIS. Expanding as in proofs/S5-0009.md, a(p) + 3 == -p^2 * sum_{k=1}^{p-1} (-1)^k C(2k,k)/k^2 * (unit) (mod p^3), and "
                    "sum_{k=1}^{p-1} (-1)^k C(2k,k)/k^2 == 0 (mod p) for p > 5 is a Tauraso / Sun-type congruence (checked here for all primes 7..3000; "
                    "we recall it as a published result of Tauraso, 'More congruences for central binomial coefficients', but did not re-read it). "
                    "So this has the shape of a corollary of a known congruence."),
    status="weak", drop_reason="Almost certainly a corollary of the known congruence for sum (-1)^k C(2k,k)/k^2; kept as weak because the reduction was only sketched.",
    surplus_bits=sb(B3, H_SUPER), hypotheses_tried=H_SUPER, searches=["9bc48c147f5c"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 13
add(
    statement="The first p terms of a(n) = sum_k (-1)^k C(n,k)^2 C(2k,k) add up to +1 or -1 modulo p^2 (+1 exactly when p == 1 mod 4).",
    formal="sum_{k=0}^{p-1} A244973(k) == (-1|p) (mod p^2) for odd primes p.",
    source=SRC_SUPER, discovery_range="primes 5..293",
    truth="Proven", truth_detail="Z.-W. Sun, arXiv:1407.0967, Theorem 1.1 (1.6) (read). Re-checked for 428 primes 5..2999.",
    novelty="Known", novelty_detail="Sun, 'Congruences involving g_n(x) = sum_k C(n,k)^2 C(2k,k) x^k', arXiv:1407.0967, eq. (1.6); also quoted in OEIS A244973.",
    status="known", drop_reason="Theorem of Z.-W. Sun.",
    surplus_bits=sb(B2, H_SUPER), hypotheses_tried=H_SUPER, searches=["97654849600f", "01df56d552cf", "a207d3baa3a2"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 14
add(
    statement="The first p terms of A002893 (sum_k C(n,k)^2 C(2k,k)) add up to 1 modulo p^2; also A002893(p) == 3 (mod p^2).",
    formal="sum_{k=0}^{p-1} A002893(k) == 1 (mod p^2), i.e. sum_{k=1}^{p-1} g_k(1) == 0 (mod p^2), p >= 5.",
    source=SRC_SUPER, discovery_range="primes 5..293",
    truth="Proven", truth_detail="Sun, arXiv:1407.0967, Theorem 1.1 (1.5) (read). Re-checked for 428 primes 5..2999.",
    novelty="Known", novelty_detail="Sun arXiv:1407.0967 eq. (1.5).",
    status="known", drop_reason="Theorem of Z.-W. Sun.",
    surplus_bits=sb(B2, H_SUPER), hypotheses_tried=H_SUPER, searches=["01df56d552cf", "1efa72e8f6c5"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 15
add(
    statement="Alternating partial sums of Franel numbers f(n) = sum_k C(n,k)^3: sum_{k<p} (-1)^k f(k) is +1 or -1 modulo p^2, according to p mod 3; same for sum f(k)/8^k.",
    formal="sum_{k=0}^{p-1} (-1)^k f_k == (p|3) (mod p^2) and sum_{k=0}^{p-1} f_k/8^k == (p|3) (mod p^2), p >= 5.",
    source=SRC_SUPER, discovery_range="primes 5..293",
    truth="Proven", truth_detail="Sun, Congruences for Franel numbers (Adv. Appl. Math. 2013, arXiv:1112.1034); stated in OEIS A000172. Re-checked for 428 primes 5..2999.",
    novelty="Known", novelty_detail="OEIS A000172 comments; Sun arXiv:1112.1034.",
    status="known", drop_reason="Published theorem; listed in the OEIS entry.",
    surplus_bits=sb(B2, H_SUPER), hypotheses_tried=H_SUPER, searches=["6f3ed3fba9df", "8e1529ed8d91"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 16
add(
    statement="Partial sums of the sequences B(1,1,0,-2) and B(2,0,0,2) are +-1 modulo p^2: these are the central Delannoy numbers in disguise.",
    formal="B(2,0,0,2)(n) = sum_k C(n,k)^2 2^k = D_n and B(1,1,0,-2)(n) = (-1)^n D_n; sum_{k<p} D_k == (-1|p) (mod p^2).",
    source=SRC_SUPER, discovery_range="primes 5..293",
    truth="Tested to N", truth_detail="428 primes 5..2999.",
    novelty="Known", novelty_detail="Sun 2011, 'On Delannoy numbers and Schroder numbers' (J. Number Theory); it is the (b,c) = (3,2) instance of S5-0001.",
    status="duplicate", drop_reason="Same statement as the (3,2) instance of S5-0001 after the identity sum_k C(n,k) C(n+k,k) x^k = sum_k C(n,k)^2 x^k (1+x)^(n-k).",
    surplus_bits=sb(B2, H_SUPER), hypotheses_tried=H_SUPER, searches=["d1bfae14447b"], script=PY + "verify_super.py",
)
# ---------------------------------------------------------------------------------------------- 17
add(
    statement="The sum of C(2k,k)/4^k over k < p is congruent to p modulo p^2.",
    formal="sum_{k=0}^{p-1} C(2k,k)/4^k == p (mod p^2) for odd primes p.",
    source=SRC_SUPER + " (target 'p' on the form sum a(k)/4^k for B(2,0,0,1) = C(2n,n)).", discovery_range="primes 5..293",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0017.md: exact identity sum_{k<n} C(2k,k)/4^k = 2n C(2n,n)/4^n.",
    novelty="Known", novelty_detail="Classical telescoping identity.",
    status="lemma", drop_reason="Exact closed form; two-line proof.",
    surplus_bits=sb(B2, H_SUPER), hypotheses_tried=H_SUPER, script=PY + "detect.py super",
)
# ---------------------------------------------------------------------------------------------- 18
add(
    statement="Calibration: no Motzkin number is divisible by 8.",
    formal="A001006(n) mod 8 != 0 for all n >= 0.",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Proven", truth_detail="Eu-Liu-Yeh 2008 (Catalan and Motzkin numbers modulo 4 and 8); re-checked here for all n <= 100000.",
    novelty="Known", novelty_detail="Eu, Liu, Yeh, European J. Combin. 29 (2008); Rowland-Yassawi 2015; Krattenthaler-Mueller arXiv:1608.05657.",
    status="known", drop_reason="Calibration target, recovered.",
    surplus_bits=sb(100000 * math.log2(8 / 7), H_RESID), hypotheses_tried=H_RESID, searches=["3dd3adafd957", "e2289d7f12a0"],
    script=PY + "kill_far.py resid motzkin 100000",
)
# ---------------------------------------------------------------------------------------------- 19
add(
    statement="No Motzkin number is divisible by 25 or by 169 (but M(23) is divisible by 49).",
    formal="A001006(n) mod 25 != 0 and A001006(n) mod 169 != 0 for all n; 49 | A001006(23).",
    source=SRC_RESID + " and the far-range residue table mod 25, 49, 121, 169 (post_far.py).", discovery_range="n <= 329",
    truth="Tested to N", truth_detail="All n <= 100000.",
    novelty="Known",
    novelty_detail=("We believe 'no Motzkin number is divisible by 5^2 or 13^2' is stated in Rowland-Yassawi, Automatic congruences for diagonals of rational "
                    "functions (arXiv:1310.8635; found by search, abstract only, statement recalled and not confirmed by reading). Provable in principle by "
                    "Rowland-Yassawi (finite automaton for Motzkin numbers mod 25 and mod 169)."),
    status="weak", drop_reason="Decidable automatic-sequence statement, very likely already printed (Rowland-Yassawi); not pursued.",
    surplus_bits=sb(100000 * math.log2(25 / 24), H_RESID), hypotheses_tried=H_RESID, searches=["54b6e6beec6d", "3dd3adafd957"],
    script=PY + "kill_far.py resid motzkin 100000",
    notes="provable in principle by Rowland-Yassawi",
)
# ---------------------------------------------------------------------------------------------- 20
add(
    statement="The Riordan numbers (1, 0, 1, 1, 3, 6, 15, 36, ...) never leave remainder 16 on division by 32.",
    formal="A005043(n) mod 32 != 16 for all n >= 0 (every other residue class mod 32 occurs).",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Tested to N", truth_detail="All n <= 100000.",
    novelty="Not found by us",
    novelty_detail=("OEIS A005043: no mention. arXiv 'Riordan numbers' + modulo: 2 hits, not this statement. Krattenthaler-Mueller arXiv:1608.05657 treat "
                    "Motzkin, Riordan, Schroder numbers modulo powers of 2 (not read; the statement may be implicit there). "
                    "Provable in principle by Rowland-Yassawi or by the Krattenthaler-Mueller method."),
    status="weak", drop_reason="A single missing residue of a 2-automatic sequence; decidable and of low surprise.",
    surplus_bits=sb(100000 * math.log2(32 / 31), H_RESID), hypotheses_tried=H_RESID, searches=["1fa6bf94bf2d", "6607294a31dd"],
    script=PY + "kill_far.py resid riordan 100000",
    notes="provable in principle by Rowland-Yassawi",
)
# ---------------------------------------------------------------------------------------------- 21
add(
    statement="Central Delannoy numbers and the numbers A002893 only ever leave the remainders 1, 3, 13, 15 on division by 16.",
    formal="A001850(n) mod 16 in {1,3,13,15} and A002893(n) mod 16 in {1,3,13,15} for all n >= 0.",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Tested to N", truth_detail="All n <= 100000 for both sequences.",
    novelty="Not found by us",
    novelty_detail=("OEIS A001850 and A002893: no mention of residues mod 16. Both are Lucas sequences mod 2 with a(0) = 1, a(1) = 3, so the statement is a "
                    "2-adic lift of Lucas' congruence; provable in principle by Rowland-Yassawi."),
    status="weak", drop_reason="Decidable automatic-sequence statement of the same type as S5-0004 but less sharp.",
    surplus_bits=sb(1000, H_RESID), hypotheses_tried=H_RESID, searches=["3b244d4ea830", "1efa72e8f6c5"],
    script=PY + "kill_far.py resid central_delannoy 100000",
    notes="provable in principle by Rowland-Yassawi",
)
# ---------------------------------------------------------------------------------------------- 22
add(
    statement="For n >= 4 the Franel numbers leave only the remainders 0, 4, 8, 12, 16, 20, 24, 26 on division by 32.",
    formal="A000172(n) mod 32 in {0,4,8,12,16,20,24,26} for all n >= 4.",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Tested to N", truth_detail="All n <= 100000.",
    novelty="Not found by us",
    novelty_detail="OEIS A000172: 2-adic valuation is mentioned, this residue set is not. Provable in principle by Rowland-Yassawi.",
    status="weak", drop_reason="Mostly a restatement of v_2(f_n) >= 2 except when f_n == 26 mod 32; low surprise, decidable.",
    surplus_bits=sb(1000, H_RESID), hypotheses_tried=H_RESID, searches=["8e1529ed8d91"],
    script=PY + "kill_far.py resid B(3,0,0,1) 100000",
    notes="provable in principle by Rowland-Yassawi",
)
# ---------------------------------------------------------------------------------------------- 23
add(
    statement="Guess: large Schroder numbers never leave remainder 5 on division by 25 (and little Schroder numbers never 15).",
    formal="A006318(n) mod 25 != 5; A001003(n) mod 25 != 15.",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Refuted", truth_detail="A006318(3879) == 5 (mod 25); little Schroder s(3879) == 15 (mod 25).",
    novelty="Not found by us", novelty_detail="OEIS A006318: no mention; not searched further after the kill.",
    status="killed", drop_reason="Counterexample at n = 3879, twelve times beyond the discovery range.",
    hypotheses_tried=H_RESID, searches=["48d7ca1bc8dc"], script=PY + "kill_far.py resid large_schroeder 100000",
)
# ---------------------------------------------------------------------------------------------- 24
add(
    statement="Guess: the Apery-like numbers A005258 miss six residue classes modulo 19.",
    formal="{A005258(n) mod 19 : n >= 0} omits 6 classes (as seen for n <= 329).",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Refuted", truth_detail="First previously missing residue appears at n = 381; all 19 classes occur by n = 10^5.",
    novelty="Not found by us", novelty_detail="Not searched after the kill.",
    status="killed",
    drop_reason=("Counterexample at n = 381. Lesson: for a Lucas sequence mod p the residues are products of a(digit), so a multiplicative semigroup that is "
                 "not yet closed at n ~ p^2 looks like forbidden residues."),
    hypotheses_tried=H_RESID, script=PY + "kill_far.py resid B(2,1,0,1) 100000",
)
# ---------------------------------------------------------------------------------------------- 25
add(
    statement="Guess: the Apery numbers take only 10 residues modulo 25.",
    formal="|{A005259(n) mod 25}| = 10 (as seen for n <= 329).",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Refuted", truth_detail="An eleventh residue appears at n = 1562; 13 residues occur for n <= 10^5, the last first appearing at n = 39062.",
    novelty="Not found by us", novelty_detail="Not searched after the kill.",
    status="killed", drop_reason="Counterexample at n = 1562; the residue set mod 25 is still growing at n = 39062.",
    hypotheses_tried=H_RESID, searches=["82375c0d1eea"], script=PY + "kill_far.py resid B(2,2,0,1) 100000",
)
# ---------------------------------------------------------------------------------------------- 26
add(
    statement="Guess: Fine numbers never leave remainder 10 or 11 on division by 27.",
    formal="A000957(n) mod 27 not in {10, 11}.",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Refuted", truth_detail="Both residues occur, first at n = 2277.",
    novelty="Not found by us", novelty_detail="Not searched after the kill.",
    status="killed", drop_reason="Counterexample at n = 2277.",
    hypotheses_tried=H_RESID, script=PY + "kill_far.py resid fine 100000",
)
# ---------------------------------------------------------------------------------------------- 27
add(
    statement="Bell numbers never leave remainder 0 or 6 on division by 8.",
    formal="A000110(n) mod 8 not in {0, 6} for all n.",
    source=SRC_RESID, discovery_range="n <= 329",
    truth="Proven", truth_detail="Bell numbers mod 8 are purely periodic with period 24 (Touchard-type congruences; Lunnon-Pleasants-Stephens); one period was inspected.",
    novelty="Known", novelty_detail="Periodicity of Bell numbers modulo prime powers is classical (Lunnon, Pleasants, Stephens 1979); period 24 mod 8.",
    status="lemma", drop_reason="Periodic sequence: a finite check over one period.",
    surplus_bits=0.0, hypotheses_tried=H_RESID, script=PY + "detect.py resid",
)
# ---------------------------------------------------------------------------------------------- 28
add(
    statement="Calibration: the Catalan number C_n is odd exactly when n = 2^k - 1.",
    formal="A000108(n) odd iff n + 1 is a power of 2; more precisely v_2(C_n) = s_2(n+1) - 1.",
    source=SRC_VAL, discovery_range="n <= 329",
    truth="Proven", truth_detail="Kummer's theorem; re-checked for n <= 100000.",
    novelty="Known", novelty_detail="OEIS A000108 comments (Deutsch-Sagan).",
    status="known", drop_reason="Calibration target, recovered (both the 'odd iff' rule and the valuation rule s_2(n+1) - 1).",
    surplus_bits=sb(100000, H_VAL), hypotheses_tried=H_VAL, searches=["f799353d3f91"], script=PY + "kill_far.py resid catalan 100000",
)
# ---------------------------------------------------------------------------------------------- 29
add(
    statement="The exact power of 3 dividing the Apery-like number A005258(n) = sum_k C(n,k)^2 C(n+k,k) is 3^(number of digits 1 in the base-3 expansion of n).",
    formal="v_3(A005258(n)) = #{i : n_i = 1} where n = sum n_i 3^i, for all n >= 0.",
    source=SRC_VAL, discovery_range="n <= 329",
    truth="Tested to N", truth_detail="All n <= 30000 (val_far.py, exact integers from the recurrence).",
    novelty="Not found by us",
    novelty_detail=("OEIS A005258: no mention of 3-adic valuation. arXiv 'p-adic valuation' + 'Apery-like': 0 hits. The lower bound v_3 >= #digits 1 is of the "
                    "type proved by Delaygue (Arithmetic properties of Apery-like numbers, Compositio 2018; recalled, not re-read: Beukers' conjectures on "
                    "digit-counting lower bounds); the equality was not found but is expected from the Lucas property modulo 9 "
                    "(Rowland-Yassawi-Krattenthaler arXiv:2005.04801 study Lucas congruences mod p^2 for Apery numbers)."),
    status="weak", drop_reason="Single-prime instance; lower bound is of a known type and equality is the expected generic behaviour.",
    surplus_bits=sb(29670, H_VAL), hypotheses_tried=H_VAL, searches=["4e689bd9a9e0", "c5ab34f2caea"], script=PY + "val_far.py",
)
# ---------------------------------------------------------------------------------------------- 30
add(
    statement="The power of 2 dividing the central binomial coefficient C(2n,n) is 2^(number of binary 1s of n).",
    formal="v_2(C(2n,n)) = s_2(n) for all n >= 0 (detector hit on B(2,0,0,1) = sum_k C(n,k)^2 = C(2n,n)).",
    source=SRC_VAL, discovery_range="n <= 329",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0030.md (Kummer 1852).",
    novelty="Known", novelty_detail="Kummer's theorem.",
    status="lemma", drop_reason="Kummer's theorem; listed because it is the m = 1 case of S5-0003.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "detect.py val",
)
# ---------------------------------------------------------------------------------------------- 31
add(
    statement=("Every member of the binomial-sum family with at least one factor C(n,k) satisfies Lucas' rule for every prime: write n in base p, "
               "then a(n) is congruent to the product of the values at the digits."),
    formal="For a >= 1, any b, c >= 0, integer x, prime p, 0 <= n0 < p: B(a,b,c,x)(pn + n0) == B(a,b,c,x)(n) * B(a,b,c,x)(n0) (mod p).",
    source=SRC_LUCAS + "; 161 of 161 non-constant members with a >= 1 pass at all six primes, plus central trinomial and Delannoy numbers.",
    discovery_range="n <= 329, p <= 13",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0031.md (termwise Lucas theorem).",
    novelty="Known", novelty_detail="Classical: Gessel 1982 for Apery numbers; McIntosh; Malik-Straub 2016 for all sporadic Apery-like sequences; the termwise argument is standard.",
    status="lemma", drop_reason="Termwise application of Lucas' theorem.",
    surplus_bits=0.0, hypotheses_tried=H_LUCAS, script=PY + "detect.py lucas",
)
# ---------------------------------------------------------------------------------------------- 32
add(
    statement="For some sequences the Lucas rule survives modulo a higher power of the prime: A005258 modulo 25, Apery numbers modulo 4 and 9, A244973 modulo 16.",
    formal=("a(pn + d) == a(n) a(d) (mod p^e) for all n and digits d: A005258 with p^e = 25; A005259 with 4 and 9; A000172 and A002893 with 4 and 9; "
            "A244973 with 16 (see S5-0004). The exponent is maximal in each case."),
    source="post_far.py: largest e with the Lucas rule mod p^e on exact terms, after detect.py lucas.", discovery_range="n <= 329",
    truth="Tested to N", truth_detail="n <= 20000 (exact terms to 10^5 available; the check uses all pn + d <= 20000).",
    novelty="Known",
    novelty_detail=("Instance of a studied phenomenon: Gessel 1982 (Apery numbers mod p^2 for small p), Rowland-Yassawi-Krattenthaler arXiv:2005.04801 "
                    "'Lucas congruences for the Apery numbers modulo p^2' (linked from OEIS A005259; title only), Straub arXiv:2301.12248 on Gessel-Lucas congruences "
                    "(recalled). The specific pair (A005258, 25) was not looked up."),
    status="known", drop_reason="Instance of the known family of Lucas congruences modulo p^2 for Apery-like numbers; decidable case by case (Rowland-Yassawi).",
    surplus_bits=sb(2000, H_LUCAS), hypotheses_tried=H_LUCAS, searches=["82375c0d1eea", "4e689bd9a9e0"], script=PY + "post_far.py",
    notes="provable in principle by Rowland-Yassawi",
)
# ---------------------------------------------------------------------------------------------- 33
add(
    statement="Calibration: the number of partitions of 5n+4 is divisible by 5 (also 7n+5 by 7, 11n+6 by 11, 25n+24 by 25).",
    formal="p(5n+4) == 0 (mod 5), p(7n+5) == 0 (mod 7), p(11n+6) == 0 (mod 11), p(25n+24) == 0 (mod 25).",
    source=SRC_RAMA, discovery_range="indices < 6000",
    truth="Proven", truth_detail="Ramanujan 1919; re-checked for all indices < 120000.",
    novelty="Known", novelty_detail="Ramanujan's congruences (OEIS A000041).",
    status="known", drop_reason="Calibration target, recovered by the Ramanujan-type detector.",
    surplus_bits=sb(24000 * math.log2(5), H_RAMA), hypotheses_tried=H_RAMA, searches=["f3ad10d8b43d"], script=PY + "partlike.py kill",
)
# ---------------------------------------------------------------------------------------------- 34
add(
    statement="Cubic partitions (generating function 1/(f1 f2)): a(3n+2) is divisible by 3 and a(9n+8) by 27.",
    formal="[q^(3n+2)] 1/(f1 f2) == 0 (mod 3); [q^(9n+8)] 1/(f1 f2) == 0 (mod 27); f_k = prod (1 - q^(kn)).",
    source=SRC_RAMA, discovery_range="indices < 6000",
    truth="Proven", truth_detail="Chan 2010 (a(3n+2) == 0 mod 3, a(9n+8)-type family mod 3^k); re-checked for indices < 120000.",
    novelty="Known", novelty_detail="OEIS A002513 ('a(3n+2) = 0 (mod 3)'); H.-C. Chan, Ramanujan's cubic continued fraction and an analog of his 'most beautiful identity' (2010); Chen-Lin arXiv:0910.1263.",
    status="known", drop_reason="Published (Chan 2010).",
    surplus_bits=sb(13000 * math.log2(27), H_RAMA), hypotheses_tried=H_RAMA, searches=["0cfed8bd701f"], script=PY + "partlike.py kill",
)
# ---------------------------------------------------------------------------------------------- 35
add(
    statement=("Census: in the family of products f1^a f2^b f3^c (and l-regular, l-core, multipartition functions) the detector finds 9896 "
               "Ramanujan-type congruences a(An+B) == 0 (mod M) on 191 functions; every one of them survives a 20-fold extension of the range."),
    formal=("For each of the 9896 triples (function, (A,B), M) in data/kill_rama.json with A <= 49, M in {2,3,4,5,7,8,9,11,13,16,25,27,49}: the coefficient of "
            "q^(An+B) is divisible by M for all An+B < 120000."),
    source=SRC_RAMA, discovery_range="indices < 6000 (at least 40 terms per progression)",
    truth="Tested to N", truth_detail="All 9896 hold for indices < 120000 (0 dead).",
    novelty="Known",
    novelty_detail=("Instances of the classical parametric family of Ramanujan-type congruences for eta-quotients (Ramanujan, Gordon, Andrews, Chan, Hirschhorn-Sellers, ...). "
                    "Each is provable in principle by Radu's algorithm / a Sturm-bound check; no individual instance was looked up, and no claim is made that each is printed."),
    status="lemma", drop_reason="Decidable class (eta-quotients on Gamma_0(N)): provable in principle by Radu's algorithm; no single instance stood out.",
    surplus_bits=0.0, hypotheses_tried=H_RAMA, searches=["aef66e22ca2b"], script=PY + "partlike.py detect && " + PY + "partlike.py kill",
    notes="provable in principle by Radu's algorithm (Sturm bound). A zero kill rate over 9896 hits says the discovery filter (>= 40 terms, N = 6000) is strict enough here.",
)
# ---------------------------------------------------------------------------------------------- 36
add(
    statement="Guess: the sum-of-divisors function sigma(n) never leaves remainder 10 on division by 12.",
    formal="sigma(n) mod 12 != 10 for all n >= 1.",
    source=SRC_ARITH, discovery_range="n <= 20000",
    truth="Refuted", truth_detail="sigma(31213) = sigma(13 * 7^4) = 14 * 2801 = 39214 == 10 (mod 12); first counterexample.",
    novelty="Not found by us", novelty_detail="OEIS A000203: no mention of residues mod 12.",
    status="killed", drop_reason="Counterexample n = 31213 just beyond the discovery range (needs sigma(q^4) == 5 mod 12, first at q = 7).",
    hypotheses_tried=H_ARITH, searches=["238f324bd08e"], script=PY + "arith_witness.py",
)
# ---------------------------------------------------------------------------------------------- 37
add(
    statement="Guess: the number of ways to write n as an ordered product of four factors is never divisible by 9.",
    formal="d_4(n) = (d*d)(n) mod 9 != 0.",
    source=SRC_ARITH, discovery_range="n <= 20000",
    truth="Refuted", truth_detail="d_4(46656) = d_4(2^6 3^6) = 84^2 == 0 (mod 9); first counterexample.",
    novelty="Not found by us", novelty_detail="Not searched after the kill.",
    status="killed", drop_reason="Counterexample n = 46656 = 6^6 (C(a+3,3) is divisible by 3 first at a = 6, by 9 first at a = 24, so 9 needs two exponents >= 6).",
    hypotheses_tried=H_ARITH, script=PY + "arith_witness.py",
)
# ---------------------------------------------------------------------------------------------- 38
add(
    statement="The number of ways to write n as an ordered product of four factors always leaves remainder 0, 1 or 4 on division by 5.",
    formal="d_4(n) mod 5 in {0, 1, 4} for all n >= 1.",
    source=SRC_ARITH, discovery_range="n <= 20000",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0038.md (d_4(p^a) = C(a+3,3) is 0, 1 or -1 mod 5); checked to n = 300000.",
    novelty="Known", novelty_detail="Immediate from multiplicativity; a multiplicative-function identity of the kind the brief lists as lemma.",
    status="lemma", drop_reason="Multiplicative function with prime-power values in a multiplicatively closed set.",
    surplus_bits=0.0, hypotheses_tried=H_ARITH, script=PY + "arith.py 300000",
)
# ---------------------------------------------------------------------------------------------- 39
add(
    statement="Pillai's gcd-sum function P(n) = sum_{k<=n} gcd(k,n) never leaves remainder 2 on division by 4.",
    formal="A018804(n) mod 4 != 2.",
    source=SRC_ARITH, discovery_range="n <= 20000",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0039.md: P is multiplicative, P(odd prime power) is odd, P(2) = 3 and 4 | P(2^a) for a >= 2. Checked to n = 300000.",
    novelty="Known", novelty_detail="OEIS A018804 comment: '{a(n)} == 1, 3, 1, 0, 1, 3, 1, 0, ... (mod 4)' (I. Saffold 2017).",
    status="known", drop_reason="Stated in the OEIS entry; elementary.",
    surplus_bits=0.0, hypotheses_tried=H_ARITH, searches=["9569ade20925"], script=PY + "arith.py 300000",
)
# ---------------------------------------------------------------------------------------------- 40
add(
    statement="The product sigma(n) * d(n) (sum of divisors times number of divisors) never leaves remainder 2 or 10 on division by 12.",
    formal="sigma(n) d(n) mod 12 not in {2, 10} for all n >= 1.",
    source=SRC_ARITH, discovery_range="n <= 20000",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0040.md; checked to n = 300000.",
    novelty="Not found by us", novelty_detail="Not looked up beyond OEIS A000203 (no mention); elementary.",
    status="lemma", drop_reason="Short parity argument: sigma d == 2 mod 4 forces n = 2^(odd) * square, and then 3 | sigma(n).",
    surplus_bits=0.0, hypotheses_tried=H_ARITH, searches=["238f324bd08e"], script=PY + "arith.py 300000",
)
# ---------------------------------------------------------------------------------------------- 41
add(
    statement="Guess: sigma(phi(n)) never leaves remainder 5, 10 or 11 on division by 12.",
    formal="sigma(phi(n)) mod 12 not in {5, 10, 11} for n >= 3.",
    source=SRC_ARITH, discovery_range="n <= 20000",
    truth="Refuted", truth_detail="First counterexample at n = 39817 (arith_witness.py).",
    novelty="Not found by us", novelty_detail="Not searched after the kill.",
    status="killed", drop_reason="Counterexample n = 39817; same mechanism as S5-0036 (rare values of sigma).",
    hypotheses_tried=H_ARITH, script=PY + "arith_witness.py",
)
# ---------------------------------------------------------------------------------------------- 42
add(
    statement=("For 18 families of labelled structures in the zoo (involutions, permutations of order dividing m, set partitions with restricted blocks, "
               "labelled forests, sets of lists, ...) the number of structures on a prime number p of labels is 1 (or 2) modulo p."),
    formal="a(p) == c (mod p) with c = number of structures on Z/p invariant under the shift x -> x+1 (c = 1 or 2 in all 18 cases).",
    source=SRC_SUPER + " (exp-formula part of the zoo).", discovery_range="primes 5..199",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0042.md (orbit counting under the cyclic group Z/p).",
    novelty="Known", novelty_detail="Standard group-action argument (e.g. involutions: a(p) == 1; Bell: B(p) == 2, Touchard).",
    status="lemma", drop_reason="Cyclic group action; the brief lists this as lemma.",
    surplus_bits=0.0, hypotheses_tried=H_SUPER, script=PY + "detect.py super",
)
# ---------------------------------------------------------------------------------------------- 43
add(
    statement="The power of 3 (or of 5) dividing the Genocchi number G_2n equals the power of 3 (or 5) dividing n.",
    formal="v_p(G_{2n}) = v_p(n) for p = 3 and p = 5, n >= 1, where G_{2n} = 2(4^n - 1)|B_{2n}| (1, 1, 3, 17, 155, ...).",
    source=SRC_VAL, discovery_range="n <= 250",
    truth="Proven", truth_detail="areas/congruences/proofs/S5-0043.md (von Staudt-Clausen, lifting the exponent, Adams and Kummer congruences).",
    novelty="Known", novelty_detail="Follows from classical Bernoulli-number theorems; not looked up as a stated result.",
    status="lemma", drop_reason="Direct consequence of von Staudt-Clausen and Kummer's congruence.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "detect.py val",
)
# ---------------------------------------------------------------------------------------------- 44
add(
    statement="Guess: sigma(d(n)) never leaves remainder 5, 10 or 11 on division by 12. It holds for every n up to 300000 and is still false.",
    formal="sigma(d(n)) mod 12 not in {5, 10, 11}.",
    source=SRC_ARITH, discovery_range="n <= 20000, extended to n <= 300000 without a counterexample",
    truth="Refuted",
    truth_detail="Constructed counterexample n = 210^6 = 85766121000000: d(n) = 7^4 = 2401 and sigma(2401) = 2801 == 5 (mod 12).",
    novelty="Not found by us", novelty_detail="Not searched.",
    status="killed",
    drop_reason=("Counterexample by reasoning, far outside any brute-force range: d(n) takes every positive integer value, and sigma(m) == 5 mod 12 "
                 "first at m = 2401. Instructive: 'tested to 300000' was worthless here because d(n) stays small."),
    hypotheses_tried=H_ARITH, script=PY + "arith.py 300000",
)

if __name__ == "__main__":
    led = Ledger(STRAT)
    if led.path.exists() and led.path.read_text().strip():
        sys.exit("shard already has records; not appending")
    errs = []
    for i, f in enumerate(C, 1):
        errs += Candidate(id=f"S5-{i:04d}", strategy=STRAT, **f).validate()
        if f["status"] == "survivor" and not f.get("script"):
            errs.append(f"S5-{i:04d}: survivor without script")
    if errs:
        sys.exit("\n".join(errs))
    for f in C:
        c = led.add(**f)
        print(c.id, c.status, c.truth, "|", c.novelty, "|", round(c.surplus_bits, 1), "|", c.statement[:70])
    print(len(C), "candidates written to", led.path)
