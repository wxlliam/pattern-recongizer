"""Append the wave-2 candidates S5-0046..S5-0075 to the S5-congruences shard (validates all first; refuses to run twice).

    .venv/bin/python areas/congruences/wave2/record.py
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from hunter import Ledger
from hunter.candidate import Candidate

STRAT = "S5-congruences"
AREA = "congruences, divisibility and p-adic patterns of combinatorial and arithmetic sequences"
PY = ".venv/bin/python areas/congruences/wave2/"
H_VAL, H_RES, H_CEN = 134704420 + 10317, 203361, 501 + 6934
PR = json.loads((HERE / "data" / "prior.json").read_text())
PR2 = json.loads((HERE / "data" / "prior2.json").read_text())
FAR = json.loads((HERE / "data" / "far_results.json").read_text())


def q(cid):
    out = [x["qid"] for x in PR.get(cid, []) if x.get("qid")]
    out += [qid for (c, qid) in PR2.values() if c == cid]
    return sorted(set(out))


def sb(bits, hyp, params=0):
    return round(bits - 8 * params - math.log2(hyp), 1)


ZOO = ("wave-2 zoo (zoo2.py + seqgen.c): 1038 base sequences x 5 variants (base, partial sums, alternating partial sums, binomial "
       "transform, inverse binomial transform) = 5190 sequences, residues mod 2^64, 3^39, 5^27, 7^22 for n <= 2047; base sequences: "
       "875 sums B[e0..e4;x](n) = sum_{k=0}^n x^k C(n,k)^e0 C(n+k,k)^e1 C(2k,k)^e2 C(2n-2k,n-k)^e3 C(n,2k)^e4 (1 <= e0+..+e4 <= 4, "
       "x in {1,-1,2,-2,3,-3,4}), 25 named sums (Motzkin, Schroeder, Almkvist-Zudilin, Zagier B, Catalan-Larcombe-French, ...), "
       "138 row power sums sum_k (+-1)^k T(n,k)^j, j = 1..8, of 11 triangles (binomial, Eulerian, Stirling of both kinds, Delannoy, "
       "Gaussian q = 2 and 3, Narayana, trinomial, ballot, Lah)")
SRC_VAL = ("analyze.py: v_p(a(n)), p = 2,3,5,7, fitted exactly over Q by a constant plus at most 3 of 24-39 digit features (s_p(cn+d), "
           "digit counts, 2-digit block counts, v_p(n+d), n mod p, ...) on n = 1..599, then exact check on n = 600..2047; " + ZOO)
SRC_RES = ("resdetect.py: largest k with a(n) mod p^k a function of a digit statistic (s_p(n), Thue-Morse, Rudin-Shapiro, block counts, "
           "v_p(n), v_p(n+1)) or equal to the product of a(digit) over the digits, discovery n < 600, holdout to 2047; " + ZOO)
SRC_CEN = ("census.py: parameter-free tests on the same zoo: (A) v_2(S(n)) = log2(number of odd terms) for the 501 sums with odd x; "
           "(B) v_p(a(n)) = sum of v_p(a(digit)) over base-p digits, p = 3,5,7, 6934 (sequence, prime) pairs; " + ZOO)
DISC = "n = 1..599 (fit), first holdout n = 600..2047"
C = []


def add(**f):
    f.setdefault("area", AREA)
    f.setdefault("kind", "congruence")
    f.setdefault("discovery_range", DISC)
    C.append(f)


BELUHOV = ("Closest prior art: N. Beluhov, Powers of 2 in High-Dimensional Lattice Walks, arXiv:2506.12789 (Prop. 3 is exactly the pure "
           "row power sums of Pascal's triangle, i.e. S5-0003, found by the wave-1 debunker; the abstract says its methods 'apply to a wider "
           "range of problems'). Only the abstract was read by us.")

# ------------------------------------------------------------------------------------------------ 46
add(kind="family",
    statement=("Take a sum of products of binomial coefficients such as sum_k C(n,k)^2 C(n,2k)^2. By Lucas' theorem the number of odd "
               "terms is a power of two, 2^w, where w counts a block pattern in the binary expansion of n. For eleven such sums the exact "
               "power of 2 dividing the whole sum is 2^w: for example the power of 2 in sum_k C(n,k)^2 C(n,2k)^2 is the number of places "
               "where two 1s are adjacent in binary n (the Rudin-Shapiro statistic)."),
    formal=("For n >= 1 let e11(n), e10(n) be the numbers of (overlapping) occurrences of the blocks 11 and 10 in the binary expansion of n, "
            "s2(n) the number of 1s. Claims, all sums over k = 0..n: "
            "(a) v_2(sum_k x^k C(n,k)^2 C(n,2k)^2) = e11(n) for x in {1,-3}; (b) v_2(sum_k x^k C(n,k) C(n,2k)^2) = e11(n) for x in {-1,3}; "
            "(c) v_2(sum_k x^k C(n+k,k)^2 C(n,2k)^2) = e10(n) for x in {1,-3}; (d) v_2(sum_k x^k C(n,2k)^e) = s2(n) - (n mod 2) for "
            "(e,x) in {(2,1),(2,-3),(4,1),(4,-3)}; (e) v_2(sum_k (-3)^k C(n,k)^e) = s2(n) for e in {2,4}. In every case the number of odd "
            "terms is exactly 2^(right-hand side) (Lucas/Kummer). The same recipe is false for most sums: among the 96 sums of the zoo "
            "with odd x whose number of odd terms is a non-constant power of two only these (plus x = 1 and x = -1 of (e): Kummer, S5-0003, and sums that "
            "vanish for odd n) obey it; e.g. it fails for sum_k C(n,k)^2 C(n,2k) at n = 3 and for sum_k C(n+k,k)^4 at n = 16 (S5-0047)."),
    source=SRC_CEN + " Found first as fitted laws '#pair11', '#pair10', 's2(n) - [n odd]' by " + SRC_VAL,
    truth="Tested to N",
    truth_detail=("All n <= 20000 for the 11 sums (seqgen.c residues mod 2^64, zero failures, valuations up to 14; far.py / verify_far.py), "
                  "and exact integers for n <= 300 with the count of odd terms checked (check_S5-0046.py). Case (d) with e = 2, x = 1 is "
                  "half explained: sum_k C(n,2k)^2 = (C(2n,n) + [n even] (-1)^(n/2) C(n,n/2))/2, Kummer for odd n."),
    novelty="Not found by us",
    novelty_detail=("OEIS local: the four integer sequences (a), (b), (c), sum C(n,2k)^4 are not in the snapshot; e11 = A014081 and "
                    "e10 = A033264, whose entries do not mention binomial sums or valuations. OEIS search '2-adic valuation sum "
                    "binomial(n,k)^2*binomial(n,2k)^2': 0. arXiv: '2-adic valuation'+'binomial sums' (1 unrelated hit), 'Rudin-Shapiro'+"
                    "'binomial coefficients'+valuation (0), 'sums of powers of binomial coefficients'+'2-adic' (0), 'number of odd'+... (0). "
                    + BELUHOV + " These products with C(n,2k) are not in that abstract; whether the method covers them was not checked."),
    status="survivor", surplus_bits=sb(19400, H_VAL + H_CEN, 1), hypotheses_tried=H_VAL + H_CEN, searches=q("S5-0046"),
    script=PY + "check_S5-0046.py 300 --far",
    notes=("surplus_bits: 1 bit per n in 600..20000 for one member only. Same phenomenon as S5-0003 (now Known): the valuation of a sum "
           "of 2^w odd terms plus even terms equals w. A proof along debunk/powersum/proof.md (functions in 1+2R on carry classes) looks "
           "plausible; the sign conditions x == 1 mod 4 (even exponents) and x == 3 mod 4 (odd exponent of C(n,k)) are part of the claim."))
# ------------------------------------------------------------------------------------------------ 47
add(statement=("The same recipe (power of 2 in the sum = number of odd terms) predicts that sum_k C(n+k,k)^4 is divisible by exactly "
               "2^(number of 0s in binary n). True for n = 1..15, false at n = 16."),
    formal=("S(n) = sum_{k=0}^n C(n+k,k)^4. The number of odd terms is 2^(z(n)), z(n) = number of 0 digits of binary n (C(n+k,k) odd iff "
            "n AND k = 0, k <= n). Claim v_2(S(n)) = z(n)."),
    source=SRC_CEN, discovery_range="n = 1..15",
    truth="Refuted", truth_detail="n = 16: z(16) = 4 but v_2(S(16)) != 4 (check_S5-0046.py prints the control; 3 failures for n < 64).",
    novelty="Not found by us", novelty_detail="no searches run: refuted first",
    status="killed", drop_reason="Counterexample n = 16.", surplus_bits=0.0, hypotheses_tried=H_CEN, script=PY + "check_S5-0046.py 300",
    notes="Kept as the control for S5-0046: the odd-term recipe is not automatic. With exponent 2 it already fails at n = 4.")
# ------------------------------------------------------------------------------------------------ 48
add(kind="family",
    statement=("Square the Eulerian numbers in row n and add them up: the result is divisible by 2 exactly s2(n-1) times (s2 = number of "
               "1s in binary). The same holds for 4th, 6th and 8th powers. For Narayana numbers the even power sums are divisible by 2 "
               "exactly as often as the Catalan number C_n, and for Gaussian binomials at q = 3 exactly s2(n) times."),
    formal=("A(n,k), k = 0..n-1: Eulerian numbers (A(n,k) = (k+1)A(n-1,k) + (n-k)A(n-1,k-1), A(1,0) = 1). N(n,k) = C(n,k)C(n,k-1)/n, "
            "k = 1..n. [n,k]_3: Gaussian binomial at q = 3. For m = 1,2,3,4 and n >= 1: (a) v_2(sum_k A(n,k)^(2m)) = s2(n-1); "
            "(b) v_2(sum_k N(n,k)^(2m)) = s2(n+1) - 1 (= v_2(Catalan(n))); (c) v_2(sum_k [n,k]_3^(2m)) = s2(n) (m = 1, 2 to n = 20000; "
            "m = 3, 4 to 2047). False for the exponent 3: Eulerian at n = 4, Narayana at n = 6."),
    source=SRC_VAL,
    truth="Tested to N",
    truth_detail=("Eulerian and Narayana, exponents 2,4,6,8: all n <= 20000 (seqgen.c mod 2^64, zero failures); exact integers n <= 300 "
                  "(check_S5-0048.py). Gaussian q = 3: exponents 2, 4 to n = 20000, exponents 6, 8 to n = 2047."),
    novelty="Not found by us",
    novelty_detail=("OEIS: sum of squares of Eulerian numbers is A168562 and of Narayana numbers A319743; neither entry mentions "
                    "valuations, powers of 2 or parity (entries read). arXiv: 'Eulerian numbers'+'2-adic' (0), 'Narayana numbers'+'2-adic "
                    "valuation' (0), 'Eulerian numbers'+'sum of squares'+divisibility (0). " + BELUHOV +
                    " A(n,k) == C(n-1,k) and [n,k]_3 == C(n,k) (mod 2), so (a) and (c) are the statement of S5-0003 for other triangles "
                    "with the same parity pattern; the Narayana row has a number of odd terms that is not a power of 2."),
    status="survivor", surplus_bits=sb(19400, H_VAL, 1), hypotheses_tried=H_VAL, searches=q("S5-0048"),
    script=PY + "check_S5-0048.py 300 --far",
    notes=("Analogue of S5-0003 (Known since the debunk, Beluhov Prop. 3) for triangles that are not products of factorials. If the "
           "1+2R argument of debunk/powersum/proof.md extends, this becomes a lemma; that was not attempted."))
# ------------------------------------------------------------------------------------------------ 49
add(statement=("Add up the j-th powers of the Delannoy numbers on the n-th antidiagonal (n+1 odd numbers). For every j from 1 to 8 the "
               "sum is divisible by 2 exactly as often as n+1 is. For j = 1 this is the classical fact about Pell numbers."),
    formal=("D(a,b) = sum_i C(a,i) C(b,i) 2^i (Delannoy). For j = 1..8 and n >= 0: v_2(sum_{k=0}^n D(n-k,k)^j) = v_2(n+1). "
            "j = 1: the sum is the Pell number P(n+1) and v_2(P(m)) = v_2(m). Trivial when n+1 is odd or n+1 == 2 (mod 4); for even j "
            "also when 16 does not divide n+1 (odd squares are 1 mod 8)."),
    source=SRC_VAL,
    truth="Tested to N",
    truth_detail=("j = 1, 2, 3: all n <= 20000 (seqgen.c mod 2^64; 1250 values of n with 16 | n+1, valuations up to 14). j = 4..8: "
                  "n <= 2047 in the zoo and exact integers n <= 400 (check_S5-0049.py; --far reruns j = 1..8 to 20000). Control: the "
                  "all-odd triangle of Gaussian binomials at q = 2 fails (odd j at n = 3, j = 2 at n = 63)."),
    novelty="Not found by us",
    novelty_detail=("OEIS: sum_k D(n-k,k)^2 is A026933 (entry read: g.f. via companion Pell numbers, nothing on valuations); the cubes "
                    "are not in the snapshot. arXiv: 'Delannoy numbers'+'2-adic' (0), +'power sums'+congruence (0), 'Delannoy'+valuation"
                    "+'Pell' (0), 'Delannoy numbers'+'2-adic valuation' (0). The case j = 1 is classical (Pell numbers)."),
    status="survivor", surplus_bits=sb(1250 * 4, H_VAL, 1), hypotheses_tried=H_VAL, searches=q("S5-0049"),
    script=PY + "check_S5-0049.py 400 --far",
    notes=("surplus_bits: about 4 bits for each of the 1250 n <= 20000 with 16 | n+1 (j = 2 only). Not attempted: D(a,b) mod 2^r is a "
           "2-adically continuous function of (a,b), which may give a short proof."))
# ------------------------------------------------------------------------------------------------ 50
dg = FAR["digit"]
held = sorted(k for k, v in dg.items() if v["failures"] == 0)
add(kind="family",
    statement=("For the Franel numbers f(n) = sum_k C(n,k)^3 the exact power of 5 dividing f(n) is 5^(number of digits 2 of n in "
               "base 5), and the exact power of 7 is 7^(number of digits 3 in base 7). More generally, for a list of Apery-like sequences "
               "the p-adic valuation of a(n) is the sum of the valuations of a(d) over the base-p digits d of n. Lucas' theorem only "
               "gives this modulo p; Delaygue's theorem gives 'at least'."),
    formal=("Digit-additivity: v_p(a(n)) = sum_i v_p(a(n_i)) for n = sum n_i p^i. Members (sequence, p, digit valuations): Franel "
            "sum C(n,k)^3: p = 5 (v = 1 at digit 2), p = 7 (digit 3); A005258 sum C(n,k)^2 C(n+k,k): p = 3 (digit 1; = wave-1 S5-0029); "
            "sum (-1)^k C(n,k)^2 C(n+k,k): p = 7 (digit 3); A002893 sum C(n,k)^2 C(2k,k): p = 5 (digit 2); sum C(n,k) C(2k,k) C(2n-2k,n-k): p = 5 (digit 2), p = 7 (digit 3); sum C(2k,k) C(2n-2k,n-k) C(n,2k): "
            "p = 5 (2), p = 7 (3); Catalan-Larcombe-French sum C(n,2k) C(2k,k)^2 4^(n-2k): p = 5 (2), p = 7 (3); sum C(n,k) C(n+k,k)^2: "
            "p = 7 (3); sum (-1)^k C(n,k) C(n+k,k) C(n,2k): p = 7 (3); sum (-3)^k C(2k,k)^2 C(n,2k): p = 7 (3); Zagier B "
            "sum (-1)^k 3^(n-3k) C(n,3k) (3k)!/k!^3: p = 7 (3); sum C(n,k)^6: p = 3 (digit 2). Full list of the pairs that held to "
            "20000, variants included: " + "; ".join(held) + ". Not a general fact: S5-0052, S5-0053, S5-0054 fail late."),
    source=SRC_CEN,
    discovery_range="n <= 2047 (census B: 45 of 6934 (sequence, prime) pairs with a non-trivial digit valuation hold on the whole range)",
    truth="Tested to N",
    truth_detail=("Every listed pair: all n <= 20000 (seqgen.c mod 3^39, 5^27, 7^22), which contains every n with at most 6 base-5 digits "
                  "and 5 base-7 digits; plus point evaluations at 17-50 repdigit-type n up to 976562 = 222222222_5 per base sequence "
                  "(verify_far.py), no failure. Franel (p = 5, 7), A005258 (p = 3), A002893 (p = 5) also with exact integers from their "
                  "recurrences for all n <= 40000 (check_S5-0050.py)."),
    novelty="Not found by us",
    novelty_detail=("Lower bound is Known: E. Delaygue, Arithmetic properties of Apery-like numbers, arXiv:1310.4131 (found by our arXiv "
                    "query 'Franel numbers'+'p-adic valuation'; abstract: lower bounds for p-adic valuations, Beukers' conjectures). "
                    "Equality: OEIS local lookups of v_5 and v_7 of Franel numbers and of 'number of digits 2 in base 5': no entry; "
                    "v_3(sum C(n,k)^6) matches A081603 (number of 2s in ternary n) on 60 terms, entry is the digit count only. OEIS "
                    "A000172 and A005258 entries read: Lucas congruences and p-adic analyticity along m p^r, no exact valuations. arXiv: "
                    "'Apery-like numbers'+'p-adic valuation' (0), 'Lucas congruences'+'Apery'+'modulo p^2' (0), 'Dwork congruences'+"
                    "'Apery'+valuation (0), 'Apery numbers'+'p-adic valuation'+digits (0). Delaygue's paper was not read in full; it may "
                    "discuss when equality holds."),
    status="survivor", surplus_bits=sb(19400, H_CEN, 0), hypotheses_tried=H_CEN, searches=q("S5-0050"),
    script=PY + "check_S5-0050.py 40000 --far",
    notes=("Likely mechanism: Dwork congruences a(n + m p^s)/a(floor(n/p) + m p^(s-1)) == a(n)/a(floor(n/p)) (mod p^s) for constant-term "
           "sequences (Mellit-Vlasenko) reduce equality to a finite check on two-digit n when they hold in ratio form; the three kills "
           "are sums that are not of that type. Not proved here. surplus_bits: 1 bit per n in 600..20000, one member."))
# ------------------------------------------------------------------------------------------------ 51
r = FAR["val2"]["B[2,2,0,0,0;1]"]
add(statement=("Alternating partial sums of the Apery numbers 1, 5, 73, 1445, ...: the sum of the first N terms with signs +,-,+,- is "
               "odd when N is odd, and for even N it is divisible by 2 exactly 3 v_2(N) - 1 times."),
    formal=("A(k) = sum_j C(k,j)^2 C(k+j,j)^2 (A005259). For N >= 1: v_2(sum_{k=0}^{N-1} (-1)^k A(k)) = 3 v_2(N) - [N even]. Sibling: "
            "central Delannoy numbers D(k) = sum_j C(k,j) C(k+j,j): v_2(sum_{k<N} (-1)^k D(k)) = v_2(N)."),
    source=SRC_VAL,
    truth="Tested to N", truth_detail=f"All N <= 20001 for both (seqgen.c mod 2^64, valuations up to {r['max_valuation']}); zero failures.",
    novelty="Not found by us",
    novelty_detail=("OEIS local: the partial-sum sequence and its valuation are not in the snapshot; OEIS A005259 entry read: nothing on "
                    "alternating sums. arXiv: 'Apery numbers'+'2-adic'+sum (0), +'alternating sum'+congruence (0), +'partial sums'+"
                    "'powers of 2' (0). Same type as Z.-W. Sun's Conjecture 57 (4.4) for Franel numbers quoted in OEIS A000172 "
                    "(sum_{k<pn} (-1)^k f_k - (p/3) sum_{k<n} ... divisible by p^(2+2v_p(n)))."),
    status="weak", drop_reason=("Exactness of a divisibility of a known type (Sun-style supercongruences for partial sums of Apery-like "
                               "numbers); expected from A(2n) == A(n) mod 2^(3v+3)-type supercongruences; little surprise."),
    surplus_bits=sb(19400, H_VAL, 2), hypotheses_tried=H_VAL, searches=q("S5-0051"), script=PY + "verify_far.py")
# ------------------------------------------------------------------------------------------------ 52-54
r = dg["7|B[1,1,1,0,1;-1]/base"]
add(statement=("For a(n) = sum_k (-1)^k C(n,k) C(n+k,k) C(2k,k) C(n,2k) the power of 7 dividing a(n) equals the number of digits 4 of "
               "n in base 7 for every n below 1600, and fails at n = 1600 = 4444 in base 7."),
    formal="Claim: v_7(a(n)) = #{i : n_i = 4} in base 7 (v_7(a(d)) = 1 for d = 4 and 0 for the other digits).",
    source=SRC_VAL + " (fitted law '#digit4' on n < 600); also census B.", discovery_range="n = 1..599; held for all n < 1600",
    truth="Refuted", truth_detail=(f"n = 1600 = 4444_7: v_7(a(1600)) = 5, not 4 (exact integers, check_S5-0050.py). Failures up to 20000: "
                                    f"{r['all_bad']}. v_7(a(444_7)) = 3 is still right."),
    novelty="Not found by us", novelty_detail="no searches run: refuted first",
    status="killed", drop_reason="Counterexample n = 1600, the first number with four digits 4 in base 7.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "check_S5-0050.py 100",
    notes="Instructive: a digit-count valuation law that survives 1599 consecutive n. The first failure is at the first n with 4 bad digits.")
r = dg["5|B[1,0,2,0,1;-1]/base"]
add(statement=("For a(n) = sum_k (-1)^k C(n,k) C(2k,k)^2 C(n,2k) the power of 5 dividing a(n) equals the number of digits 3 of n in "
               "base 5 for every n up to 2340; it fails at n = 2341 = 33331 in base 5."),
    formal="Claim: v_5(a(n)) = #{i : n_i = 3} in base 5.",
    source=SRC_VAL + " (fitted law '#digit3', held on the whole zoo range n <= 2047).", discovery_range="n = 1..599, holdout 600..2047 passed",
    truth="Refuted", truth_detail=(f"n = 2341 = 33331_5: v_5 = 6, predicted 4 (seqgen.c mod 5^27 and exact integers in check_S5-0050.py). "
                                    f"30 failures up to 20000, first ones {r['all_bad'][:6]}."),
    novelty="Not found by us", novelty_detail="no searches run: refuted first",
    status="killed", drop_reason="Counterexample n = 2341, past a holdout 2.4 times as long as the discovery range.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "check_S5-0050.py 100",
    notes="Passed the protocol's minimum holdout; killed only by the n = 20000 stage. 3333_5 = 468 is still right (v = 4).")
add(statement=("For a(n) = sum_k C(n+k,k) C(2k,k) C(2n-2k,n-k)^2 the power of 3 dividing a(n) equals the number of digits 2 of n in "
               "base 3 for n < 60, and fails at n = 60."),
    formal="Claim: v_3(a(n)) = #{i : n_i = 2} in base 3 (also for weights (-2)^k and 4^k).",
    source=SRC_CEN, discovery_range="n = 0..59",
    truth="Refuted", truth_detail="n = 60 = 2020_3: v_3(a(60)) = 3, predicted 2 (exact integers, check_S5-0050.py).",
    novelty="Not found by us", novelty_detail="no searches run: refuted first",
    status="killed", drop_reason="Counterexample n = 60.", surplus_bits=0.0, hypotheses_tried=H_CEN, script=PY + "check_S5-0050.py 100")
# ------------------------------------------------------------------------------------------------ 55-63 lemmas
LEM = "areas/congruences/wave2/proofs/lemmas.md"
add(statement="The power of 3 dividing the n-th term of Zagier's sequence B is 3^(sum of the ternary digits of n).",
    formal="a(n) = sum_k (-1)^k 3^(n-3k) C(n,3k) (3k)!/k!^3 (A006077 up to sign). v_3(a(n)) = s_3(n) for all n >= 0.",
    source=SRC_VAL + " (fitted law 's3(n)').", truth="Proven", truth_detail=LEM + " section S5-0055 (one term has strictly smallest valuation); checked n <= 20000 and at repdigits up to 976562.",
    novelty="Known", novelty_detail="Two-line consequence of Legendre's formula and Lucas' theorem; no reference searched.",
    status="lemma", drop_reason="Dominant-term argument with Legendre and Lucas.", surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "verify_far.py")
add(statement=("Sums of p-th powers of binomial coefficients obey Lucas' digit-product rule not only modulo p but modulo p^2: "
               "a(n) is congruent to the product of a(d) over the base-p digits d of n."),
    formal="a(n) = sum_k C(n,k)^p, p prime. a(n) == prod_i a(n_i) (mod p^2). More generally exponent m p^r gives modulus p^(r+1). Observed for p = 3, 5, 7 and exponent 6 with p = 3.",
    source=SRC_RES + " (key 'digit product', k = 2).", truth="Proven", truth_detail=LEM + " section S5-0056; observed on n <= 2047.",
    novelty="Known", novelty_detail="x == y (mod p) implies x^p == y^p (mod p^2), applied termwise to Lucas' theorem; p = 3 is the known Franel case (wave-1 S5-0032).",
    status="lemma", drop_reason="Termwise Lucas plus the p-th power lift.", surplus_bits=0.0, hypotheses_tried=H_RES, script=PY + "resdetect.py 2047")
add(statement="The sum of the 8th powers of the numbers in row n of Pascal's triangle leaves the remainder 2^(number of 1s in binary n) modulo 64.",
    formal="For n >= 1: sum_k C(n,k)^8 == 2^(s2(n)) (mod 64); in general sum_k C(n,k)^(2^j m) == 2^(s2(n)) (mod 2^min(j+3, 2^j m)), j >= 1.",
    source=SRC_RES + " (keys 's2(n)' and 'digit product', k = 6).", truth="Proven", truth_detail=LEM + " section S5-0057; exact check n < 200.",
    novelty="Known", novelty_detail="Elementary (odd^8 == 1 mod 32, symmetric pairing); it also gives S5-0003 (Beluhov, arXiv:2506.12789, Prop. 3) at once when s2(n) <= j+2.",
    status="lemma", drop_reason="Pairing argument.", surplus_bits=0.0, hypotheses_tried=H_RES, script=PY + "resdetect.py 2047")
add(statement=("The sum over k of C(n,k) C(2k,k)^2 C(n,2k) is 1 or 5 modulo 8 according to the Rudin-Shapiro sign of n "
               "(parity of the number of adjacent 11 in binary)."),
    formal="For odd x: sum_k x^k C(n,k) C(2k,k)^2 C(n,2k) == 1 + 4 e11(n) (mod 8).",
    source=SRC_RES + " (key '#11(n) mod 2 (Rudin-Shapiro)', k = 3, four weights x).", truth="Proven", truth_detail=LEM + " section S5-0058; exact check n < 200, zoo n <= 2047.",
    novelty="Known", novelty_detail="Follows from Kummer (v_2 C(2k,k) = s2(k)) and Lucas; no reference searched.",
    status="lemma", drop_reason="Only the terms k = 2^j matter modulo 8.", surplus_bits=0.0, hypotheses_tried=H_RES, script=PY + "resdetect.py 2047")
r = FAR["res2"]["B[2,0,2,0,0;1]"]
add(statement="The sum over k of C(n,k)^2 C(2k,k)^2 is congruent to 5^(number of 1s in binary n) modulo 16.",
    formal="For x == 1 (mod 4): sum_k x^k C(n,k)^2 C(2k,k)^2 == 1 + 4 s2(n) == 5^(s2(n)) (mod 16). Not mod 32 (n = 2, x = 1).",
    source=SRC_RES + " (keys 's2(n) mod 4' and 'digit product', k = 4).", truth="Proven", truth_detail=LEM + f" section S5-0059; checked to n = {r['tested_to']}.",
    novelty="Known", novelty_detail="Same termwise argument as S5-0058. Sibling of S5-0004 (A244973 mod 16), whose statement we did not touch.",
    status="lemma", drop_reason="Only k = 0 and k = 2^j contribute modulo 16.", surplus_bits=0.0, hypotheses_tried=H_RES, script=PY + "verify_far.py",
    notes="Suggests that S5-0004 can be proved the same way (v_2(C(2k,k)) = s2(k) kills all k with s2(k) >= 4 modulo 16).")
add(statement="sum_{k<=n} C(n+k,k) is divisible by 2 exactly s2(n+1) - 1 times, like the Catalan number C_n.",
    formal="sum_{k=0}^n C(n+k,k) = C(2n+1,n); v_p = (s_p(n) + s_p(n+1) - s_p(2n+1))/(p-1).",
    source=SRC_VAL, truth="Proven", truth_detail=LEM + " section S5-0060 (hockey stick + Kummer).", novelty="Known", novelty_detail="Kummer's theorem (1852).",
    status="lemma", drop_reason="Closed form C(2n+1,n).", surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
add(statement="The binomial transform of the Motzkin numbers has the 2-, 3-, 5- and 7-adic valuations of the Catalan number C_(n+1).",
    formal="sum_k C(n,k) M_k = C_(n+1) = sum_k C(n,2k) C_k 2^(n-2k) (Touchard); v_2 = s2(n+2) - 1.",
    source=SRC_VAL + " (four fitted laws, one per prime).", truth="Proven", truth_detail=LEM + " section S5-0061.", novelty="Known",
    novelty_detail="Classical identities (Touchard; OEIS A001006) and Kummer's theorem.", status="lemma", drop_reason="Closed form.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
add(statement="When the weight in the sum is divisible by p, one term has the smallest valuation and the valuation law is read off from it.",
    formal="Example: v_2(sum_k 4^k C(2n-2k,n-k)) = s2(n). The class contains the fitted laws for weights 2, -2, 4 (p = 2) and 3, -3 (p = 3) against central binomial factors.",
    source=SRC_VAL, truth="Proven", truth_detail=LEM + " section S5-0062 (written for the example; the other members were not written out one by one).",
    novelty="Known", novelty_detail="Kummer's theorem and subadditivity of digit sums.", status="lemma", drop_reason="Dominant term.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
add(statement="Many 'laws' for inverse binomial transforms are the valuation of x^n C(2n,n)^c in disguise.",
    formal="Inverse binomial transform of sum_k C(n,k) x^k C(2k,k)^c is x^n C(2n,n)^c; v_p = n v_p(x) + c (2 s_p(n) - s_p(2n))/(p-1). Detector classes '2*s2(n)', '3*s2(n)', 's3(n) - s3(2n)/2', '1/2 s5(n) - 1/4 s5(2n)', ...",
    source=SRC_VAL, truth="Proven", truth_detail=LEM + " section S5-0063.", novelty="Known", novelty_detail="Definition restated; Kummer's theorem.",
    status="lemma", drop_reason="definition", surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
# ------------------------------------------------------------------------------------------------ 64
add(kind="family",
    statement=("For hundreds of sequences in the zoo the partial sums (plain or alternating) over the first N terms are divisible by p "
               "exactly c times as often as N is, plus a periodic correction."),
    formal=("v_p(sum_{k<N} e^k a(k)) = c v_p(N) + (periodic term), e = 1 or -1. Class sizes on the zoo: p = 2: 'v2(N)' 205 sequences, "
            "'2 v2(N)' 15, with periodic corrections 57 more; p = 3: 'v3(N)' 111, others 26; p = 5: 21; p = 7: 15. Examples: central "
            "Delannoy alternating sums (c = 1, p = 2), Franel alternating sums (c = 2, p = 3), Apery (S5-0051)."),
    source=SRC_VAL, truth="Tested to N", truth_detail="Each member for n <= 2047 (exact equality on 600..2047); two members to 20000 (S5-0051).",
    novelty="Not found by us",
    novelty_detail=("Not searched member by member. The divisibility direction is of the type of Z.-W. Sun's conjectures on partial sums of "
                    "Apery-like numbers (one is quoted in OEIS A000172, read by us)."),
    status="weak", drop_reason="Generic for sequences with a Lucas property whose digit sum sum_{d<p} e^d a(d) vanishes mod p; no single surprising member.",
    surplus_bits=sb(1448, H_VAL, 2), hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
# ------------------------------------------------------------------------------------------------ 65-69
add(statement="The antidiagonal sums of the Delannoy array are the Pell numbers, and the Pell number P(m) is divisible by 2 exactly as often as m.",
    formal="sum_{k=0}^n D(n-k,k) = P(n+1) (A000129); v_2(P(m)) = v_2(m).", source=SRC_VAL + " (law 'v2(n+1)').",
    truth="Proven", truth_detail="Classical (lifting the exponent in Z[sqrt 2]); re-checked for n <= 20000.", novelty="Known",
    novelty_detail="OEIS A000129 / A008288 (row sums of the Delannoy triangle are Pell numbers); 2-adic valuation of Pell numbers is standard.",
    status="known", drop_reason="Calibration: the j = 1 case of S5-0049.", surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "check_S5-0049.py")
add(statement="The power of 2 dividing a Motzkin number is 1, 2 or 4 and follows a 2-automatic rule.",
    formal="v_2(A001006(n)) in {0,1,2} for all n, and the sequence v_2(M_n) is 2-regular: its 2-kernel has rank 6 (detected on n <= 2047, closure at depth 4 to 5).",
    source="analyze.py regularity test (rank of the p-kernel of v_p(a(n)) when no sparse digit law fits); " + ZOO,
    truth="Proven", truth_detail="Eu-Liu-Yeh determine M_n modulo 8 (never 0); our kernel computation covers n <= 2047.", novelty="Known",
    novelty_detail="S.-P. Eu, S.-C. Liu, Y.-N. Yeh, Catalan and Motzkin numbers modulo 4 and 8, European J. Combin. 29 (2008); Deutsch-Sagan 2006. Recalled, not re-read.",
    status="known", drop_reason="Calibration of the regularity detector.", surplus_bits=0.0, hypotheses_tried=10317, script=PY + "analyze.py 2047")
add(statement="The power of 2 dividing the Bell number B_n depends only on n modulo 12.",
    formal="v_2(B_n) = 0 if n == 0, 1 (mod 3); 1 if n == 2, 11 (mod 12); 2 if n == 5, 8 (mod 12). (B_n = sum_k S(n,k).)",
    source="analyze.py regularity test on the Stirling-2 row sums; " + ZOO, truth="Proven",
    truth_detail="B_n mod 8 is periodic with period 24 (Touchard congruence); re-checked for n <= 2047.", novelty="Known",
    novelty_detail="T. Amdeberhan, V. De Angelis, V. Moll, Complementary Bell numbers: arithmetical properties and Wilf's conjecture (2013), and wave-1 S5-0027. Recalled, not re-read.",
    status="known", drop_reason="Periodic modulo 8.", surplus_bits=0.0, hypotheses_tried=10317, script=PY + "analyze.py 2047")
add(statement="The power of 3 dividing the large Schroeder numbers looks 3-regular (a finite set of linear rules on base-3 digits) but none of our simple digit formulas fits.",
    formal="S(n) = sum_k C(n+k,2k) Catalan(k) (A006318). The Q-span of the 3-kernel {v_3(S(3^e n + r))} has rank 5 at depth 2 and at depth 3 on n < 75 (values 0,0,1,0,2,0,1,0,1,0,3,1,2,1,2,1,3,...).",
    source="analyze.py regularity test; " + ZOO, discovery_range="n <= 2047", truth="Tested to N",
    truth_detail="Rank 5 at depths 2 and 3 using n <= 2047 only (75 points per kernel element); no far test.", novelty="Not found by us",
    novelty_detail="No searches run beyond the batch OEIS prescreen; candidate left weak.", status="weak",
    drop_reason="Thin evidence (75 points per kernel sequence) and no closed form; not pursued.", surplus_bits=10.0, hypotheses_tried=10317, script=PY + "analyze.py 2047")
add(statement="Calibration: the detector recovers Kummer's theorem for Catalan numbers and central binomial coefficients at p = 3, 5, 7.",
    formal="Narayana row sums = Catalan(n): fitted v_p = (s_p(n) + s_p(n+1) - s_p(2n))/(p-1) in an equivalent digit-sum form; sum_k C(n,k)^2 = C(2n,n): v_p = (2 s_p(n) - s_p(2n))/(p-1); p = 3, 5, 7 (p = 2 is wave-1 S5-0028, S5-0030).",
    source=SRC_VAL, truth="Proven", truth_detail="Kummer's theorem; fitted on 1..599 and exact on 600..2047.", novelty="Known",
    novelty_detail="Kummer 1852; OEIS A000108, A000984.", status="known", drop_reason="Calibration target, recovered for all three odd primes.",
    surplus_bits=0.0, hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
# ------------------------------------------------------------------------------------------------ 70-75
add(statement="Alternating sums of Gaussian binomials at q = 3 are 0 for odd n and 25 modulo 27 for even n >= 4.",
    formal="sum_k (-1)^k [n,k]_3 == 0 (n odd), == -2 (mod 27) (n even, n >= 4).", source=SRC_RES + " (reported as 'function of s3(n)', k = 3).",
    truth="Proven", truth_detail=LEM + " section S5-0070 (Gauss' identity).", novelty="Known", novelty_detail="Gauss' q-binomial identity.",
    status="lemma", drop_reason="Gauss identity; the detector's key s3(n) is n mod 2 in disguise.", surplus_bits=0.0, hypotheses_tried=H_RES, script=PY + "resdetect.py 2047")
add(statement="Power sums of rows of the Lah triangle have a 3-adic valuation that depends only on n mod 3.",
    formal="L(n,k) = C(n-1,k-1) n!/k!. v_3(sum_k L(n,k)^3) = 2 [n == 2 mod 3]; v_3(sum_k L(n,k)^j) = [n == 2 mod 3] for j = 5, 7 and for the alternating sums with j = 2, 4, 8.",
    source=SRC_VAL, truth="Tested to N", truth_detail="n <= 2047 (zoo, residues mod 3^39).", novelty="Not found by us",
    novelty_detail="No searches run; periodic valuations, left weak.", status="weak", drop_reason="Periodic valuation; probably a short congruence argument, not examined.",
    surplus_bits=sb(1448, H_VAL, 1), hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
add(statement="Taking the binomial transform twice does not change the power of 2 dividing the squared Catalan numbers.",
    formal="b(n) = sum_k C(n,k) Catalan(k)^2, c(n) = sum_k C(n,k) b(k). v_2(c(n)) = 2 s2(n+1) - 2 = v_2(Catalan(n)^2).",
    source=SRC_VAL, truth="Tested to N", truth_detail="n <= 2047.", novelty="Not found by us", novelty_detail="No searches run; left weak.",
    status="weak", drop_reason="Isolated curiosity; c(n) = sum_k 2^(n-k) C(n,k) Catalan(k)^2 and the k = n term presumably dominates.",
    surplus_bits=sb(1448, H_VAL, 2), hypotheses_tried=H_VAL, script=PY + "analyze.py 2047")
add(statement=("Two more sums whose power of 2 is a block count of binary n, although every term is even: sum_k C(n,k) C(2n-2k,n-k) C(n,2k)^2 "
               "is divisible by 2 exactly 1 + (number of 01 blocks) times."),
    formal=("e01(n) = number of occurrences of 01 in binary n (n >= 1). (a) v_2(sum_k x^k C(n,k) C(2n-2k,n-k) C(n,2k)^2) = 1 + e01(n), x in {1,-1,3,-3}; "
            "(b) v_2(sum_k x^k C(2k,k) C(2n-2k,n-k) C(n,2k)^2) = 2 s2(n) - e01(n) - 1, x in {-1, 3}."),
    source=SRC_VAL, truth="Tested to N", truth_detail="x = 1 in (a) and x = -1 in (b): all n <= 20000 (valuations up to 27); other weights n <= 2047.",
    novelty="Not found by us", novelty_detail="Only the OEIS batch prescreen and the block-statistic arXiv queries of S5-0046 (0 relevant hits); not searched further.",
    status="weak", drop_reason="Held to 20000 and unexplained, but not promoted: prior-art search and explanation attempt were cut by the time budget.",
    surplus_bits=sb(19400, H_VAL, 2), hypotheses_tried=H_VAL, searches=q("S5-0046")[:4], script=PY + "verify_far.py",
    notes="Lead: probably a dominant-term argument with v_2(C(2m,m)) = s2(m).")
add(statement="Alternating partial sums of the Franel numbers over the first N terms are divisible by 3 exactly 2 v_3(N) times.",
    formal="f(k) = sum_j C(k,j)^3. v_3(sum_{k=0}^{N-1} (-1)^k f(k)) = 2 v_3(N) for N >= 1.",
    source=SRC_VAL, truth="Tested to N", truth_detail="N <= 2048.", novelty="Not found by us",
    novelty_detail=("The inequality >= is the p = 3 case of Z.-W. Sun's Conjecture 57 (4.4) as quoted in OEIS A000172 (entry read; (3/3) = 0 "
                    "gives divisibility by 3^(2 v_3(N))). Exact equality was not found there."),
    status="weak", drop_reason="Exactness of a divisibility recorded in the OEIS entry; tested only to 2048.",
    surplus_bits=sb(1448, H_VAL, 1), hypotheses_tried=H_VAL, searches=q("S5-0050")[:2], script=PY + "analyze.py 2047")
r = FAR["res2"]["B[0,0,1,2,1;-1]"]
add(statement="A binomial transform that is congruent to 5^(number of 1s in binary n) modulo 16.",
    formal="b(n) = sum_{m=0}^n C(n,m) sum_k (-1)^k C(2k,k) C(2m-2k,m-k)^2 C(m,2k). b(n) == 1 + 4 s2(n) (mod 16); fails mod 32 first at n = 4.",
    source=SRC_RES, truth="Tested to N", truth_detail=f"All n <= {r['tested_to']} (seqgen.c mod 2^64).", novelty="Not found by us",
    novelty_detail="No searches run. Provable in principle: fixed-modulus residues of diagonals of rational functions are automatic (Rowland-Yassawi), the automaton was not computed.",
    status="weak", drop_reason="Lucas-type congruence modulo 16 like S5-0004 and S5-0059; decidable by Rowland-Yassawi, low surprise.",
    surplus_bits=sb(19400 * 4, H_RES, 0), hypotheses_tried=H_RES, script=PY + "verify_far.py")

if __name__ == "__main__":
    led = Ledger(STRAT)
    have = led._records()
    if any(int(i.split("-")[1]) >= 46 for i in have):
        sys.exit("wave-2 records already present; not writing twice")
    start = 46
    cands = []
    for j, f in enumerate(C):
        c = Candidate(id=f"S5-{start + j:04d}", strategy=STRAT, **f)
        errs = c.validate()
        if errs:
            sys.exit("\n".join(errs))
        cands.append(c)
    assert led.next_id() == "S5-0046", led.next_id()
    for c in cands:
        led.write(c)
    from collections import Counter
    print(len(cands), "written:", dict(Counter(c.status for c in cands)))
    for c in cands:
        print(c.id, c.status, "|", c.truth, "|", c.novelty, "|", c.statement[:90])
