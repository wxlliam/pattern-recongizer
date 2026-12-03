# Debunk report: Delannoy Toeplitz ± Hankel determinants

(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)

## Restatement

D(n) = sum_k C(n,k) C(n+k,k) = P_n(3) (Legendre). For n x n matrices indexed 0..n-1:

- **(a)** U_n = det[D(|i-j|) - D(i+j+1)] = (-1)^n 2^(2n-1) prod_{k=1}^{n-1} C(4k,2k)/C(2k,k).
- **(b)** V_n = det[D(|i-j|) + D(i+j)] = (-1)^floor(n/2) · 2 · prod_{m=1}^{n-1} 4(4m-3)!!/((2m-3)!!(2m-1)!!), with (-1)!! = 1.
- **(c)** W_n = det[D(|i-j|) + D(i+j+1)] = 0 for n even, and (-1)^m S_m^2 for n = 2m+1, with S_0 = 2, S_1 = 40, S_{m+2}S_m/S_{m+1}^2 = (8m+7)(8m+9)(8m+11)(8m+13)/((4m+3)(4m+5)^2(4m+7)).
- **(d)** X_n = det[D(|i-j|) - D(i+j+2)], X_1 = -12, X_2 = 240, X_{n+2}X_n/X_{n+1}^2 = (4n+e)(4n+e+4)/((2n+1)(2n+3)), e = 3 for n odd, 1 for n even.

## Attack 1: counterexample

None found.

- **Own code** (`attack1.py`, written from the statement before reading anything of the hunter's): D by the three-term recurrence, cross-checked against the binomial sum.
- **Exact range:** FLINT integer determinants for every n from 1 to 140, all four families, no mismatch.
- **Different method beyond the stated range:** determinants modulo three primes (2^61-1, 4611686018427387847, 10^9+7) against the formulas reduced mod p, for 140 < n <= 300, no mismatch.
- **Aborted run:** a first attempt at exact n <= 200 was too slow and I killed it; it produced no result.
- **Hunter's check:** `check_S2-0004.py 60` passes (run after my own numbers).
- **Second route:** `verify_proof.py` recomputes all four as Hankel determinants of a moment functional (n <= 40) and from closed-form three-term-recurrence coefficients (n <= 60).
- **Siblings** (`legendre_family.py`): with D(k) replaced by P_k(x), x symbolic, none of the four is a product for n <= 5. For example V_3 = -(x^2-1)^2 (3x^2-7)/8, and W_n has a factor (x-3) only for n even. So the claim does not hold for a reason that makes it hold for everything.
- **Why x = 3 is special:** the functional is arcsine[1,x] + arcsine[-1,x] - arcsine[-1,1], and x = 3 makes the endpoints -1, 1, x symmetric about 1. The values x = 0 and x^2 = -3 also give smooth numbers in the small cases I looked at.

## Attack 2: proof

Succeeded. The full proof is in `proof.md`; every step is machine-checked by `verify_proof.py` (all pass).

1. **Reduction to Hankel determinants** (standard Chebyshev Gram / Basor–Ehrhardt identity). Let L be the functional with L(T_k) = D(k), and xi = x - 1. Then:
   - V_n = 2^(n+(n-1)(n-2)) H_n(L)
   - U_n = (-1)^n 2^(n(n-1)) H_n(xi L)
   - W_n = 2^(n(n-1)) H_n((xi+2) L)
   - X_n = (-1)^n 2^(n^2) H_n(xi(xi+2) L)
2. **The functional.** From the generating function, L(1/(sigma-xi)) = 1/sqrt(sigma^2-4) + 1/sqrt(sigma(sigma-2)) - 1/sqrt(sigma(sigma+2)). Equivalently L(xi^k) = C(k,k/2) for k even and 2C(2k,k)/2^k for k odd. This is the hunter's nu sequence up to a factor 2^k.
3. **Part (d).** For nu = xi(xi+2)L, the Stieltjes function is 6/(sigma - 3/2 - b_1/(sigma - b_2/(sigma - ...))) with b_k = (4k-2+(-1)^k)(4k+2+(-1)^k)/((4k-2)(4k+2)).
   - This is Gauss's continued fraction for F(1/8,7/8;3/2;z)/F(1/8,-1/8;1/2;z) at z = 4/sigma^2.
   - By the standard closed forms F(-a,a;1/2;sin^2 z) = cos 2az and F(a,1-a;3/2;sin^2 z) = sin((2a-1)z)/((2a-1) sin z) (DLMF §15.4; I cite them as 15.4.12 and 15.4.16 from memory), that ratio equals (2/3) sin(3phi/4)/cos(phi/4) with sin phi = 2/sigma.
   - The required identity then reduces to a polynomial identity on c^2 + s^2 = 1 (c = cos(phi/2), s = sin(phi/2)), checked by hand and by sympy.
   - Hence X_n = (-1)^n 2^(n^2) h_0...h_{n-1} with h_k = 6 b_1...b_k, which is (d).
4. **Part (c).** In the basis {1, xi q_k} (q_k the orthogonal polynomials of nu), the Gram matrix of (xi+2)L is tridiagonal with diagonal (4, 9, 0, 0, ...). So Delta_2 = 0 and Delta_{k+1} = -h_{k-1}^2 Delta_{k-1}. This gives W_n = 0 for n even and W_{2m+1} = (-1)^m (2^(m(2m+1)+1) h_1 h_3 ... h_{2m-1})^2, and S_{m+2}S_m/S_{m+1}^2 = 16 b_{2m+2} b_{2m+3} is the claimed ratio.
5. **Part (a).** The same bordered-tridiagonal argument for xi L gives Delta_{k+1} = 2h_{k-1}Delta_k - h_{k-1}^2 Delta_{k-1}. It is solved by Delta_{k+1}/Delta_k = h_k/theta_{k+1}, theta_k = 1 - (-1)^k/(4k-2), using b_k = theta_{k+1}(2 - theta_k). The ratio of consecutive ratios is 1 - 1/(4k-2)^2, which is (a).
6. **Part (b).** Christoffel relations give the Jacobi coefficients of xi L: a'_k = (-1)^k 2k/(4k^2-1) for k >= 1 (a'_0 = 1), b'_k = (4k-3)(4k-1)/(4k-2)^2 for k >= 2 (b'_1 = 3/2). One more bordered tridiagonal determinant, solved with c'_k = (-1)^k (4k-1)/(4k-2), gives H_{n+1}(L)/H_n(L) with consecutive ratio -(4n-3)(4n-5)/((4n-2)(4n-6)), which is (b).

How elementary: classical special functions (Gauss's continued fraction, two textbook 2F1 closed forms) plus linear algebra and induction on explicit rational functions. No asymptotics and no computer-only step. It is not short enough to call trivial: it needs the recentring at x = 1, a Gauss fraction with parameters in eighths, and three inductive steps.

Corollary, matching the hunter's S2-0008: det[D(|i-j|)]_N vanishes exactly when 4 | N.

## Attack 3: prior art

Not found. All queries are logged under candidate S2-0004 with note "debunk delannoy"; the 39 query ids are in `verdict.json`.

- **Local OEIS snapshot, by terms:** T_N, U, V, W, X, |U|/2^n, |U|/2^(2n-1), |V|/2^(2n-1), |V|/2, S, S/2, |X|, nonzero |T_N|, the moment sequence 1, 4, 8, 40, 96, 504, ... and its odd part. The only hits are A059488 (|U|/2^n) and A059490 (|V|/2^(2n-1)).
- **OEIS entries:** I read the text the helper returned for A059488 and A059490 (each cites only Kuperberg, Th. 5), and grepped A001850 for Hankel/Toeplitz/determinant/Kuperberg: only its Hankel transform A036442 and Hankel-determinant references came up, no Toeplitz.
- **OEIS keyword searches:** "Delannoy Toeplitz", "Delannoy determinant", "Toeplitz Hankel Delannoy", "Kuperberg 2-enumeration", "Legendre Toeplitz determinant", "Toeplitz Hankel determinant alternating sign".
- **arXiv, 12 queries:**
  - Toeplitz Hankel determinant Delannoy numbers
  - Toeplitz plus Hankel determinant Legendre polynomials entries
  - determinant central Delannoy numbers Toeplitz
  - Toeplitz determinant Schroder Delannoy numbers product formula
  - Toeplitz+Hankel determinants alternating sign matrices 2-enumeration
  - Hankel determinants linear combinations Delannoy Schroder Chebyshev
  - Toeplitz Hankel determinants combinatorial sequences Catalan Motzkin Delannoy evaluation
  - domino tilings Aztec diamond symmetric Delannoy paths determinant Toeplitz
  - Hankel determinants Gauss continued fraction ratio hypergeometric interleaved central binomial coefficients even odd moments
  - Hankel determinant sequence even terms central binomial odd terms binomial(4k+2,2k+1) product formula
  - Toeplitz determinant Legendre polynomial values symmetric Toeplitz matrix P_{|j-k|}(x) determinant
  - Hankel determinants sum of arcsine measures Stieltjes continued fraction alternating sign matrices 2-enumeration product
- **Nearest arXiv hits, none stating the claim (judged from titles and abstracts):**
  - Basor–Ehrhardt math/0202078 and math/9809088: asymptotics of Toeplitz+Hankel determinants.
  - Barry–Hennessy 1101.2605: LDU of symmetric T+H matrices; abstract read, no Delannoy.
  - Cigler 1109.1449 and Cigler–Krattenthaler 2003.01676: Hankel determinants only.
  - Kamioka 1309.0268: a Toeplitz determinant of q-Narayana polynomials for Aztec diamonds, a different matrix.
  - Deift–Its–Krasovsky 0905.0443: asymptotics only.
- **Web:** two searches and two abstracts (Wang–Sun 2206.12317, Barry–Hennessy 1101.2605): nothing.

Classical-family check: the engine of the proof is Gauss's continued fraction with (a,b,c) = (1/8,-1/8,1/2). In the sense of TRAPS item 10 the result is an instance of a classical family once the reduction is seen, and it should be labelled "provable, proof attached" rather than an open observation. I found no reference that states the reduction or the evaluation, so I do not claim KNOWN.

## Verdict

**PROVED-NONTRIVIAL.**

- Not REFUTED: exact for n <= 140, modular for 140 < n <= 300, and proved for all n.
- Not TRIVIAL: the proof is multi-step and the statement fails for the neighbouring P_k(x).
- Not KNOWN: no reference found.

## How it could still be wrong

- **Quoted classical facts.** The proof uses Gauss's continued fraction and the two 2F1 closed forms without re-deriving them, and I did not open DLMF to confirm the equation numbers. Guards: the closed form agreed to 40 digits with both the continued fraction and mpmath's 2F1, and the resulting recurrence coefficients reproduce the first 120 moments of nu exactly.
- **Algebra slip in the hand derivation.** Guards: `verify_proof.py` checks the symbolic identities for both parities and compares the assembled closed forms with direct determinants for n <= 60; Attack 1 is independent of the proof.
- **Prior art under another description.** It may exist in the Toeplitz+Hankel or free-fermion literature (for example inside Kuperberg-type determinant evaluations after a change of basis). I searched for about 35 minutes, not exhaustively.
- **Unexplained link.** The proof does not explain the connection to Kuperberg's 2-enumerations beyond equality of the product formulas.
