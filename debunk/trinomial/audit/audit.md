# Referee audit of `debunk/trinomial/proof.md`

Verdict: **SOUND-WITH-ERRATA**. Theorem A, Theorem B, the Corollary for the 12 rational pairs and the
Lemma (exactly 12 pairs) are correct. I found no wrong step. I found four places where the text is
imprecise or says less than it needs (errata E1 to E4 below, each with replacement text) and one case
that the Corollary's two bullets do not cover (irrational `(b,c)` in `Q_p` with `u, v` outside `Q_p`);
that case is closed here by a short ramification lemma (Lemma R), which also explains exactly why
`p >= 5` is needed.

Method. I read `proof.md` only, formed the view below, wrote my own check programs (this directory),
and only afterwards opened `niven_enum.py`, `identity_check.py`, `REPORT.md` and `verdict.json` to see
how the enumeration and the float check had been done. None of the author's scripts was run or reused.

## 1. Theorem A, line by line

| Place | Finding |
|---|---|
| Notation, `(x-y)U_n = x^n - y^n`, `U_n(-A,B) = (-1)^(n-1)U_n(A,B)` | correct |
| "three quadratics all have discriminant D" | correct (`(v-u-1)^2-4u = D`, symmetric in u, v; machine-checked) |
| Step 1, `T_n = CT L^n` | correct: `L^n = (t^2+bt+c)^n / t^n` |
| Step 1, inverse of `L-1` in `Z[u,v]((1/t))` | correct, needs more words (expansion X1) |
| Step 1, `g_n = U_n(1-b,c)` and the exact formula `S_p = sum_{n=1}^p g_n [t^n]L^p` | correct; verified as an exact identity in `Z[u,v]` for all odd p <= 31 |
| Step 2, `[t^n]L^p = sum_{i+j=p+n} C(p,i)C(p,j)u^(p-i)v^(p-j)` | correct |
| Step 2, "every other term has 1 <= i,j <= p-1, so divisible by p^2" | correct (if `i, j <= p-1` and `i+j = p+n > p` then `i, j >= n+1 >= 2`); see X2 on multinomial coefficients |
| Step 2, `g_p = U_p(b-1,c)` | correct (p odd) |
| Step 3, `A` is a domain | correct, more than is needed (X3) |
| Step 3, binomial identity `sum_{n=1}^{p-1}(-1)^(n-1)C(p,n)a^n x^(p-n) = x^p - a^p + (a-x)^p` | correct: it is `-(x-a)^p + x^p - a^p` with `-(x-a)^p = (a-x)^p`, both uses of p odd |
| Step 3, sum, product, difference of `a-u`, `a'-u` | correct: sum `v-u-1`, product `c-(b-1)u+u^2 = u`, difference `d` |
| Step 3, final exact identity and insertion into Step 2 | correct: `U_p(b-1,c) + [U_p(v-u-1,u)+U_p(u-v-1,v)-2U_p(b-1,c)]` |
| "Hence the same holds for u, v in any commutative ring" | correct (specialise a congruence in `Z[u,v]`) |

### X1. The ring in Step 1 (words to add)

`R = Z[u,v]((1/t))` is the ring of formal sums `sum_{n <= n0} r_n t^n` (finitely many positive powers of
`t`). It is a commutative ring containing the Laurent polynomials `Z[u,v][t,1/t]`; products are finite
sums coefficientwise, so the "coefficient of `t^0`" map `CT` is well defined and `Z[u,v]`-linear.
`L - 1 = t(1 + (b-1)/t + c/t^2)` has leading coefficient 1, so it is a unit of `R`, with inverse
`t^(-1) * sum_{k>=0} (-(b-1)/t - c/t^2)^k`. In `R`, `(1+L+...+L^(p-1))(L-1) = L^p - 1` gives
`1+L+...+L^(p-1) = (L^p-1)(L-1)^(-1)`; the left side is a Laurent polynomial, so no convergence
question arises. `CT[-(L-1)^(-1)] = -g_0 = 0`, and `L^p` has degree `p` in `t`, so the sum stops at
`n = p`. Nothing analytic is used; the identity is also machine-verified exactly for p <= 31.

### X2. Multinomial coefficients (what survives mod p^2, and in which ring)

Written in `b, c`, `[t^n](t+b+c/t)^p = sum_k p!/((n+k)! k! (p-n-2k)!) b^(p-n-2k) c^k`. Every trinomial
coefficient `p!/(i!j!k!)` with all parts `< p` has p-adic valuation exactly 1 (checked for p <= 13; it is
clear since `p || p!`). So in `Z[b,c]` no coefficient of `[t^n]L^p` (`1 <= n <= p-1`) vanishes mod `p^2`.
The proof's statement is nevertheless right, because it is made in `Z[u,v]` after the factorisation
`L = (t+u)(t+v)/t`: there the only coefficients are products `C(p,i)C(p,j)`, and the survivors are the
two terms with `i = p` or `j = p`, giving `C(p,n)(u^(p-n)+v^(p-n))`. The two descriptions are consistent:
with Waring's formula for `u^m+v^m` in `b, c` one needs

    p!/((n+k)! k! (p-n-2k)!)  ==  (-1)^k C(p,n) (p-n)/(p-n-k) C(p-n-k,k)   (mod p^2),

which holds because the quotient of the two sides is `n!(p-n-1)!/((n+k)!(p-n-k-1)!) == (-1)^k (mod p)`
and `p | C(p,n)`. Verified for p < 60 (`check_A.py`).

### X3. Cancelling `d` (simpler than the domain argument)

`A` is a free `Z[u,v]`-module with basis `1, X` and `d = 2X-(b-1)`. If `e` lies in `Z[u,v]` and
`d e = 0` then `2e = 0`, so `e = 0`. The displayed equation has the form `d * (left - right) = 0` with
`left, right` in `Z[u,v]`, so this is all that is needed. (The domain claim is also true: `D` is not a
square in `Q(u,v)` because its discriminant in `u` is `16v != 0`; machine-checked.)

## 2. Theorem B, line by line

| Place | Finding |
|---|---|
| "`W[sqrt D]` is again unramified" | correct: `X^2-D` is separable mod p for p odd, D a unit; `W[sqrt D]` is the full ring of integers |
| `a, a'` in `W` | correct (2 is a unit) |
| fact (i): roots of unity in `W` have order prime to p, `phi(w) = w^p` | correct for p odd: `Q_p(zeta_p)` is totally ramified of degree `p-1 >= 2`; prime-to-p roots of unity are Teichmuller lifts |
| fact (ii): `l(x) = x^p/phi(x)` in `1+pW`, multiplicative, `l(w) = 1` | correct; the maximal ideal of `W` is `pW` because `W` is unramified |
| fact (iii): unique square root in `1+pW` | correct for p odd (the other root is in `-1+pW`) |
| identities `(a-u)(a'-u) = u`, `(a-v)(a'-v) = v`, `(a-u)(a-v) = -a` | correct (machine-checked symbolically) |
| `l(y)^2 = l(u)` so `l(y) = h_u` | correct, needs the remark that `y` is a unit (E3) |
| `d U_p(v-u-1,u) = h_u phi(d)` etc. | correct (`phi(a-u)-phi(a'-u) = phi(d)`); checked mod p^2 for the 8 pairs with rational `u, v`, primes 5..499 |
| `h_u+h_v-h_u h_v = 1-(h_u-1)(h_v-1)` | correct |
| `phi(d)/d = (D|p)` when `D` in `Z_p` | correct: `phi(d) = +-d` and `phi(d)/d == D^((p-1)/2) (mod p)` |
| passage from `mod p^2 W` to `mod p^2 Z_p` | correct, not stated: `p^2 W ∩ Z_p = p^2 Z_p` |

Theorem B itself holds for every odd p, including p = 3. The restriction `p >= 5` enters only through
the requirement that `u, v` lie in an unramified ring; see Lemma R.

## 3. Corollary

The trigonometric identities are correct. I checked them by hand and exactly in `Q(zeta_2N)` for all
8120 angle pairs with N <= 30, including pairs that are not genuine triangles (`check_identities.py`):
`d^2 = D` for `d = 2i sin(th1) sin(th2)/sin(g)`, `a = (b-1+d)/2` is a root of `X^2-(b-1)X+c`,
`(a-u)^2 = u e^{-2i th1}`, `(a-v)^2 = v e^{-2i th2}`, `a^2 = c e^{2ig}`, `D = -4c sin^2(g)`.

The two bullets are correct for what they cover. The values of `b^2-4c` for the 12 pairs are as listed,
`{0, 1/2, 3/4, 1/4, 1, 4, 2, 4/3}`, units for `p >= 5`; `b` is p-integral and `c, D` are units for all
12 pairs and all `p >= 5` (asserted in `check_B.py`). The statements about `p = 3` are correct:
`(1,1/4), (3,2), (2,1/2), (1,1/8)` satisfy the hypotheses at 3 and the congruence holds; `(1,1/16)`
satisfies them, has `v_3(b^2-4c) = 1`, and fails (`S_3 = 2`, `(D|3) = -1` mod 9); the other seven have
`c` or `D` not a unit at 3.

### Lemma R (supplied by the referee: why `p >= 5`, and the uncovered case)

Let `p >= 5`, `b, c` in `Z_p` with `c` and `D = (b-1)^2-4c` units. Let `u, v` be the roots of
`X^2-bX+c` in an algebraic closure of `Q_p`, `d^2 = D`, `a = (b-1+d)/2`, and suppose
`w1 = (a-u)^2/u`, `w2 = (a-v)^2/v` are roots of unity. Then `b^2-4c` is zero or a unit. Hence
`Q_p(u, d)` is unramified over `Q_p`, Theorem B applies with `W` its ring of integers, and
`S_p(b,c) == (D|p) (mod p^2)`.

Proof. `K = Q_p(u, d)` is generated by square roots of two elements of `Q_p`, so its ramification index
over `Q_p` is at most 2. `u, v` are integral over `Z_p` with unit product, and `a a' = c`, so
`u, v, a, d, w1, w2` are units of `O_K`. In `K`,

    (a-u)^2 v - (a-v)^2 u = (v-u)(a^2-c) = (v-u) a d        (a^2 - c = a(a-a')),

so `w1 - w2 = (v-u) a d / c`. Squaring and using `a^2 = c w1 w2` (from `(a-u)(a-v) = -a`):

    (u-v)^2 = c (w1-w2)^2 / (D w1 w2).

Suppose `u != v` and `(u-v)^2 = b^2-4c` is not a unit. Then `z = w1/w2 != 1` is a root of unity
congruent to 1 modulo the maximal ideal, so its order is `p^k` with `k >= 1` (roots of unity of order
prime to p are distinct in the residue field). Then `K` contains a primitive p-th root of unity and its
ramification index is at least `p-1 >= 4 > 2`, a contradiction. QED

For `p = 3` the bound `p-1 = 2` leaves room, and that is what happens for `(1,1/16)`: the triangle is
`(pi/12, 5pi/12, pi/2)`, `w1/w2 = e^{2 pi i/3}`, `Q_3(u) = Q_3(sqrt 3)`. So for a rational-angle triangle
ramification of `Q_p(u,v)` at a prime with `c, D` units is a phenomenon of `p = 3` only.

Consequences. (a) The Corollary holds in the wider reading "for every embedding of `Q(b,c)` into `Q_p`,
`p >= 5`, with `b` integral and `c, D` units", whether or not `u, v` lie in `Q_p`. (b) For the 12 rational
pairs the explicit list of `b^2-4c` is not needed. (c) Under these hypotheses `p` does not divide the
orders of `e^{2i th1}`, `e^{2i th2}`.

Machine evidence for Lemma R: 572 triangles with irrational `(b,c)` (angle denominators 5 to 30), every
embedding of `Q(b,c)` into `Q_p` for `3 <= p < 200`: 21553 embeddings with `p >= 5`, of which 19078 have
`u, v` in `Q_p`, 632 have `u, v` in the unramified quadratic extension, 1843 have `u = v`; the congruence
holds in all of them, and in none is `b^2-4c` a nonzero non-unit. For this set of triangles no embedding
exists at `p = 3` or at any `p` dividing `2N`.

## 4. Lemma (exactly 12 rational pairs)

The written proof is correct. `c/D = -1/(4 sin^2 g)` (verified), Niven gives `4 sin^2 g` in `{1,2,3,4}`,
the degree bound gives `phi(n) <= 4`, `n` in `{1,2,3,4,5,6,8,10,12}`, lcm 120, and the denominator
bounds `12 b`, `144 c` in `Z` follow from `4 sin^2(g) b = 4 sin^2(th1)+4 sin^2(th2)` being an algebraic
integer. The enumeration in `niven_enum.py` is done in floating point (the rationality test converts to
a double and accepts within `1e-25`). Completeness is still rigorous given the denominator bounds and
the sizes on the `pi/120` grid (`b < 3000`, `c < 2.2e6`), but the text does not say so (E4). I replaced it
by two independent arguments.

(i) Exact enumeration (`check_B.py` part 2): arithmetic in `Q(zeta_2N)` with rational coefficients, all
12464 triangles `th1 <= th2`, any `g`, with angles in `(pi/N)Z` for every `N <= 48` and for `N = 120`.
Exactly 12 pairs `(b,c)` are rational, each from exactly one triangle with marked angle `g`:

| (b,c) | (th1, th2, g)/pi | (b,c) | (th1, th2, g)/pi |
|---|---|---|---|
| (2,1) | (1/3,1/3,1/3) | (5/3,4/9) | (1/6,1/2,1/3) |
| (1,1/4) | (1/4,1/4,1/2) | (2,1/2) | (1/8,5/8,1/4) |
| (2/3,1/9) | (1/6,1/6,2/3) | (4/3,1/9) | (1/12,7/12,1/3) |
| (3,2) | (1/4,1/2,1/4) | (1,1/16) | (1/12,5/12,1/2) |
| (4,3) | (1/6,2/3,1/6) | (1,1/8) | (1/8,3/8,1/2) |
| (7,12) | (1/3,1/2,1/6) | (1,3/16) | (1/6,1/3,1/2) |

(ii) Proof by hand, no enumeration. Reduce to a genuine triangle first: `u, v` depend only on
`sin^2`, so take `th1, th2` in `(0,pi)`; if `th1+th2 > pi` replace `th_j` by `pi - th_j` (this sends `g`
to `-g`). Put `x = cos(th1-th2)`. Then `sin^2 th1 + sin^2 th2 = 1 + x cos g` and
`sin th1 sin th2 = (x + cos g)/2`, so `b, c` rational means `4 sin^2 g` rational, `x cos g` rational and
`(x+cos g)^2` rational. By Niven `g` is one of `pi/6, pi/4, pi/3, pi/2, 2pi/3, 3pi/4, 5pi/6`, and
`|th1-th2| < pi - g`.
* `g = pi/2`: `x^2` rational, so `cos 2(th1-th2)` in `{1, 1/2, 0, -1/2}`, `|th1-th2|` in
  `{0, pi/6, pi/4, pi/3}`: `b = 1`, `c = x^2/4` in `{1/4, 3/16, 1/8, 1/16}`.
* `cos g = +-1/2`: `x` rational, so `x` in `{0, +-1/2, +-1}`. `g = pi/3`: `|th1-th2|` in `{0, pi/3, pi/2}`
  gives `(2,1), (5/3,4/9), (4/3,1/9)`. `g = 2pi/3`: only `th1 = th2`, `(2/3,1/9)`.
* `cos g = +-sqrt2/2`: `x = r sqrt2`, `cos 2(th1-th2) = 4r^2-1` in `{0, +-1/2, +-1}` forces
  `r` in `{0, +-1/2}`. `g = pi/4`: `|th1-th2|` in `{pi/4, pi/2}` gives `(3,2), (2,1/2)`. `g = 3pi/4`: none.
* `cos g = +-sqrt3/2`: `x = r sqrt3`, `6r^2-1` in `{0, +-1/2, +-1}` forces `r` in `{0, +-1/2}`.
  `g = pi/6`: `|th1-th2|` in `{pi/6, pi/2}` gives `(7,12), (4,3)`. `g = 5pi/6`: none.

Total 4 + 3 + 1 + 2 + 2 = 12, the same list. The assertion "exactly 12" stands.

## 5. Errata (with corrected text)

**E1 (Corollary, the field).** "In the cyclotomic field `F = Q(e^{i theta1}, e^{i theta2})` one has ..."
The individual sines need not lie in `F` (for `theta1 = theta2 = pi/3`, `F = Q(sqrt -3)` contains neither
`i` nor `sqrt 3`). The quantities actually used do. Corrected text: "Put `z_j = e^{i theta_j}`,
`z_g = -1/(z_1 z_2)`, `s_j = z_j - 1/z_j`, `s_g = z_g - 1/z_g` (so `s = 2i sin`). The elements
`u = s_2^2/s_g^2`, `v = s_1^2/s_g^2`, `d = s_1 s_2/s_g`, `a = (u+v-1+d)/2` of `F` satisfy `d^2 = D`,
`a^2-(b-1)a+c = 0`, `(a-u)^2 = u z_1^(-2)`, `(a-v)^2 = v z_2^(-2)`." No effect on the argument.

**E2 (Corollary, case split).** The first bullet is headed "irrational `u, v`, embedding `Q(u,v) -> Q_p`"
and the second "rational `(b,c)` with `u, v` not in `Q_p`". Rational `(b,c)` with `u, v` in `Q_p` is
covered by the argument of either bullet but by neither heading; irrational `(b,c)` in `Q_p` with `u, v`
outside `Q_p` is not covered at all. Corrected text, replacing both bullets: "Let `p >= 5` and fix an
embedding of `Q(b,c)` into `Q_p` with `b` integral and `c, D` units. By Lemma R, `b^2-4c` is zero or a
unit, so `K = Q_p(u, sqrt D)` is unramified; `u, v` are integral with unit product. Extend the embedding
to `F -> ` an algebraic closure; the image of `a` is a root of `X^2-(b-1)X+c`, so it lies in `K`, and the
images of `e^{-2i theta_j}` are roots of unity in `W = O_K`. Theorem B gives
`S_p(b,c) == phi(d)/d = (D|p) (mod p^2 W)`, hence mod `p^2 Z_p`." If the claim is read as in `REPORT.md`
(embeddings of `Q(u,v)` for irrational `u, v`), the original bullets suffice and this is an extension.

**E3 (Theorem B, units).** Before "So for `y` in `{a-u, a'-u}`: `l(y)^2 = l(u)`" insert: "`a-u, a'-u,
a-v, a'-v, a, a'` are units of `W`, because their pairwise products `u`, `v`, `uv` are units." (`l` is
only defined on units.) Also add to fact (i) the reason: "`Q_p(zeta_p)` is totally ramified of degree
`p-1 >= 2`."

**E4 (Lemma, enumeration).** "Enumerating all triangles with angles in `(pi/120) Z` (`niven_enum.py`,
40 digits)". Add: "the `theta_j` may be taken in `(0,pi)` with `theta1+theta2 < pi` (replace `theta_j` by
`pi-theta_j` otherwise), so genuine triangles suffice; a pair is declared rational when `12b` and `144c`
are integers, which by the denominator bound loses nothing". Better: replace the float run by the exact
enumeration or by the hand proof in section 4.

Minor, no correction needed: the header's line counts ("12 lines", "8 lines") are optimistic once X1 to
X3 and E3 are written out; the theorem numbers quoted for Sun's two papers (Thm 1.1, Thm 1.2(i)) were not
checked by me, only the abstracts (the mod p^2 formula for `sum C(2k,k)/m^k` is in the abstract of
arXiv:0909.5648, and the journal references are as cited).

## 6. Machine checks (all in this directory, all passed)

| Program / log | What | Size |
|---|---|---|
| `check_A.py` / `check_A.log` | exact in `Z[u,v]`: Step 1 identity, Step 2 congruence termwise, Step 3 identity, Theorem A coefficientwise mod p^2 | all odd p <= 31 |
| same | Theorem A, every `(u,v)` in `(Z/p^2)^2`, `T_n` from its definition | p = 3, 5, 7, 11 (81, 625, 2401, 14641 pairs) |
| same | Theorem A, random `(u,v)` mod p^2 | 3226 cases, primes 13 to 6000 |
| same | Theorem A is sharp: the difference is not divisible by p^3; it fails at p = 2 (`S_2 - RHS = 2u+2v+2`) | p <= 31 |
| same | trinomial coefficient valuations and the congruence of X2 | p <= 13, p < 60 |
| `check_B.py 1` / `check_B_part1.log` | Theorem B for the 12 pairs, cross-checked against exact rationals for p < 40 | all primes 5 <= p < 500: 1116 cases, 0 failures |
| same | p = 3 behaviour; `b = 0` pairs `(0,1/8), (0,1/16), (0,3/16)` pass for 5 <= p < 500; `(3,4)` fails at all 44 primes 5 <= p < 200 | |
| `check_B.py 2` / `check_B_part2.log` | exact enumeration of rational pairs | 12464 triangles, N <= 48 and N = 120 |
| `check_B.py 3` / `check_B_part3.log` | irrational `(b,c)`, all embeddings `Q(b,c) -> Q_p` | 572 triangles, 21553 embeddings, p < 200, 0 failures |
| `check_skipped.py` / `.log` | the (triangle, p) combinations skipped in part 3 admit no embedding (decomposition-group test) | 441 skipped, all without embedding |
| `check_cyc.py` / `check_cyc.log` | Theorem B in general form `S_p * s == sigma_p(s)` in `Z[zeta_2N]/p^2` (covers `D` outside `Q_p`) | 8362 cases, p < 80, p not dividing 2N; in 6071 of them `S_p` is not a rational integer mod p^2 |
| `check_identities.py` / `.log` | algebraic identities of Theorem B and Lemma R symbolically; trigonometric identities exactly | 8120 angle pairs |
| `check_misc.py` / `check_misc.log` | `d U_p = h phi(d)` for rational `u, v`; Theorem A at `u = v = 1/m` against Sun's formula; `S_p == (D|p)` mod p | 744, 2644, 1830 cases |

Negative control in part 3: replacing `c` by `c+p` breaks the congruence in every one of the 21553
cases; replacing `b` by `b+p` breaks it except in 599 cases, all with `b == 1 (mod p)` (right triangles),
as expected from `dS/db == -(b-1) D^((p-3)/2) (mod p)`.

## 7. Checked by reading only

* The standard p-adic facts (i) to (iii) and the Teichmuller/Frobenius statements.
* The ramification bound in Lemma R (index at most 2 for a multiquadratic extension of `Q_p`, p odd;
  `Q_p(zeta_p)` totally ramified of degree `p-1`).
* Niven's theorem and the degree `phi(n)/2` of `2cos(2 pi k/n)`.
* The converse and the "what the proof does not give" section make no claim of proof; only their
  numerical statements were tested.
