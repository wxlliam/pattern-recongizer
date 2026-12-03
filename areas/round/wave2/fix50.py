"""Ledger correction: S2-0050 was recorded as killed because of the scan bound 4n+12; its primes grow like 5.7n and it is round to n = 40."""
import json
from w2lib import *
from check_mrr import seq, factor
from hunter import Ledger, budget
from hunter.detect import match
from hunter.prior_art import arxiv
led = Ledger("S2-round")
with budget("S2-round", "wave2 fix50.py: re-examination of scan-D kills (prime growth), S2-0050 corrected") as b:
    v = seq(2, 2, 1, 1, 1, -2, 0, 0, 40); w = seq(2, 2, 1, 1, 2, -1, 0, 0, 40)
    assert all(factor(x)[1] == 1 and max(factor(x)[0], default=1) < 6 * n for n, x in enumerate(v, 1) if n > 1)
    assert all(factor(x)[1] == 1 and max(factor(x)[0], default=1) < 6 * n for n, x in enumerate(w, 1) if n > 1)
    rel = [str(Fraction(w[n], v[n])) for n in range(8)]
    print("sibling w/v:", rel, w[:6])
    sb = round(match.surplus_bits(v[13:], fitted_params=1, hypotheses_tried=496000), 0)
    Q = json.load(open("out/prior_mrr.json")) + json.load(open("out/prior3.json"))[-8:]
    led.update("S2-0050", kind="round", status="survivor", truth="Tested to N", drop_reason="",
        statement="A trinomial cousin of the Mills-Robbins-Rumsey determinant: the n x n determinant of the coefficients of z^(2i-j) in (1+2z+2z^2)^(i+j) equals 1, 4, 96, 14080, 12673024, ... and all its prime factors stay below 6n (checked to n = 40, a 608-digit number).",
        formal="t(m,p) = [z^p](1+2z+2z^2)^m (0 if p < 0 or p > 2m). M_n = det[t(i+j, 2i-j)]_{0<=i,j<n} = 1, 4, 96, 14080, 12673024, 70108839936, 2385570126888960, ...; claim: every prime factor of M_n is < 6n for n >= 2 "
               "(odd parts 1, 1, 3, 55, 1547, 66861, 35547765, 58145688315). The sibling det[t(i+j, 3i)]_n = " + ", ".join(map(str, w[:6])) + ", ... has the same property (ratio to M_n: " + ", ".join(rel[:6]) + "). No closed form was fitted (the ratio M(n+2)M(n)/M(n+1)^2 is not a rational function of degree <= 6 in n, nor on residue classes mod 2 or 3).",
        truth_detail="N = 40 (all n from 2 to 40; exact fmpz determinants; largest prime / n <= 5.67; M_40 has 608 digits; discovery range n <= 12, holdout 13..40). First recorded as killed because the scan's bound 4n+12 is too tight for this family (prime 71 at n = 14); corrected after looking at the prime growth.",
        novelty="Not found by us",
        novelty_detail="Local OEIS + OEIS web search on M_n and on its odd part: no hit; ratios against A005130, A005156, A005158, A005161, A051255, A059475 (ASM / symmetric ASM / plane partition counts) are not simple. arXiv: 'Mills Robbins Rumsey + determinant + trinomial', 'determinant + binomial(i+j,2i-j) + weighted', "
                       "'descending plane partitions + determinant + 2-enumeration', plus the trinomial-determinant queries of S2-0038: nothing relevant. The binomial original det[C(i+j, 2i-j)] is classical (Mills-Robbins-Rumsey 1987; Andrews-Burge); a weighted version containing this one may well exist in that literature, which was not read.",
        surplus_bits=sb, searches=Q, script=".venv/bin/python areas/round/wave2/check_S2-0050.py 40",
        notes="Roundness only; no product formula. For 18 trinomials (b,d) tried with this index pattern only (2,2) (equivalently b^2 = 2d) is round, the same trinomial as in S2-0038. Lead: fit the formula by exponent sequences of each prime (primes up to 6n suggest factorials of 3n- and 6n-type as in 1-enumerations of symmetric plane partitions).")
    w2 = seq(1, 2, 1, 0, 0, 1, 1, 2, 18)
    led.update("S2-0051", formal="det[[z^(i+j+3)](1+z+2z^2)^(i+2)]_{0<=i,j<n}: (4n+12)-smooth for n <= 13, then 2^a times erratic primes: n = 14: 2^105*3*5*89, n = 16: 2^136*17*271, n = 18: prime factor 457. "
               "In total 5 of the 254 distinct round-to-12 sequences of scan D die this way by n = 20 (largest primes such as 10091 at n = 16); two others first counted as kills are genuinely round with primes up to 6n (S2-0050).",
        truth_detail="n = 16: determinant = 2^136 * 17 * 271 (271 > 8n+12 = 140); n = 18 has the prime factor 457", script=".venv/bin/python areas/round/wave2/check_mrr.py 30")
    assert abs(w2[15]) == 2 ** 136 * 17 * 271
    b["raw_hypotheses"] = 7
print(led.get("S2-0050").status, led.get("S2-0051").status)
