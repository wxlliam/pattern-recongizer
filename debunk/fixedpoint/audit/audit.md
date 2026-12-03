# Referee audit: `debunk/fixedpoint/proof.md` (total fixed points over Av(321, consecutive 132) = size of the class)

Verdict: **SOUND-WITH-ERRATA**. The chain Section 1 -> Lemma 3 -> Lemma 4 -> Lemmas 1, 2, 5, 6 -> Section 4 is correct.
Four small errata: two inside the proof (missing or wrong words, the mathematics is unaffected) and two in the
by-product / remark sections (one wording slip, one statement that is false as written).
Only `proof.md` was read; the author's scripts were not read or run.
My programs: `check2.py` (log `check2.log`, run as `check2.py 12 9`, 0 failures), `algebra2.py` (sympy, log `algebra2.log`),
`extras2.py`, `extras2b.py` (Section 7 remarks).

## Step by step

| Step | Status | Referee notes |
|---|---|---|
| 1(a) non-records take the smallest unused value | correct as written | Machine: all 321-avoiders, n <= 9. |
| Word w(sigma), bijection onto Dyck words | correct as written | Machine: encode/decode round trip and surjectivity onto all Dyck words, n <= 9. |
| Primes = sum-indecomposable components | correct as written | Machine n <= 9. |
| Types N / F / R; F blocks = hills UD at height 0; N never follows F | correct as written | Machine n <= 9 (number of F blocks = number of prime factors UD, for every word). |
| (P1) fixed point iff type F | correct as written | Machine: position by position, n <= 9. |
| (P2) (=>) | **correct but needs these extra words** | The text shows i+2 is a non-record and i+1 is a record, but never says that block i+1 has type R rather than F. Add: "block i+1 is not F, because block i+2 is N and an N block never follows an F block". |
| (P2) (<=) | correct as written | Machine for both directions: window by window, for every i from 1 to n-2 (so both ends of the word are covered), occurrence of sigma(i) < sigma(i+2) < sigma(i+1) iff types (N or F, R, N); n <= 9. There is no boundary effect: windows are exactly the triples of consecutive blocks. |
| Lemma 3 (U P D good iff P in W) | correct as written | The type sequence of UPD (F -> R, then a final N) and both directions machine-checked for all Dyck words P of semilength <= 11. The boundary window (t_{m-1}, t_m, final N) is handled correctly; for m = 1 there is no window. |
| Prime facts (non-UD prime: no F, >= 2 blocks, first block R, last block N; good = weakly good for primes) | correct as written | Machine, semilength <= 12. |
| Lemma 4 (a), (b), (c) | correct as written | Machine: each equivalence for every Dyck word of semilength <= 12. |
| Lemma 1 (F = x C B) | correct as written | Each (good word, marked hill) corresponds to exactly one triple; machine: coefficients to degree 12, and the positional form #{sigma in C_n : sigma(k) = k} = c_{k-1} b_{n-k} for all 1 <= k <= n <= 9 directly on permutations. |
| Lemma 2 (C = 1 + A B) | correct as written | Machine to degree 12. |
| b_m = members of C_m not starting with a descent; S-type first prime iff sigma(1) > sigma(2) | correct as written | Machine n <= 9. |
| (*) type of U P D | correct as written | Machine for all P in W, semilength <= 11. |
| Class Q, generating function (x + t)/x | correct as written | Machine to degree 12. |
| Lemma 5 (a) | **correct but needs these extra words** | In the proof, "when Q is a single prime, Q is always in W" is false as a sentence (a single prime that is not good is not in W). It should read "when Q is a single prime, Q never violates the end condition of Lemma 4(c)". The statement of Lemma 5(a) is correct: machine-checked pointwise for all 180231 pairs (good prime P_1, Dyck word Q) of total semilength <= 12, including Q that are not weakly good. |
| Lemma 5 (b) | correct as written | Same pointwise check. |
| Lemma 6 (i), (ii) | correct as written | Every S-type / T-type good prime is produced exactly once (unique first prime of P). Machine: coefficient identities to degree 12. |
| Section 4 algebra | correct as written | Redone with sympy from Lemma 6 only: (1-x-t)(A - xC) equals the sum of the two Lemma 6 relations identically, and F - (C-1) = (xC - A) B identically. Series solution to degree 40: A = xC and F = C - 1. |
| Theorem f_n = c_n | correct as written | Direct count over all permutations (no encoding), n <= 9: 1, 2, 4, 9, 23, 63, 178, 514, 1515. |
| Section 5: s = x^2 B, C = 1/(1-xB), C = B + x^2 B^2, the two cubics | correct, one wording slip | "1/B = 1 - x - t satisfies B = ..." should read "B = 1/(1-x-t) satisfies B = 1 + x(1-x)B^2 + x^3 B^3". Both cubics verified by sympy (series to degree 40, and symbolic elimination). They coincide with the formula lines of OEIS A102403 and A135307 (looked up); direct counts of Dyck paths with no ascent of length 2 and with no UDDU agree with b_n and c_n for n <= 12. The Pan-Qiu-Remmel citation was not checked. |
| Section 7, remark on W versus the good words | correct as written | The two semilength-3 examples check out. |
| Section 7, remark on other consecutive patterns | **wrong as written (a remark, not used in the proof)** | "It holds exactly for 132, 1342, 13452 and 213, 3124, 41235 and fails by n = 7 for all the others" is false for every consecutive pattern that itself contains 321 (321, 1432, 2431, 3214, 3241, 3421, 4132, 4213, 4231, 4312, 4321, ...): such a pattern cannot occur in a 321-avoider, the class is all of Av(321), and there the identity holds (total number of hills over Dyck words of semilength n is the Catalan number; confirmed n <= 10). Corrected text: "Among consecutive patterns of length 3, 4, 5 that themselves avoid 321, it holds exactly for ...". With that qualifier my enumeration (n <= 10) agrees: lengths 3 and 4 exactly 132, 213, 1342, 3124; length 5 exactly 13452, 41235; every other one fails at some n <= 7. |
| Section 6 | not audited | Statements about the author's scripts. |

## Things I tried in order to break it
* Windows touching the first or last block of the word, and windows straddling two primes: Lemma 4's case split is complete (block i+2 is N, so it is never the first block of a prime).
* The claim that the encoding of the consecutive pattern is exact rather than one-directional: checked window by window.
* Double counting in the two first-return decompositions: the marked-hill triple and the "first prime, then H/T primes" factorisation are unique factorisations; coefficient checks to degree 12 agree with raw counts of words, not with the recurrences.

## Machine versus reading
By machine: every numbered statement on all Dyck words of semilength <= 12 and all permutations of size <= 9; the algebra exactly (sympy). By reading: validity of each argument for all n.
