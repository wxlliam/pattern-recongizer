# Debunk report: S5-0001 (claim tag `trinomial`)

(Saved by the coordinator from the debunker's hand-back message; the debunker's own file write was blocked by the harness.)

## Restatement

`T_n(b,c) = [t^n](t^2+bt+c)^n`, `S_p(b,c) = sum_{n=0}^{p-1} T_n(b,c)`. Take a triangle with angles `theta1, theta2, g = pi-theta1-theta2`, all rational multiples of `pi`, and sides `1, sqrt u, sqrt v`: `u = sin^2(theta2)/sin^2(g)`, `v = sin^2(theta1)/sin^2(g)`, `b = u+v`, `c = uv`, `D = (b-1)^2-4c`. Claim: for every prime `p >= 5` with `b` p-integral and `c, D` p-adic units (for irrational `u, v`: for every embedding of `Q(u,v)` into `Q_p`), `S_p(b,c) == (D|p) (mod p^2)`. Exactly 12 rational pairs `(b,c)` arise.

## Attack 1: counterexample

None found. Own code (`own_check.py`) uses the three-term recurrence mod p², cross-checked against exact rational arithmetic for p <= 13.

- **Rational instances:** all 12, every admissible prime `5 <= p < 6100` (793 primes each), 0 failures. `(4,3)`, `(7,12)`, `(1,1/8)`, `(1,3/16)` continued to `p < 10500` (489 more primes each), 0 failures.
- **Irrational instances at split primes** `6000 < p < 14000` (`edges.py`): N = 5, 7, 8, 9, 11, 13, 17, with 59 to 211 primes each, 0 failures.
- **Non-split primes** (`cyclo_check.py`): 22 triangles with angle denominators 5 to 30, computed in `Z[zeta_2N]/p^2` for every prime `3 <= p < 230` not dividing `2N`. 1056 (triangle, prime) pairs, 0 failures of the stronger statement `S_p = Frob(s)/s`, with `s = sqrt D`.
- **Edges:** `p = 5, 7` hold everywhere. `p = 3` holds when nothing ramifies and fails for `(1,1/16)`, where `Q_3(u)` is ramified, so the bound `p >= 5` is needed.
- **Control:** perturbing `u` to `u+p` breaks the congruence at 70 of 70 primes, so the test can fail.
- **Siblings:** 11 pairs with `(b-1)^2 = kc`, k = 0..3, but not on the law (e.g. `(3,4)`, `(1,1)`, `(1,1/2)`) all fail at `p = 5`.
- **Converse scan:** all 33292 rational `(b,c)` of height <= 12, primes 5..400. Survivors are exactly the 10 listed pairs of that height plus `(0,1/8)`.
- **Hunter's check:** `check_S5-0001.py 3000 1` reproduces, with the 12 pairs plus `(0,1/16), (0,1/8), (0,3/16)` at `b = 0`. The hunter's code was run, not read.

## Attack 2: short proof

Succeeded; full text in `proof.md`.

**Theorem A** (12 lines, binomial theorem only). For every odd prime `p`, as polynomials in `u, v`,

    S_p(u+v, uv) == U_p(v-u-1, u) + U_p(u-v-1, v) - U_p(u+v-1, uv)   (mod p^2),

where `U_n(A,B)` is the Lucas sequence `U_0=0, U_1=1, U_{n+1} = A U_n - B U_{n-1}`.

- Proof sketch: `S_p = CT[(L^p-1)/(L-1)]` with `L = (t+u)(t+v)/t`. Expand `1/(L-1)` in `1/t`; its coefficients are `±U_n(b-1,c)`. Mod p² only the coefficients `C(p,n)(u^(p-n)+v^(p-n))` of `L^p` survive, and the resulting sum is an exact binomial identity.
- Numerical checks (`three_lucas_check.py`): exhaustive for all `u, v mod p^2` with `p <= 13`; random for `p < 1500`; exact integers for `|u|,|v| <= 6`, `p <= 23`. It also agrees with Sun's Lucas-quotient theorem at `u = v = 1/m` in 2839 cases.

**Theorem B** (8 lines, Frobenius on an unramified ring). Let `a` be a root of `X^2-(b-1)X+c`. The three quadratics have roots `a-u`, `a-v`, `a` (and conjugates), with `(a-u)^2/u = e^{-2i theta1}`, `(a-v)^2/v = e^{-2i theta2}`, `a^2/(uv) = e^{2ig}`.

- When these are roots of unity, `y^p = h * Frob(y)` with `h = h_u, h_v, h_u h_v` respectively, and `h == 1 (mod p)`.
- So the three Lucas numbers are `(D|p)` times `h_u, h_v, h_u h_v`, and `S_p == (D|p)(1 - (h_u-1)(h_v-1)) == (D|p) (mod p^2)`.
- This covers every prime the claim speaks about, including rational `(b,c)` with `u, v` outside `Q_p`: for the 12 pairs `b^2-4c` is a unit for all `p >= 5`.

**The 12 rational pairs.** Niven's theorem plus a finite enumeration (`niven_enum.py`). `4 sin^2 g` is rational and `cos 2theta_j` has degree <= 2, so all angles are multiples of `pi/120`; enumerating that grid gives exactly the 12 listed pairs.

**The hunter's suspicion is half right.** The mechanism is Lucas numbers whose root ratios are roots of unity, but not a single term `U_{p-(D|p)}(b-1,c)`. That term vanishes for `(3,4)`, which fails at `p = 5`. Three Lucas numbers are needed, one per angle.

## Attack 3: prior art

Special cases are in print; the general statement was not found.

- **Z.-W. Sun, "Congruences involving generalized central trinomial coefficients"**, Sci. China Math. 57 (2014), arXiv:1008.3887v13. Theorem 1.2(i), eq. (1.1), read in the full text: "For any integer m ≢ 0 (mod p), we have Σ_{k=0}^{p-1} T_k(b,c)/m^k ≡ (((m-b)^2-4c)/p) (mod p)". This is mod p only; a search of the rest of the text for mod p² statements found none for this sum.
- **Z.-W. Sun, "Binomial coefficients, Catalan numbers and Lucas quotients"**, arXiv:0909.5648 (abstract): `sum_{k<p} C(2k,k)/m^k == ((m^2-4m)/p) + u_{p-((m^2-4m)/p)} (mod p^2)` with `u_{n+1} = (m-2)u_n - u_{n-1}`. This is the case `u = v` and gives `(2,1), (1,1/4), (2/3,1/9)`.
- **Sun's Delannoy congruence** for `(3,2)`: recalled, not re-read. The abstract of arXiv:1009.2486 does not state it.
- **Wang and Cui, arXiv:2607.08300v2** (2026), first pages read: same constant-term technique, but Theorem 1.1 is about `sum C(2k,k) T_2k(b,c^2)/(4^k (b+2c)^2k)`, not `sum T_k(b,c)`.
- **Abstracts only:** Chen–Wang arXiv:2012.04523, Wang–Sun arXiv:1910.06850, Liu arXiv:2609.31423, Cao–Sun arXiv:1006.3069. None evaluates `sum_{k<p} T_k(b,c)` mod p².
- **OEIS snapshot:** `T_n(4,3)` = A069835, `T_n(7,12)` = A084768, `T_n(3,2)` = A001850 (partial sums A089165), `T_n(4,2)` = A080609, `T_n(4,1)` = A081671. Partial sums of the others are not present.

Queries: 31 logged, ids in `verdict.json` (17 arXiv API queries, 11 OEIS lookups, 1 web search, 2 papers read by hand). Not found: Theorem A in its three-Lucas form, the triangle formulation, and the instances `(4,3), (7,12), (5/3,4/9), (2,1/2), (4/3,1/9)`. Journal versions and Sun's conjecture lists were not searched exhaustively.

## Verdict

`TRIVIAL`. The claim is a corollary of a short elementary congruence (Theorem A) proved in `proof.md`. Theorem A generalises Sun's 2010 Lucas-quotient theorem from `u = v` to two parameters. It answers open direction 1 in `areas/congruences/REPORT.md` at the mod p² level.

## How it could still be wrong

- The proof is the debunker's own and unrefereed. Both halves are checked numerically (Theorem A exhaustively for small p, Theorem B in cyclotomic rings for 1056 cases), which guards against algebra slips.
- Theorem A may be in a paper that was not found; the verdict would then be `KNOWN` rather than `TRIVIAL`.
- The converse (no other `(b,c)` with `b != 0` works for all p) is not proved; it rests on the scans. The three `b = 0` pairs pass by a different cancellation.
- Outside the claim: if `b, c` lie in `Q_p` but `u, v` generate a ramified extension, the congruence can fail (`(1,1/16)` at `p = 3`). For `p >= 5` this never happens for the 12 rational pairs.
