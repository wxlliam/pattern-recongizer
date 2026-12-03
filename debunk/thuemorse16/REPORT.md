# Debunk report: thuemorse16 (ledger S5-0004)

(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)

## Restatement

Let a(n) = Σ_{k=0}^{n} (−1)^k C(n,k)² C(2k,k) for n ≥ 0 (OEIS A244973: 1, −1, −1, 17, −65, 49, 881, −5489, 12223, 42785, …), and let s₂(n) be the number of 1s in the binary expansion of n.

Claim: a(n) ≡ (−1)^{s₂(n)} (mod 16) for every n ≥ 0. Equivalently a(0) = 1, a(2n) ≡ a(n) and a(2n+1) ≡ −a(n) (mod 16).

Secondary claim: 16 cannot be replaced by 32 (a(3) = 17 ≢ 1 mod 32).

## Attack 1: counterexample — none found

All code is mine, written before reading the hunter's check.

| script | method | range | result |
|---|---|---|---|
| `a1_exact.py` | exact big integers from the definition | all n ≤ 2000 | 0 violations mod 16 |
| `a1_rec.py` | exact stepping of an order-3, degree-3 recurrence I fitted (it equals the one in the OEIS entry); every division checked exact | all n ≤ 1,100,000 | 0 violations mod 16 |
| `a1_direct.c` | the definition itself, 2-adically (odd part mod 2^64 and valuation of C(n,k), C(2k,k)), no recurrence | all n ≤ 200,000 | 0 violations; equal to the recurrence values mod 64 for every n |
| `a1_direct.c` | same | 240 structured n (2^j, 2^j±1, 2^j±2, (2^j−1)/3, …) up to 1.5·2^24 | 0 violations |
| `a1_direct.c` | same | 1500 random n < 1.1·10⁶ | 0 violations; all equal to the recurrence mod 64 |
| `a1_direct.c` | same | 200 random n in [10⁶, 10⁷]; 12 random n in [10⁸, 4·10⁹] | 0 violations |
| `a2_automaton.py`, `verify_proof.py` | constant-term automaton (Attack 2) | all n | proves the claim |

The stated range was n ≤ 100,000. I covered 11 times that exhaustively with a different recurrence from the hunter's, twice that with no recurrence at all, and all n by the proof.

On the recurrence: the hunter's check steps an order-4, degree-2 recurrence. Its docstring and the task note say "order 2", but I found no order-2 recurrence of degree ≤ 3; the minimal one I found is order 3, as in the OEIS entry.

Edges: n = 0 (a = 1) and n = 1 (a = −1) hold. Sharpness: a(3) = 17, so the law fails mod 32; it fails mod 32 for 549,516 of the n ≤ 1,100,000 (about half).

Siblings (`a1_siblings.py`, n ≤ 300). "Level" is the largest k with u(n) ≡ u(1)^{s₂(n)} mod 2^k.

- **g_n(x) = Σ C(n,k)² C(2k,k) x^k at odd x:** level = min(4, v₂(x+1)+1). x = −1, 7, 15, −17, 31 give 4; x = 3, −5 give 3; x = 1 (A002893), −3, 5, −7 give 2. This is explained: g_n(x) ≡ g_n(−1) mod 2^{v₂(x+1)+1} trivially, so x = −1 is the only real case. The unsigned sequence A002893 satisfies the law only mod 4.
- **Level 2 for every odd x:** follows from a three-line Kummer/Lucas argument (proof.md, Remark 1). Levels 3 and 4 are not explained by it.
- **Changed shape:**
  - Σ(−1)^k C(n,k)³C(2k,k): 3
  - Σ(−1)^k C(n,k)⁴C(2k,k): 3
  - Σ(−1)^k C(n,k)²C(2k,k)²: 3
  - Σ C(n,k)²C(2k,k)² (u(1) = 5): 4
  - Σ(−1)^k C(n,k)C(2k,k): 2
  - C(3k,k) or Catalan in place of C(2k,k): 0
- **Apéry-like sequences:**
  - Franel A000172: 2
  - A002893: 2
  - A005258: 1
  - Apéry A005259: 2
  - Domb A002895: 3
  - A081085: 4 and A005260: 4 (both have even u(1), so these are 2-divisibility statements)
  - central Delannoy: 1
  - A006077: 1
  - A093388: 2
  - Almkvist–Zudilin: 1
- **The two halves for A244973 differ:** a(2n) ≡ a(n) holds mod 32 (not 64); a(2n+1) ≡ −a(n) holds mod 16 only.

So the law does not hold "for everything". 2-adic lifts of Lucas' congruence to mod 4 or 8 are common in this family; mod 16 is the top value seen and belongs to this sequence and its trivial relatives x ≡ 7 mod 8. I found no general theorem that predicts the exponent 4.

## Attack 2: proof — found (finite machine computation by a standard method)

Full text is in `proof.md`. Outline:

1. a(n) = CT[Pⁿ] with P = (1+x+y)(1−1/x−1/y) = −1 + x + y − 1/x − 1/y − x/y − y/x. Proved: the coefficients of (1+x+y)ⁿ and (1−1/x−1/y)ⁿ are trinomial coefficients with sign (−1)^{i+j}, M(i,j) = C(n,k)C(k,i), then Vandermonde.
2. R = P⁸ satisfies R(x,y)² ≡ R(x²,y²) (mod 16). Proved: F² ≡ F(x²,y²) mod 2, and A ≡ B mod 2^j implies A² ≡ B² mod 2^{j+1}.
3. Hence for b_Q(m) = CT[R^m Q] mod 16: b_Q(2m+r) = b_{Λ(R^r Q)}(m), where Λ keeps monomials with even exponents and halves them. All Q that occur are supported in the hexagon |i|,|j|,|i+j| ≤ 7, a finite set mod 16.
4. With T_0 = Λ, T_1 = −Λ(R·) and q_s = (−1)^{s₂(s)} P^s (s = 0..7), for n = 8m+s with m = Σ r_i 2^i: (−1)^{s₂(n)} a(n) ≡ CT[T_{r_L}⋯T_{r_0} q_s]. So the claim is equivalent to: every element of the orbit of {q_s} under T_0, T_1 has constant term 1 mod 16.
5. Computation: the orbit has 33 elements, all with constant term 1. ∎

The computation was checked by two implementations sharing no code:
- `a2_automaton.py`: numpy arrays mod 16.
- `verify_proof.py`: exact integers in dicts; recomputes the orbit (same 33 states) and re-verifies the certificate `automaton_mod16.json`.

A module-closure variant also passes: an invariant Z/16-submodule with 24 pivot rows on which CT[Q] − c vanishes.

Length: about one page of set-up (four lemmas of a few lines each) and 66 polynomial products, under one second of computation. It is elementary but not a hand proof. I have a hand proof only modulo 4: v₂(C(2k,k)) = s₂(k), so only k = 2^j contribute, giving a(n) ≡ 1 + 2s₂(n). A hand proof modulo 16 by 2-adic analysis of the terms with s₂(k) ≤ 3 looks possible but long; I did not write one.

Bonus, same method with R = P¹⁶ (`a2_automaton.py --mod32`; 173 states, minimal automaton 8 states, product-automaton check). For all n:

(−1)^{s₂(n)} a(n) ≡ 1 + 16·[c(n) odd] (mod 32), where c(n) = #{i : n_i = 1, n_{i+1} ≠ n_{i+2}} (binary factors 011 and 101, leading zeros allowed).

So 16 is sharp for the Thue–Morse law, a(2n) ≡ a(n) (mod 32) for all n, and a(2n+1) ≡ −a(n) (mod 32) exactly when n mod 4 ∈ {0, 3}.

## Attack 3: prior art — statement not found; method and analogous theorems are in print

**OEIS (logged):**
- A244973 read in full: Sun's statements for primes p > 5, the order-3 recurrence, and Sun's and Bala's alternative sums. One of these is a(n) = Σ_{i+j+k=n} (−1)^{i+j} multinomial(n;i,j,k)² (Bala, Aug 2026), which is my step 1. Nothing 2-adic, no Thue–Morse.
- Local snapshot lookup of the terms: only A244973.
- Keyword searches with 0 relevant hits: `"Thue-Morse" "mod 16"`, `A244973 Thue-Morse`, `"Thue-Morse" Apery congruence`, `Sum (-1)^k binomial(n,k)^2 binomial(2k,k) mod 16`, `"mod 16" "binary weight" binomial sum congruence Apery`.
- A010060 and A106400 (Thue–Morse) do not mention A244973, Apéry or mod 16. A002893 cross-references A244973 only.

**arXiv API (26 logged queries).** Examples: `"Thue-Morse" AND congruence AND binomial`, `"Apery-like" AND "modulo 16"`, `"Thue-Morse" AND "Apery"`, `"Thue-Morse" AND "modulo 16"`, `"Thue-Morse" AND "constant term"`, `"Lucas congruences" AND "prime powers" AND Apery`, `"Lucas congruences" AND "constant terms"`, `"2-automatic" AND "Apery"`, `"Apery numbers" AND "modulo 16"`, `"Apery-like numbers" AND "modulo 8"`, `"automatic congruences" AND diagonals`, `"meta-automation" AND congruence`, `au:Straub AND "constant term" AND congruences`. No paper states the claim.

**Papers read (web, logged with log_external):**
- Z.-W. Sun, arXiv:1407.0967 (full text): only odd primes and mod n², n³. The closest item is Conjecture 4.1(ii), that (1/n²) Σ_{k<n} (8k²+12k+5) g_k(−1) is always odd — a different statement.
- Z.-W. Sun, arXiv:1610.03384: p > 5 only.
- Rowland–Yassawi, arXiv:1310.8635 (full text): the method ("we provide a method, based on work of Denef and Lipshitz, for computing a finite automaton for the sequence modulo" p^α). It has the same kind of result for another sequence: Theorem 3.28, "For all n≥0, A(n)≡4β(n)+1 mod 16" for the Apéry numbers (β = number of blocks in the run-length encoding of binary n). It does not treat A244973, A002893 or Franel numbers, and never mentions Thue–Morse.
- Rowland–Zeilberger, arXiv:1311.4776: the constant-term version used here (key identity Λ(P^{p^a}) ≡ P^{p^{a−1}} mod p^a); examples Catalan, Motzkin, Delannoy.
- Straub, arXiv:2205.09902 (constant-term schemes mod p^r), arXiv:2301.12248 (Gessel–Lucas congruences mod p² for the 15 sporadic sequences; A244973 is not sporadic), arXiv:2511.01174 (partial Lucas congruences mod p).
- Henningsen–Straub, arXiv:2111.08641: primes only; prime powers listed as future work.
- Malik–Straub, arXiv:1508.00297: Lucas congruences mod p. Remark 3.2 says they "in general, do not extend to prime powers". Apéry numbers periodic mod 8.
- Gorodetsky, arXiv:2102.11839 (p ≥ 3).
- Beukers–Tsai–Ye, arXiv:2408.16616 (primes).
- Rowland–Yassawi–Krattenthaler, arXiv:2005.04801 (Apéry numbers mod p², restricted digits).
- Deutsch–Sagan, arXiv:math/0407326 (Thue–Morse for Motzkin parity and C(2n,n) mod 3 only).
- Z.-H. Sun, arXiv:2608.13192 (abstract only).
- Krattenthaler–Müller, generalised Apéry numbers mod 9 (search results only).
- Chan–Cooper–Sica: not read; found only through citations.

**Web searches (7, logged):** combinations of "Thue-Morse", "modulo 16", "Apéry-like", "(-1)^{s_2(n)}", "g_n(-1)", "A244973", "constant term", "a(2n)", "a(2n+1)". Nothing states the claim.

**No general theorem.** I found no result of the form "Lucas congruences lift to mod 2^k for sequences of this shape". The literature says the opposite in general, and the siblings above confirm that the exponent varies from case to case.

## Verdict

**TRIVIAL** — in the sense of TRAPS §4 (true for a generic reason, becomes a lemma). The claim is a member of a decidable class: congruences mod p^k for constant-term / diagonal sequences are finite automaton checks. The check, written out in `proof.md`, is one page plus a 33-state computation. It is proved for all n.

Two qualifications to carry into the ledger:
- The statement itself, for this sequence, was not found in print. Novelty stays "Not found by us" for the statement; truth becomes "Proved".
- "Short" here means short for a machine. There is no hand proof beyond modulus 4, and no general theorem yields the exponent 4 without running the computation. If TRIVIAL is reserved for hand proofs, the label that fits is PROVED-NONTRIVIAL. I chose TRIVIAL because the method is routine and published results of exactly this type exist (Rowland–Yassawi Thm 3.28).

## How it could still be wrong

- **The proof rests on a computation.** Two independent implementations agree with each other, with the definition for n ≤ 3000 through the automaton, and with 1.1 million exactly computed terms. An error would have to be in the four hand lemmas; the constant-term identity was also checked numerically for n ≤ 40 and the Frobenius step by exact expansion of P¹⁶.
- **Prior art gaps.** I did not read Chan–Cooper–Sica or Cao–Matiyasevich–Sun (arXiv:1812.10351; the PDF did not parse) in full, and Sun has many conjecture lists. A remark on g_n(−1) mod 16 could exist somewhere I did not look. The paper readings came from a small model summarising fetched pages, so "not mentioned" carries that risk too.
- **The sibling survey is numerical** (n ≤ 300); its "levels" are observations, not theorems.
- **The mod-32 law is proved by one implementation only** (the numpy one), cross-checked against the recurrence data for n ≤ 1.1·10⁶.
