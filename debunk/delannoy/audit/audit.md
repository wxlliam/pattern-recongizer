# Referee report: `debunk/delannoy/proof.md`

**Verdict: SOUND-WITH-ERRATA.** I found no false mathematical step and no logical gap that affects the
four claims (a)-(d). The errata are about citation, notation and the n = 0 edge case. Several steps are
terse. Below I list each step, with what I checked and how.

Check script: `.venv/bin/python debunk/delannoy/audit/audit_check.py`, run from the repo root. It runs
65 checks in about 35 s, all pass. It uses exact arithmetic (Python ints and Fractions, FLINT, sympy).
The one exception is a 50-digit mpmath cross-check of formula (2). A previous auditor started the script.
I fixed two things in it:

- Its symbolic-(a,b,c) series check of Gauss's fraction took more than 3 minutes. I replaced it with a
  general-n proof of the contiguous relation, plus exact extraction at three parameter triples.
- Its Step-0 trig check reported FAIL, but only because sympy did not reduce odd powers of sin(u). The
  identity is true, and the check now reduces modulo S^2 + C^2 - 1.

I did not use the author's `verify_proof.py` as evidence. I read only its first 60 lines.

## Step-by-step

### Step 0. Reduction to Hankel determinants: correct (terse)

- **Trig identities and leading coefficients.**
  - The four product identities follow from 1+x = 2cos^2(theta/2), 1-x = 2sin^2(theta/2) and the
    product-to-sum formulas. I re-derived them by hand.
  - V_j = U_j - U_{j-1} and W_j = U_j + U_{j-1} (third and fourth kind Chebyshev polynomials). I checked
    the trig quotients symbolically for j < 7, and the leading coefficients 2^(j-1) and 2^j.
- **The four matrices are Gram matrices.**
  - Applying L entrywise gives D(|i-j|) + D(i+j) = 2 L(T_i T_j).
  - The other three: D(|i-j|) - D(i+j+2) = 2 L((1-x^2) U_i U_j), D(|i-j|) + D(i+j+1) = L((1+x) V_i V_j),
    and D(|i-j|) - D(i+j+1) = L((1-x) W_i W_j).
  - Checked exactly for i, j < 6.
- **The powers of 2 and the signs.** I re-derived them:
  - b: 2^n times the product of the squared leading coefficients, 2^((n-1)(n-2)).
  - a: 1-x = -xi gives (-1)^n.
  - d: 1-x^2 = -xi(xi+2) gives (-1)^n, times 2^n 2^(n(n-1)).
- **The four formulas `det = c_n H_n(.)`** were checked against direct integer determinants for n <= 50.
- **Erratum E2 (notation).** The determinant letters clash with the polynomial letters, and the pairing
  is crossed:
  - determinant "U_n" is family (a) and comes from the polynomials W_j;
  - "V_n" is family (b), from T_j;
  - "W_n" is family (c), from V_j;
  - "X_n" is family (d), from U_j.

  The proof never says which letter belongs to which family. The reader has to infer it from the
  functionals. Fix: state the mapping (a)->U_n, (b)->V_n, (c)->W_n, (d)->X_n and rename either the
  polynomials or the determinants.
- **Erratum E4.** xi is used in the Notation paragraph (line 9) before it is defined (line 22).

### Step 1. The functional L: correct (terse)

- **Generating function.** I re-derived (1-xt)/(1-2xt+t^2) = 1/2 + (1-t^2)/(4t(s-x)) and the
  three-square-root form by hand. With s-1, s+1 and s-3 as stated, the sum is
  4t/((1-t^2)sqrt) - 2t/(1-t^2), which matches. Applying L termwise is legitimate because
  2t/(1-2xt+t^2) is a power series in t with polynomial coefficients.
- **Moments.** The arcsine decomposition gives L(xi^k) directly:
  - arcsine[-2,2] in xi gives C(k,k/2) for even k;
  - arcsine[0,2] minus arcsine[-2,0] gives 2 C(2k,k)/2^k for odd k.

  The proof only says "equivalently". I re-derived it and checked it exactly for k <= 150 from
  L(T_k) = D(k). I also checked the series of F in 1/sigma against these moments to order 41.
- **Erratum E3 (notation).** The letter s is used for (t+1/t)/2 (line 29) and again for sin(phi/2) (line
  44).
- **Parametrisation.** sigma = 1/(sc), the three square roots, F = sc(1+2s)/(c^2-s^2) and the closed
  form (1) for G_nu were all verified symbolically modulo c^2+s^2 = 1. G_nu = sigma(sigma+2)F - (sigma+4)
  was re-derived by hand from L(1) = 1, L(xi) = 2.
- **Terse point T1 (analytic to formal).** Line 42 says all identities are identities of power series
  in 1/sigma. The proof establishes them on the real interval sigma > 2, which is phi in (0, pi/2). The
  missing sentence:
  - all functions involved are analytic in |sigma| > 2 (for the 2F1s, |z| = 4/|sigma|^2 < 1), with
    principal branches that agree with the phi-formulas on sigma > 2;
  - so equality on that interval gives equality of Laurent expansions at infinity.

  This is standard and fills the gap completely.
- **Line 41.** The aside "for other x0 the determinants do not factor" is empirical and outside the
  proof. It is not used.

### Step 2. The J-fraction of nu, giving claim (d): correct

- **Gauss's continued fraction. Re-derived, not only quoted.**
  - The contiguous relation is F(a,b;c) - F(a,b+1;c+1) = -[a(c-b)/(c(c+1))] z F(a+1,b+1;c+2). I proved
    it coefficientwise by hand, and the script confirms it for symbolic a, b, c and general n (gammasimp).
  - Dividing by F(a,b+1;c+1) gives 1/R(a,b,c) = 1 - g_1 z R(b+1,a,c+1). The symmetry of 2F1 in its
    numerator parameters is used here.
  - The parameter shifts satisfy g_1(b+1,a,c+1) = g_2(a,b,c) and g_{k+2}(a,b,c) = g_k(a+1,b+1,c+2),
    checked symbolically.
  - Each tail is a power series with constant term 1, so the k-th approximant agrees with R to O(z^k).
    This is the formal-series statement the proof needs. It requires c+n != 0, which holds since
    c = 1/2.
  - The proof's g_k formulas match this, and they match the classical statement (Wall, *Analytic Theory
    of Continued Fractions*, ch. XVIII).
  - Extra checks: exact S-fraction extraction from the series ratio agrees with g_k for k <= 30 at three
    unrelated rational (a,b,c), and for k <= 60 at (1/8,-1/8,1/2).
- **4 g_k = b_k.** Proved symbolically for both parities. Also b_1, b_2, b_3 = 5/12, 77/60, 117/140.
- **DLMF closed forms. Re-derived, not only quoted.**
  - Both sides of F(-a,a;1/2;sin^2 z) = cos 2az and F(a,1-a;3/2;sin^2 z) = sin((2a-1)z)/((2a-1)sin z) are
    even analytic functions of z, so they are analytic in w = sin^2 z near 0.
  - Both satisfy the hypergeometric ODE in w; checked symbolically for symbolic a.
  - Both equal 1 at w = 0.
  - The local exponents at w = 0 are 0 and 1-C = 1/2 or -1/2. These are not integers, so the analytic
    solution with value 1 is unique.
  - The series in w were also compared symbolically to order w^8.
- **Erratum E1 (citation).** The proof cites F(a,1-a;3/2;sin^2 z) as DLMF 15.4.16. As far as I recall,
  that formula is DLMF 15.4.15, and 15.4.16 is F(a,2-a;3/2;sin^2 z). I could not confirm this offline;
  the author says they cited from memory. The formula as written is correct, so this does not affect
  soundness.
- **Formula (2).** Checked three ways:
  - sin(3u)/cos(u) = s(1+2c)/(1+c), symbolic;
  - the trig form expanded in 1/sigma equals the exact 2F1-ratio series to sigma^-21;
  - 50-digit evaluation of the continued fraction (backward recursion, depth 4000), the closed form and
    mpmath's 2F1 ratio at sigma = 2.5, 3, 5, 11, which agree to about 1e-51.
- **G_nu = 6T/(1-3T/2).**
  - Re-derived: 6T/(1-3T/2) = 4s(1+2c)/(1+c-s-2sc). Cross-multiplying gives exactly the stated identity.
  - Both sides reduce to the quoted normal form 2sc^2+4sc^3-2c-4c^2+2c^3+4c^4, checked symbolically.
  - Cross-multiplying needs the denominators to be nonzero. They vanish at most at isolated points, and
    the identity extends by continuity, as in T1.
- **J-fraction to Hankel determinants.** The step from the J-fraction to orthogonal polynomials and
  H_n = h_0...h_{n-1} is the classical theorem in Krattenthaler, *Advanced determinant calculus*
  (1999), Thm. 29; also Flajolet 1980 and Viennot. Its hypotheses hold: all b_k != 0, since the
  numerators are odd.
- **Independent check.** The Chebyshev algorithm on 140 exact moments of nu gives a_0 = 3/2, a_k = 0 and
  b_k as stated for k < 70, with h_0 = 6.
- **Claim (d).** I re-derived the signs and powers of 2 and 4 b_{n+1} = (4n+e)(4n+e+4)/((2n+1)(2n+3)) by
  hand. The script checks this for n < 200, and claim (d) against direct determinants for n <= 50.

### Step 3. mu = (xi+2)L, giving claim (c): correct

- **The Gram matrix.** Each entry was re-derived from the three-term recurrence of q_k. The
  off-diagonal entry is nu(q_{j+1} q_{j+1}) = h_{j+1}, so h_{max(j,k)} is right.
  - The basis is monic of degrees 0..n-1, so the Gram determinant equals H_n(mu) (unitriangular change
    of basis; implicit, point T3).
  - Checked exactly at size 16.
- **The recursion and its solution.** Δ_2 = 0 and Δ_{k+1} = -h_{k-1}^2 Δ_{k-1}. I checked the solution
  against direct Hankel determinants for n <= 50.
- **S_m, S_0, S_1 and the ratio.** The exponent of 2 in the ratio is
  (m+2)(2m+5) + m(2m+1) - 2(m+1)(2m+3) = 4, and 16 b_{2m+2} b_{2m+3} expands to the claimed ratio. Both
  re-derived by hand; the script checks the ratio for m <= 30.
- **Erratum E5.** "H_n(mu) = 0 for n even" is false for n = 0 under the stated convention H_0 = 1.
  Likewise, the remark "det[D(|i-j|)]_N vanishes iff 4 | N" fails at N = 0. Fix: "n even, n >= 2" and
  "N >= 1". The claims themselves concern n >= 1, so they are unaffected.

### Step 4. kappa = xi L, giving claim (a): correct

- **Gram matrix.** The diagonal (2, 21, 2h_1, ...), off-diagonal (6, h_1, ...), Δ_1 = 2 and Δ_2 = 6 were
  re-derived and checked exactly at size 16.
- **theta identities.** b_k = theta_{k+1}(2-theta_k) holds for both parities without case split. I
  proved it, and theta_k(2-theta_k) = 1 - 1/(4k-2)^2, symbolically.
- **Induction rho_k = h_k/theta_{k+1}.** Re-done by hand. It needs rho_{k-1} != 0, which holds since
  h_k != 0 and theta_k != 0. Checked exactly for k < 119.
- **Ratio of 4^(1-k) C(4k,2k)/C(2k,k).** Equal to (4k-3)(4k-1)/(4k-2)^2, re-derived by hand and checked
  with sympy.
- **Exponent of 2.** n(n-1) + 1 - (n-1)(n-2) = 2n-1, re-derived. Claim (a) holds against direct
  determinants for n <= 50.

### Step 5. L itself, giving claim (b): correct

- **Christoffel relations.**
  - (xi+2)q_k = p_{k+1} + c_k p_k with c_k = h_k/h'_k.
  - p_k = q_k + d_k q_{k-1} with d_k = h'_k/h_{k-1}.
  - The resulting recurrence for xi p_k.

  All re-derived from the orthogonality relations nu(q p_j) = kappa((xi+2) q p_j), and checked as
  polynomial identities for k < 16.
- **Values of c_k and d_k.** c_0 = 3, c_k = theta_{k+1}, d_1 = 1/2, d_k = 2 - theta_k. Checked.
- **a'_k and b'_k.** Re-derived, and checked against the Chebyshev algorithm on 140 exact moments of
  kappa for k < 70.
- **Gram matrix of L.** In the basis {1, xi p_k}, re-derived and checked at size 16.
- **Identities used in the induction.**
  - a'_{k-1} - c'_{k-1} = eps_k(4k-3)/(4k-2), valid for k >= 2, which is where it is used. I checked it
    by hand: -8k^2 + 18k - 9 = -(4k-3)(2k-3).
  - c'_k eps_k (4k-3)/(4k-2) = b'_k.
  - rho'_n/rho'_{n-1} = -(4n-3)(4n-5)/((4n-2)(4n-6)).

  All symbolic for both parities; the induction was checked exactly for k < 109.
- **V_{n+1}/V_n = 2^(2n-1) rho'_n.** The exponent is (n+1) - n + n(n-1) - (n-1)(n-2) = 2n-1.
- **Sign bookkeeping.** floor((n+1)/2) + floor((n-1)/2) is odd for every n, and the double-factorial
  ratio is (4m-3)(4m-5)/((2m-3)(2m-1)). Both re-derived by hand; claim (b) holds against direct
  determinants for n <= 50.

### Remarks: correct; the corollary is unproved in the text, so I re-derived it

- **S-fraction coefficients.** They follow from Step 5 by the classical odd-contraction relations
  a'_0 = g_1+g_2, b'_k = g_{2k}g_{2k+1} and a'_k = g_{2k+1}+g_{2k+2}, with g_1 = L(xi) = 2. I verified
  these relations symbolically by hand, and the script extracts the S-fraction coefficients exactly to
  i <= 120.
- **The Toeplitz corollary is stated without proof (point T4).** Proof:
  - For N = 2n, order the indices as n-1-i, i = 0..n-1, then n+j. The matrix becomes [[A,B],[B,A]] with
    A = D(|i-j|) and B = D(i+j+1), so the determinant is det(A+B) det(A-B) = W_n U_n.
  - For N = 2n+1, put the middle index first. An orthogonal change of basis on the two halves gives
    [[D0, √2 r],[√2 r, A+B']] ⊕ (A-B'), with B' = D(i+j+2) and r_j = D(j+1).
  - The first block has determinant V_{n+1}/2 and the second is X_n.

  The script checks the corollary for N <= 40.

## Which classical results were re-derived and which were only checked numerically

| Result | Status | Numeric or exact check range |
|---|---|---|
| Chebyshev product / Gram identities (Basor-Ehrhardt type reduction), Step 0 | re-derived by hand | exact, n <= 50 (determinants), entries i,j < 6 |
| Arcsine moments of L, Step 1 | re-derived | exact, k <= 150 |
| Gauss's continued fraction for F(a,b+1;c+1)/F(a,b;c) (as formal power series) | re-derived from the contiguous relation | contiguous relation symbolic in a,b,c,n; S-fraction exact k <= 30 at 3 triples, k <= 60 at (1/8,-1/8,1/2) |
| DLMF F(-a,a;1/2;sin^2 z) = cos 2az ("15.4.12") | re-derived (ODE + uniqueness of the analytic solution) | symbolic series to w^8 |
| DLMF F(a,1-a;3/2;sin^2 z) = sin((2a-1)z)/((2a-1)sin z) (cited as "15.4.16", probably 15.4.15) | re-derived (ODE + uniqueness) | symbolic series to w^8; 50-digit mpmath check of the resulting ratio |
| J-fraction to Hankel determinant = product of norms | quoted (Krattenthaler, Adv. Det. Calc., Thm 29); hypotheses checked | exact Hankel determinants n <= 50; Chebyshev algorithm on 140 moments |
| Christoffel relations, bordered tridiagonal determinants | re-derived (elementary) | exact as listed above |
| S-fraction odd contraction (Remark) | relations checked by hand | exact to 120 coefficients |

## Errata summary

| id | line | kind | fix |
|---|---|---|---|
| E1 | 4, 58 | probable citation mis-numbering (DLMF 15.4.16 should probably be 15.4.15); not confirmed offline | cite by formula, or check DLMF |
| E2 | 17-25 | letter clash: determinants U,V,W,X vs polynomials U_j,V_j,W_j; family-to-letter map never stated | state (a)->U_n, (b)->V_n, (c)->W_n, (d)->X_n; rename polynomials |
| E3 | 29, 44 | s used for two different quantities | rename one |
| E4 | 9 | xi used before definition | move the definition up |
| E5 | 79, 122 | "H_n(mu) = 0 for n even" false at n = 0 (H_0 = 1); "vanishes iff 4 \| N" false at N = 0 | restrict to n >= 2, N >= 1 |

Terse but correct: T1 (analytic identity on sigma > 2 to formal series), T2 (moment formula given as
"equivalently"), T3 (Gram determinant in a monic basis equals the Hankel determinant), T4 (Toeplitz
corollary unproved in the text; proof supplied above).

No logical gap, and no false statement that bears on claims (a)-(d).
