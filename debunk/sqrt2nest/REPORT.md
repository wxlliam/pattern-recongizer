# Debunk report: sqrt2nest (ledger S4-0002)

(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)

## Restatement

Let a(1) = a(2) = a(3) = 2 and, for n >= 4, a(n) = a(a(n-3)) + a(n-1-a(n-2)). A term is defined only if both inner indices i1 = a(n-3) and i2 = n-1-a(n-2) lie in [1, n-1].

Claim: a(n) is defined for every n >= 1 and a(n) = f(n) := 2(n - floor(n/sqrt 2)), where floor(n/sqrt 2) is the largest integer k with 2k^2 <= n^2 (= isqrt(floor(n^2/2))).

Equivalently a(n)/2 = ceil(n(1 - 1/sqrt 2)) = OEIS A194920, a Sturmian (Beatty-type) sequence of slope 1 - 1/sqrt 2 whose difference word is the Pell word A171588.

First terms: 2 2 2 4 4 4 6 6 6 6 8 8 8 10 10 10 10 12 12 12 14 14 14 16 ...

## Attack 1: counterexample (none found)

All code is mine, written from the statement before looking at the hunter's file.

1. **Direct evaluation, `direct.c` (C, exact integers).** It evaluates the recurrence with a stored table and compares each term with 2(n-k), where k is maintained by the exact test 2(k+1)^2 <= n^2 in 128-bit integers. Only indices up to about 0.586n are read, so a table of a(1..0.62N) suffices. Every index is checked against [1, n-1] and against the table bound.
   - Result: n = 1..10^9, 0 mismatches, never ill-defined, largest index read 585786436 (`attack1_direct.log`). This is 100 times the stated range.
2. **Different method, `identity.go` (Go, O(1) memory).** By strong induction, the claim up to N is equivalent to "1 <= f(n-3) <= n-1, 1 <= n-1-f(n-2) <= n-1 and f(n) = f(f(n-3)) + f(n-1-f(n-2)) for 4 <= n <= N". The program checks exactly that, tracking each floor(m/sqrt 2) by the invariant 0 <= m^2 - 2k^2 < 4k+2 under unit moves of m, cross-checked against math/big square roots at sampled points.
   - Result: 4 <= n <= 3*10^10, 0 failures (`attack1_identity.log`).
3. **Hunter's check.** `areas/recurrences/check_S4-0002.py 1000000` was run afterwards: ALL OK, same first 40 terms as mine.
4. **Edges and siblings** (`sib.c`, `sib_analyze.py`, outputs `sib_*.out`, `sib_*.analysis`). I scanned about 15,400 (recurrence, seed) pairs for a(n) = a(a(n-s)) + a(n-t-a(n-u)), with the strict convention that any index outside [1, n-1] kills the sequence.
   - Scan A: s,u <= 6, t <= 5, constant seeds k^L with k <= 6 and four seed lengths, to 10^6.
   - Scan B: every seed with entries 1..4 and length 3..5 for the claim's own (3,1,2), and every seed with entries 1..3 and length <= 4 for all s,u <= 4, t <= 3, to 4*10^5.
   - Scan C: s or u in 7..9, to 3*10^5.
   - Survivors with bounded deviation from a line were regenerated and tested for being exactly c*floor(n*alpha + beta) for n >= 100.

   What the scan shows:
   - **The claim's nearest neighbours fail.** For (3,1,2), seeds (1,1,1), (2,2,2,2) and (2,2,2,2,2) survive but are not Beatty (deviation from linear in the thousands by 10^6). Seeds (3,3,3), (4,4,4), (5,5,5), (6,6,6) die at n = 4.
   - **Changing the lags with seed 2s also fails.** (3,1,1) dies at n = 5, (3,2,2) at n = 4, (3,0,2) at n = 23. (2,1,2) gives the trivial 2,2,2,4,4,6,6,8,8,... (3,1,3) and (4,1,2) with seed (2,2,2,2) are irregular. So the claim does not hold for a reason that makes it hold for everything.
   - **Irrational-slope exact Beatty solutions in the whole scan are golden-ratio or this one.** There are 22 golden hits (with repeats across scans). Examples: (2,1,1) and (2,1,2) with seed (1,1), which is Cloitre's R_2 and OEIS A189663; (3,0,1) with seed (1,1,1); (2,1,2) with seed (1,2), slope 1/phi. Sqrt 2 occurs only for the claim, plus the same sequence started from a longer piece of itself, seeds (2,2,2,4) and (2,2,2,4,4).
   - **The other survivors** have rational slope or are bounded but not Beatty (cubic and quartic slopes of Cloitre's R_m type, and "dilations").
   - **Two derived sqrt 2 siblings, both explained.** (i) The dilation A(n) = k*a(ceil(n/k)) solves the recurrence with (s,t,u) = (3k, k, 2k) and seed (2k)^(3k); this is one line of algebra and was seen for k = 2. (ii) The same recurrence with seed (1,2,1) gives c(n) = n + 2 - a(n+1) = 2 floor((n+1)/sqrt 2) - n, checked to 10^6 and not proved; c(n-3) is the claim's second inner index.

   So sqrt 2 is a sporadic member of a small set of Beatty-type solutions (the rest golden), not an instance of a parametric family that I could identify.

## Attack 2: proof (found, short)

The full proof is in `proof.md`: about one page, elementary.

**Idea.** Put s = 1/sqrt 2, k = floor(ns), x = ns - k in (0,1). Because s^2 = 1/2, sqrt2*k = n - sqrt2*x, so every quantity in the recurrence is an integer plus a piecewise-linear function of x alone.

**Reduction.** With e3 = floor(x-3s) and e2 = floor(x-2s):
- m1 = f(n-3) = 2(n-3-k-e3) and m2 = n-1-f(n-2) = 2k+2e2+3-n;
- floor(m1 s) = 2k-n+A with A = floor((2+sqrt2)x - sqrt2(3+e3));
- floor(m2 s) = n-k+B with B = floor((2e2+3)s - (1+sqrt2)x);
- hence f(m1) + f(m2) = f(n) <=> A + B = 2e2 - 2e3 - 3.

**Case table.** With c1 = 3s-2 = frac(3s) = 0.1213... and c2 = sqrt2-1 = frac(2s) = 0.4142...:

| x | e3 | e2 | A | B | A+B = 2e2-2e3-3 |
|---|---|---|---|---|---|
| (0, c1) | -3 | -2 | 0 | -1 | -1 |
| (c1, c2) | -2 | -2 | -1 | -2 | -3 |
| [c2, s) | -2 | -1 | 0 | -1 | -1 |
| (s, 1) | -2 | -1 | 1 | -2 | -1 |

The floor values follow from the exact products (2+sqrt2)c1 = sqrt2-1, (2+sqrt2)c2 = sqrt2, (2+sqrt2)s = 1+sqrt2, (1+sqrt2)c1 = 1-s, (1+sqrt2)c2 = 1, (1+sqrt2)s = 1+s.

**Exceptional points.** The identity fails only at x = c1 and x = s, i.e. only for n = 3 and n = 1, because the fractional parts of j/sqrt 2 are pairwise distinct. Both are seeds.

**Index bounds.** 2 <= f(j) < (2-sqrt2)j + 2 gives 2 <= m1 < n-1 and 1 <= m2 <= n-3 for n >= 4 (n = 4 by hand: m2 = 1). Strong induction finishes it.

**Mechanical cross-check.** `verify_proof.py` checks the six constants exactly with sympy, and every formula, table entry and bound of the proof against exact integer arithmetic for 4 <= n <= 3*10^6 (`verify_proof.log`).

The statement is also in a decidable class: it is a first-order statement about floor(n sqrt 2), decidable in Ostrowski/Pell numeration (Schaeffer-Shallit-Zorcic, arXiv:2402.08331). I did not build that automaton; the hand proof makes it unnecessary.

## Attack 3: prior art (exact statement not found)

**Local OEIS snapshot** (`oeis_lookup.py`, 15 sequences: a, a/2, difference word, floor(n/sqrt 2), jump positions, run lengths, both inner-index sequences, n - a(n), and six siblings).
- a(n) itself has no entry.
- a(n)/2 = A194920, floor(n/sqrt 2) = A049472, difference word = A171588 (Pell word), jump positions = A083051, run lengths = A276864.
- Entries read in full: A194920, A049472, A171588, A083051, A276864, A285582, A285588, A287643, A006158, A088462, A005229.
- Entries scanned for any nested recurrence: A080754, A001951, A001952, A097508, A003151, A003152, A184922, A006337, A080764, A194921, A333348, A189663, A060144, A019446, A005206, A004641, A005374, A004001.
- None of the sqrt 2 entries carries the claim's recurrence.

**OEIS keyword searches** (10, `oeis_search_1.log`): "a(a(n-3))", "a(n-1-a(n-2))", both together, the terms 2,2,2,4,4,4,6,6,6,6,8,..., and sqrt(2)/Beatty/Mallows/Conway/Cloitre combinations. No entry is defined by a(a(n-3)) + a(n-1-a(n-2)).

**arXiv** (23 queries, `arxiv_search_1.log`, `arxiv_search_2.log`) **and web search** (7 queries): nested recurrence / meta-Fibonacci / Mallows-Conway / Hofstadter combined with Beatty, sqrt(2), Pell, silver ratio, Sturmian, quadratic irrational; author searches for Cloitre and Fox.

**Read:**
- **B. Cloitre, "On the Mallows-Conway sequence"** (https://oeis.org/A005229/a005229.pdf, 2026). Read except Section 7 on the perturbed sequence C, which I only text-searched. The nearest relative is the family R_m(n) = R_m(R_m(n-2)) + R_m(n-1-R_m(n-2)) with m initial 1s (Theorems 14, 19; slope 1/lambda_m^m, golden for m = 2). That is (s,t,u) = (2,1,2): no lag-3 variant, no seed (2,2,2), no sqrt 2. It says: "The pair (i, j) is not determined by the recurrence alone. For the family Rm the same recurrence produces every pair (m, 1), and the pair is fixed by the number of initial terms equal to 1."
- **B. Cloitre, arXiv:2604.10822** (abstract, introduction, references, text search). The equation is a(S(n)) = n with Beatty solutions floor(n/sqrt r + d); a different equation. It says: "The occurrence of a Beatty sequence as a solution of a nested recurrence is therefore not what is at issue here."
- **Celaya and Ruskey, arXiv:1307.0153, Corollary 5.** For alpha = [0; k, k, k, ...] the recurrence a(n) = n - k + 1 - (a(n-1) + ... + a(n-k+1)) - a(a(n-k)) has solution floor(alpha(n+1)); k = 2 gives slope sqrt 2 - 1 (A097508). So sqrt 2 Beatty solutions of nested recurrences are known for Hofstadter-G-type recurrences (see also OEIS A088462). This is not the Conway-type recurrence of the claim.
- **Abstracts, introductions and text search only:** Isgur and Rahman arXiv:1407.0425 (same lag in both inner terms, so the claim is outside their family), Fox arXiv:2203.09340, Cloitre arXiv:2610.29631, 2506.18103, 2506.00093, Cloitre-Ma-Zhang arXiv:2611.15815, Sobolewski-Ulas arXiv:2204.04011. None has it.

**Not read** (could not be opened, or only bibliographic data retrieved):
- Cloitre and Levallois-Perret, "A Relative of the Mallows Conway Sequence" (ResearchGate, HTTP 403; by its OEIS placement it concerns the cubic R_3).
- Isgur-Kim-Milcak-Tanny, "'Golomb-like' nested recursions with Beatty function solutions" (2013, aggregator abstract only).
- Kimberling-Stolarsky (AMM 2016).
- Alkan-Aybar (Springer 2020).
- Ruskey, "Fibonacci meets Hofstadter"; Golomb, "Discrete chaos"; Allouche-Shallit. These three concern Hofstadter Q/V-type recurrences without an a(a(.)) term.
- Balamohan-Kuznetsov-Tanny: not searched for or opened in this session.
- Fox's three other papers named in the brief: they appeared in the author search but I did not open them.

All 95 queries are in `ledger/queries.jsonl` under candidate S4-0002; ids are in `verdict.json`.

## Verdict

**TRIVIAL.** The claim is true for all n, with a one-page elementary proof (`proof.md`); it becomes a lemma.

- The method is the standard one for Beatty-type closed forms with quadratic slope: reduce to the fractional part of n/sqrt 2 and check finitely many intervals.
- The genre "a nested recurrence whose solution is a Beatty sequence" is well known (Hofstadter G, Celaya-Ruskey, Cloitre).
- Novelty label for the exact statement: Not found by us. It is not KNOWN (no citation) and not SURVIVES (it is proved).
- A case for PROVED-NONTRIVIAL exists, because the instance is sporadic among its neighbours and I found no general theorem containing it. I chose TRIVIAL because the proof is short and routine once the closed form is guessed.

How hard I tried:
- Attack 1: 10^9 by direct evaluation and 3*10^10 by an independent method, plus about 15,400 sibling pairs.
- Attack 2: complete proof, mechanically cross-checked.
- Attack 3: 95 logged queries; Cloitre's Mallows-Conway preprint and the relevant parts of arXiv:2604.10822 and Celaya-Ruskey read; the items listed above not read.

## How it could still be wrong

- **The proof is by hand.** Its formulas and table were machine-checked for n <= 3*10^6, its endpoint algebra with sympy, and the theorem numerically to 3*10^10. An error would have to be in the logical glue (the induction, and the claim that x avoids c1 and s for n >= 4), which is two lines.
- **Prior art.** The exact statement could be in one of the items I could not read, most plausibly Cloitre and Levallois-Perret (ResearchGate) or Alkan-Aybar. That would change the label to KNOWN, not the truth.
- **TRIVIAL versus PROVED-NONTRIVIAL** is a judgement about surprise, not about correctness.
- **The sibling classification** (which slopes are quadratic, which sequences are exactly Beatty) used a floating-point fit on at most 2*10^5 terms and is exploratory only. "The only sqrt 2 Beatty solution" is a statement about the scanned box, not a theorem.
- **The companion statement** for seed (1,2,1) is tested to 10^6 only.

---

`verdict.json` holds: ledger_ids ["S4-0002"], verdict "TRIVIAL", tested_to (proof for all n; 10^9 direct; 3*10^10 identity), the 95 query ids, reference (no prior statement found; proof.md; nearest literature Cloitre's Mallows-Conway preprint, Celaya-Ruskey arXiv:1307.0153 Cor. 5, Schaeffer-Shallit-Zorcic arXiv:2402.08331), and a two-sentence summary.
