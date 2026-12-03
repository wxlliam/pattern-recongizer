# S5-congruences: report

Strategy `S5-congruences`, ids S5-0001..S5-0045. Commands run from the repo root.

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## What was searched

- **Zoo** (`zoo.py`, 237 exact sequences, 330 terms each):
  - 198 binomial sums B(a,b,c,x)(n) = Σ_k C(n,k)^a C(n+k,k)^b C(2k,k)^c x^k, with a in 0..3 (a=4 only for b=c=0), b,c in 0..2, x in {±1, ±2, 3, 4}.
  - 21 classical sequences (Catalan, Motzkin, Riordan, Schröder, Delannoy, Fine, Bell, Genocchi, …).
  - 18 exponential-formula sequences.
- **Partition-like** (`partlike.py`): f1^a f2^b f3^c (a in −4..2, b in −3..3, c in −2..2), l-regular, l-core and multipartition functions; 209 functions.
- **Arithmetic functions** (`arith.py`): 26 functions built from φ, σ, d, rad and Pillai's gcd-sum.
- **Trinomial partial sums**: Σ_{n<p} T_n(b,c) mod p² over 806 integer pairs, 40825 rational pairs, and 16 irrational families.

| detector | raw hypotheses | hits on discovery range |
|---|---|---|
| supercongruence: a(p), a(p−1), a(2p), a(2p−1), Σ_{k<p} a(k)/m^k | 30569 | 882 |
| forbidden residues, 20 moduli | 4720 | 2786 |
| valuation / digit rules, p = 2, 3, 5 | 17526 | 918 |
| Lucas a(pn+k) ≡ a(n)a(k) mod p | 1416 | 208 sequences |
| Ramanujan type a(An+B) ≡ 0 mod M | 3993912 | 9896 |
| arithmetic-function residues | 234 | about 30 |
| trinomial partial sums | 41647 | 15 rational pairs |

Total: about 4.09 million.

**Kill stage**: exact stepping of verified P-recursive recurrences (`extend.py`, `kill_far.py`).
- Residues to n = 10^5 for 13 sequences.
- Supercongruence forms at all 428 primes 5..2999 for 13 sums (`verify_super.py`).
- Valuations to n = 30000; eta-quotients to 120000; arithmetic functions to 300000; trinomial sums to p = 6000.

**Calibration**: all five targets recovered — Wolstenholme (S5-0005), Apéry mod p³ (S5-0006), Motzkin mod 8 (S5-0018), Catalan parity (S5-0028), p(5n+4) (S5-0033).

CPU: 287 s logged through `budget()`; about 10 CPU-minutes in total including unlogged exploration (estimate). Wall clock about 50 of the 80 minutes.

## Counts by status (45 candidates)

survivor 3 · weak 6 · known 14 · lemma 12 · duplicate 1 · killed 9

## Top survivors

**S5-0001** (Tested to N / Not found by us). For a triangle with sides 1, √u, √v and rational-multiple-of-π angles, with b=u+v, c=uv: Σ_{n=0}^{p−1} T_n(b,c) ≡ ((b−1)²−4c | p) (mod p²), where T_n = [t^n](t²+bt+c)^n.
- Exactly 12 rational pairs arise. Four are known: (2,1), (1,1/4), (2/3,1/9) are Sun–Tauraso and (3,2) is Sun's Delannoy congruence. The other eight are (4,3), (7,12), (5/3,4/9), (2,1/2), (4/3,1/9), (1,1/16), (1,1/8), (1,3/16).
- A blind scan of 40596 rational pairs returns exactly these 12 among pairs with b ≠ 0.
- Tested: rational pairs to p = 6000; six quadratic-field instances to p = 3000; cubic-field instances (π/7, π/9, heptagonal triangle) to p = 6000. Controls off the law fail at p = 7..17.
- Reproduce: `.venv/bin/python areas/congruences/check_S5-0001.py 3000 1` and `.venv/bin/python areas/congruences/check_extra.py cubic 6000`.
- Caveat: the isosceles slice is an immediate corollary of the Sun–Tauraso Lucas-quotient theorem (the Lucas sequence has roots of unity as roots, so its term vanishes). (1,1/16) reduces to a Sun congruence for a truncated arcsin series. The whole law is probably the same mechanism. Both theorems were recalled, not re-read. The unified statement and the instances (4,3), (7,12), (5/3,4/9), (2,1/2), (4/3,1/9) were not found in 12 arXiv searches or the OEIS entries; Sun's conjecture lists were not searched exhaustively.

**S5-0003** (Tested to N / Not found by us). v₂(Σ_k C(n,k)^{2m}) = s₂(n) for all m ≥ 1; false for odd exponents 3..15 at n = 3.
- Tested: exponent 4 to n = 30000 with exact integers; even exponents 2..16 to n = 20000 mod 2^64.
- Reproduce: `.venv/bin/python areas/congruences/check_S5-0003.py` and `.venv/bin/python areas/congruences/check_extra.py powers 20000`.
- Prior art: the lower bound is of Delaygue type; the equality was not found in 7 searches.

**S5-0004** (Tested to N / Not found by us; provable in principle by Rowland–Yassawi). A244973(n) ≡ (−1)^{s₂(n)} (mod 16); fails mod 32 at n = 3.
- Tested to n = 10^5. Reproduce: `.venv/bin/python areas/congruences/check_S5-0004.py`.

**Weak**: S5-0012, 0019, 0020, 0021, 0022, 0029.

## Instructive kills

- **S5-0044**: "σ(d(n)) is never 5, 10, 11 mod 12" holds to n = 300000 and is false at n = 210^6 (d = 2401, σ = 2801). Brute force is worthless when the inner function stays small.
- **S5-0036**: "σ(n) is never 10 mod 12" dies at n = 31213 = 13·7^4, just past the discovery range.
- **S5-0024 / 0025**: missing residues of Apéry-like numbers mod 19 and mod 25 die at n = 381 and n = 1562. For Lucas-type sequences the residue semigroup is not closed after 330 terms.
- **S5-0023 / 0026**: Schröder mod 25 dies at n = 3879; Fine mod 27 at n = 2277.
- **S5-0002**: the first guessed rule for S5-0001 fit every integer case and was refuted by (13/7, 36/49) at p = 11.
- **Opposite behaviour**: all 9896 Ramanujan-type hits survive a 20-fold range extension (S5-0035, a decidable class via Radu / Sturm).

Most supercongruence hits are explained by the proved lemmas S5-0008, 0009, 0010, 0017, 0031, 0042 and the known families S5-0007, 0011, 0013–0015 (Coster, Beukers, Sun).

## Leads not chased

1. Lucas-quotient formula for Σ_{k<p} T_k(b,c) mod p² at general (b,c); it would settle whether S5-0001 is a corollary, and give the mod p³ term.
2. Proof of S5-0003 (Granville's refinement of Lucas mod 2^k, or Dwork congruences), and the odd-prime analogue.
3. Which Lucas sequences lift to modulus 2^4 as A244973 does (`post_far.py` has a Lucas-exponent table).
4. p^4 refinements across the Coster family; the forms a(p²) and a(3p).
5. Sun's g_n(x) theorem at x = −tan²θ for algebraic x.
6. No recurrence was found for B(0,2,2,x), B(2,2,2,x), zigzag or Bell, so those had no far kill stage.

## Engine notes

- `congr.prime_congruence` returns only the best hit and tolerates small-prime exceptions, so a hit at k = 3 can hide a failing prime (S5-0012 fails at p = 5).
- `recur.precursive` is slow on long prefixes; `extend.py` feeds it growing prefixes.
- arXiv PDFs are unreadable by the fetch tool; two were read page by page and logged with `arxiv.log_external`.
- `python -m hunter validate` stops at "paper/claims.json missing".

## Files (all in `areas/congruences/`)

- Sequences and detectors: `zoo.py`, `detect.py`, `partlike.py`, `arith.py`, `arith_witness.py`
- Kill stage: `extend.py`, `kill_far.py`, `post_far.py`, `verify_super.py`, `val_far.py`
- Trinomial law: `explore_*.py`, `scan_trinomial_rational.py`
- Survivor checks: `check_S5-0001.py`, `check_S5-0003.py`, `check_S5-0004.py`, `check_extra.py`
- Ledger and cross-area: `record.py`, `make_sequences.py`, `sequences.jsonl` (526 sequences)
- `proofs/` (11 notes), `data/` (intermediate results and logs)
