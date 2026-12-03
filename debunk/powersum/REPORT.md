# Debunk report: powersum (ledger S5-0003)

(Saved by the coordinator from the debunker's hand-back message; the debunker's own file write was blocked by the harness.)

## Restatement

For integers m >= 1 and n >= 0 let S_{2m}(n) = sum_{k=0}^{n} C(n,k)^(2m). Claim: v_2(S_{2m}(n)) = s_2(n), the number of 1s in the binary expansion of n. Equivalently, S_{2m}(n) == 2^(s_2(n)) (mod 2^(s_2(n)+1)). Side claim: for odd exponents 3, 5, ..., 15 the same statement fails at n = 3.

## Attack 1: counterexample (none found)

Own code, written before reading the hunter's. The method differs from the hunter's exact integers and recurrence: each row is generated multiplicatively as (odd part mod 2^64, exponent of 2), and power sums are accumulated mod 2^64 (`a1.c`, `a1b.c`). Small cases use exact big integers (`split.py`, `odd.py`).

- **Full range:** all n <= 60000, every exponent r = 1..34. Even r: zero failures (`a1_60000_34.out`).
- **Far range:** 3126 further rows up to n = 4,000,000, even r = 2..12, zero failures (`a1b_sparse.out`). These are all n of the forms 2^a - 1, 2^a, 2^a + 1, 2^a - 2, 2^a - 2^(a/2), 2^a - 1 - 2^(a/2), plus 3000 pseudo-random n.
- **Large and awkward exponents:** r in {2, 6, 10, 12, 100, 128, 1024, 2^20 + 2, 2·3^7, random even < 2·10^6} on rows n = 2^a - 1, 2^a, 2^a + 1, 2^a - 2, 3·2^a, 2^a + 2^(a/2) for a <= 11. Zero failures.
- **Edges:** n = 0 gives sum 1, v = 0 = s_2(0). m = 0 gives n + 1, so m >= 1 is needed.
- **Stronger statement, also true** (n < 600, exact): the odd entries alone sum to 2^s · odd, and the even entries alone sum to a multiple of 2^(s+1).
- **Odd exponents:** r = 1 gives 2^n. For every odd r in 3..33 and every n <= 60000, v_2 >= s_2(n), with equality exactly when n has no two adjacent binary 1s (n & (n >> 1) = 0; 2584 such n <= 60000). So the first failure is n = 3 for every odd r >= 3, as the claim says, but the odd-exponent statement is not simply "false": it holds on 0, 1, 2, 4, 5, 8, 9, 10, 16, ... Elsewhere the excess v_2 - s_2 is irregular (r = 7, n = 38 gives excess 17).
- **Hunter's check:** `areas/congruences/check_S5-0003.py` runs and returns True. It was only run; its code was not audited.

## Attack 2: proof (found, complete, about one page)

Full text in `proof.md`; every step is checked numerically by `verify_proof.py`. Outline:

1. **Factorisation.** C(n,k) = 2^(carries) · prod_i O(n>>i) / (O(k>>i) · O((n-k)>>i)), where O(N) is the product of odd j <= N (Legendre plus Kummer).
2. **Lemma H** (by induction on the number of bits). As a function of the binary digits x_i of N, O(N)^2 = 1 + 2·P(2x_0, 2x_1, ...) with P a polynomial with 2-adic integer coefficients. Functions of this shape form a multiplicative group, are stable under x -> 1 - x, and their sum over a cube {0,1}^f is == 2^f (mod 2^(f+1)).
3. **Carry classes.** Split the row by carry sequence c. Each class is a cube of dimension f(c) on which the digits of k and n - k are constants, x, or 1 - x. So the class sum is 4^(m·#carries) · 2^(f(c)) · odd. The carry-free class gives 2^s · odd. For every other class, 2m·#carries + f(c) - s = sum over carry runs of ((2m - 1)·length + 2·zeros inside) >= 1.

Lemma H is false for O(N) itself (on two bits it is 1 + 2·x_0·x_1), which is where odd exponents break. The proof is elementary but needed a lemma the debunker did not know beforehand: short, not a one-liner.

Numerical checks, all passing: factorisation for n < 80; Lemma H on up to 14 bits; induction step for 2 <= L < 13; class sums have valuation exactly 2m·|c| + f(c) for n < 700 and m in {1, 2, 3, 5}; squared odd part lies in 1 + 2R on every carry class for n < 260.

## Attack 3: prior art (found)

N. Beluhov, "Powers of 2 in High-Dimensional Lattice Walks", arXiv:2506.12789 (v1 15 June 2025, v2 17 June 2026), Proposition 3, quoted from the v2 text:

> Let e and n be positive integers with e >= 2. Consider the sum of the e-th powers of all binomial coefficients in the n-th row of Pascal's triangle. When e is even, the exponent of 2 in this sum equals s2(n). Otherwise, when e is odd, the same exponent is at least s2(n); and equality is attained if and only if the binary expansion of n does not contain two adjacent 1s.

This is the claim exactly, and its odd case matches the debunker's numbers. The same paper says the lower bound v_2 >= s_2(n) for every exponent is "the first part of Lemma 12 in Calkin's" Factors of Sums of Powers of Binomial Coefficients (Acta Arithmetica, 1998), which "does not address the necessary and sufficient conditions for equality". Calkin's paper could not be fetched (HTTP 503 and 403), so that attribution rests on Beluhov's description. Beluhov's Proposition 4 generalises further, to generalised Domb numbers.

Queries (ids in `verdict.json`):
- OEIS snapshot, contiguous-run lookup: v_2(S_4(n)) matches A000120. No hits for S_4(n)/2^s, S_6(n)/2^s, the odd part of S_4, v_2(Franel), or v_2(Franel) - s_2.
- OEIS name search: `[Ss]um.*binomial\(n, *k\)\^4`, `2-adic valuation of.*(Franel|binomial\(n, *k\)\^)`, `binomial\(n, *k\)\^(6|8)`, `Franel`.
- OEIS entries scanned for 2-adic / valuation / A000120 / Kummer / Calkin: A005260, A005261, A069865, A000172, A000984, A000120. None of those keywords appear in A005260, A005261 or A069865; A000120 carries the Kummer fact for C(2n,n).
- arXiv API: 10 phrasings with zero hits, plus `ti:"Powers of 2 in High-Dimensional Lattice Walks"`, which finds 2506.12789v2.
- Web search: "2-adic valuation of sum of even powers of binomial coefficients ... number of ones in binary expansion": no exact hit (Pan–Sun arXiv:0909.4945 is a different sum). "Calkin Factors of sums of powers of binomial coefficients power of 2 ... A005260 ... A000120": this found Beluhov.

## Verdict

**KNOWN.** Reference: Beluhov, arXiv:2506.12789, Proposition 3 (even case), with the inequality attributed to Calkin 1998, Lemma 12. The stated novelty ("not found in 7 searches") was wrong. Had the reference not existed, the proof in `proof.md` would put the verdict between TRIVIAL and PROVED-NONTRIVIAL.

## How it could still be wrong

- The claim itself: no way seen. It is proved twice (Beluhov; `proof.md`) and tested well past the stated range.
- The KNOWN verdict: Proposition 3 was read only in the v2 text (17 June 2026). Whether v1 (June 2025) already contained it was not checked.
- The proof in `proof.md`: written and machine-checked step by step in one sitting; nobody else has read it.
- The odd-exponent "iff": numerical on the debunker's side (r <= 33, n <= 60000); a theorem only via Beluhov.
