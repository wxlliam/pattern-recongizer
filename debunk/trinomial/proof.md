# Proof of S5-0001 (trinomial partial sums at rational-angle triangles)

Notation. `T_n(b,c) = [t^n](t^2+bt+c)^n`, `S_p(b,c) = sum_{n=0}^{p-1} T_n(b,c)`.
`U_n(A,B)` is the Lucas sequence `U_0=0, U_1=1, U_{n+1} = A U_n - B U_{n-1}`; if `x, y` are the
roots of `X^2-AX+B` then `(x-y) U_n(A,B) = x^n - y^n`. Note `U_n(-A,B) = (-1)^(n-1) U_n(A,B)`.
Throughout `b = u+v`, `c = uv`, `D = (b-1)^2-4c = u^2+v^2+1-2u-2v-2uv`.

Length: Theorem A is about 12 lines (binomial theorem only). Theorem B is about 8 lines
(Frobenius on an unramified ring). The claim is a corollary of the two. Everything is elementary.

## Theorem A (general formula, a polynomial congruence)

For every odd prime `p`, in the polynomial ring `Z[u,v]`,

    S_p(u+v, uv)  ==  U_p(v-u-1, u) + U_p(u-v-1, v) - U_p(u+v-1, uv)     (mod p^2).

(Hence the same holds for `u, v` in any commutative ring. The three quadratics
`X^2-(v-u-1)X+u`, `X^2-(u-v-1)X+v`, `X^2-(u+v-1)X+uv` all have discriminant `D`.)

Proof.

Step 1 (constant term). Put `L = t + b + c/t = (t+u)(t+v)/t`. Then `T_n = CT_t L^n`, so
`S_p = CT (1 + L + ... + L^(p-1))`. In the ring `Z[u,v]((1/t))` the element
`L - 1 = t (1 + (b-1)/t + c/t^2)` is invertible, with
`(L-1)^(-1) = sum_{n>=1} g_n t^(-n)`, where `sum g_n x^n = x/(1+(b-1)x+cx^2)`, i.e.
`g_n = U_n(1-b, c) = (-1)^(n-1) U_n(b-1, c)`. Since `(1+L+...+L^(p-1))(L-1) = L^p - 1`,

    S_p = CT[(L^p - 1)(L-1)^(-1)] = sum_{n=1}^{p} g_n [t^n] L^p        (exact).

Step 2 (reduce mod p^2). `[t^n] L^p = [t^(p+n)] (t+u)^p (t+v)^p
= sum_{i+j=p+n} C(p,i) C(p,j) u^(p-i) v^(p-j)`. For `n = p` this is 1. For `1 <= n <= p-1` the
terms `(i,j) = (p,n)` and `(n,p)` give `C(p,n)(v^(p-n) + u^(p-n))`, and every other term has
`1 <= i,j <= p-1`, so it is divisible by `p^2`. As `g_p = U_p(b-1,c)` (p odd),

    S_p == U_p(b-1,c) + sum_{n=1}^{p-1} (-1)^(n-1) C(p,n) U_n(b-1,c) (u^(p-n) + v^(p-n))   (mod p^2).

Step 3 (the sum is exactly a combination of Lucas numbers). Let `A = Z[u,v][X]/(X^2-(b-1)X+c)`,
`a = X`, `a' = b-1-X` (the two roots), `d = a - a'`, `d^2 = D`. `A` is a domain (as a polynomial
in `u`, `D` has discriminant `16v`, so `D` is not a square in `Q(u,v)`), so `d` can be cancelled.
For any `x`, the binomial theorem gives the exact identity

    sum_{n=1}^{p-1} (-1)^(n-1) C(p,n) a^n x^(p-n) = x^p - a^p + (a-x)^p .

Subtracting the same identity for `a'` and using `d U_n(b-1,c) = a^n - a'^n`:

    d * sum_{n=1}^{p-1} (-1)^(n-1) C(p,n) U_n(b-1,c) x^(p-n) = (a-x)^p - (a'-x)^p - (a^p - a'^p).

Take `x = u`. The elements `a-u`, `a'-u` have sum `b-1-2u = v-u-1`, product
`c-(b-1)u+u^2 = u` (because `u^2-bu+c = 0`) and difference `d`. So
`(a-u)^p - (a'-u)^p = d U_p(v-u-1, u)`. Same for `x = v`. Cancelling `d`:

    sum_{n=1}^{p-1} (-1)^(n-1) C(p,n) U_n(b-1,c) (u^(p-n)+v^(p-n))
        = U_p(v-u-1,u) + U_p(u-v-1,v) - 2 U_p(b-1,c)       (exact, in Z[u,v]).

Insert into Step 2. QED

Remarks.
* For `u = v = 1/m` Theorem A must agree with Z.-W. Sun's theorem
  `sum_{k<p} C(2k,k)/m^k == (m(m-4)|p) + U_{p-(m(m-4)|p)}(m-2,1) (mod p^2)`
  (Sci. China Math. 53 (2010), Thm 1.1, arXiv:0909.5648). Checked numerically: 2839 cases, no mismatch
  (`three_lucas_check.py` part (d)).
* Mod `p` it gives `S_p == U_p(b-1,c) == (D|p)`, which is Sun, Sci. China Math. 57 (2014), Thm 1.2(i) with m = 1.
* Theorem A itself was verified exhaustively for all `u, v mod p^2`, `p <= 13`, with random `u,v` for
  `p < 1500`, and in exact integer arithmetic for `|u|,|v| <= 6`, `p <= 23` (`three_lucas_check.py`).

## Theorem B (collapse when the three root ratios are roots of unity)

Let `p` be an odd prime, `W` the ring of integers of a finite unramified extension of `Q_p`, `phi` its
Frobenius. Let `u, v in W` with `uv` and `D` units. Since `p` is odd and `D` is a unit, `W[sqrt D]` is
again unramified, so assume `d = sqrt D in W` and put `a = (u+v-1+d)/2`, `a' = (u+v-1-d)/2`.
Assume `(a-u)^2/u` and `(a-v)^2/v` are roots of unity. Then

    S_p(u+v, uv) == phi(d)/d   (mod p^2 W),

and if `D in Z_p` the right side is the Legendre symbol `(D|p)`.

Proof. Standard facts: (i) a root of unity `w in W` has order prime to `p` and `phi(w) = w^p`;
(ii) for a unit `x`, `l(x) := x^p/phi(x)` lies in `1+pW`, `l` is multiplicative, and `l(w) = 1` for roots of
unity; (iii) every element of `1+pW` has exactly one square root in `1+pW` (p odd).
Let `h_u, h_v in 1+pW` be the square roots of `l(u), l(v)`.

Identities: `(a-u)(a'-u) = u`, `(a-v)(a'-v) = v`, and `(a-u)(a-v) = a^2-ba+c = -a` (since
`a^2 = (b-1)a - c`), likewise for `a'`. With `w1 = (a-u)^2/u`, `w2 = (a-v)^2/v` this gives
`(a'-u)^2/u = 1/w1`, `(a'-v)^2/v = 1/w2`, `a^2/(uv) = w1 w2`, `a'^2/(uv) = 1/(w1 w2)`.
So for `y in {a-u, a'-u}`: `l(y)^2 = l(u)` and `l(y) in 1+pW`, hence `l(y) = h_u`, i.e. `y^p = h_u phi(y)`.
In the same way `y^p = h_v phi(y)` for `y in {a-v, a'-v}` and `y^p = h_u h_v phi(y)` for `y in {a, a'}`.
Since `phi(a-u) - phi(a'-u) = phi(d)` etc.,

    d U_p(v-u-1,u) = h_u phi(d),   d U_p(u-v-1,v) = h_v phi(d),   d U_p(u+v-1,uv) = h_u h_v phi(d).

By Theorem A, `S_p == (phi(d)/d)(h_u + h_v - h_u h_v) = (phi(d)/d)(1 - (h_u-1)(h_v-1)) == phi(d)/d (mod p^2)`,
because `(h_u-1)(h_v-1) in p^2 W`. If `D in Z_p` then `phi(d)^2 = D`, so `phi(d)/d = +-1`, and
`phi(d)/d == d^(p-1) = D^((p-1)/2) (mod p)`, so it equals `(D|p)`. QED

## Corollary (the claim S5-0001)

Let `theta1, theta2` be rational multiples of `pi`, `g = pi - theta1 - theta2`, `sin(theta1) sin(theta2) sin(g) != 0`,
`u = sin^2(theta2)/sin^2(g)`, `v = sin^2(theta1)/sin^2(g)`. In the cyclotomic field
`F = Q(e^{i theta1}, e^{i theta2})` one has (law of sines/cosines, checked in `identity_check.py`):

    b - 1 = 2 sin(theta1) sin(theta2) cos(g)/sin^2(g),      D = -(2 sin(theta1) sin(theta2)/sin(g))^2,
    a = sin(theta1) sin(theta2) e^{ig}/sin^2(g)  is a root of X^2-(b-1)X+c,
    a - u = -sin(theta2) e^{-i theta1}/sin(g),   so (a-u)^2/u = e^{-2i theta1},   (a-v)^2/v = e^{-2i theta2}.

(For `a-u`: `sin(theta1) e^{ig} - sin(theta2) = -sin(g) e^{-i theta1}` because `sin(theta2) = sin(g+theta1)`.)
These are identities in `F`, so they hold under every embedding of `F` into an algebraic closure of `Q_p`,
and `e^{-2i theta_j}` are roots of unity.

* Irrational `u, v`, embedding `Q(u,v) -> Q_p` with `b` integral and `c, D` units: `u, v in Z_p` are units,
  take `W = Z_p[sqrt D]`; Theorem B gives `S_p == (D|p) (mod p^2)`.
* Rational `(b,c)` with `u, v` not in `Q_p`: `u, v in Q_p(sqrt(b^2-4c))`, which is unramified when
  `b^2-4c` is a p-adic unit. For the 12 rational pairs `b^2-4c` is in
  `{0, 1/2, 3/4, 1/4, 1, 4, 2, 4/3}`, a unit for every `p >= 5`. Theorem B with
  `W = Z_p[u, sqrt D]` gives `S_p == phi(d)/d = (D|p)`.

So the claim holds for every prime it speaks about (in fact for `p = 3` too whenever nothing ramifies;
it fails for `(1,1/16)` at `p = 3`, where `Q_3(u) = Q_3(sqrt 3)` is ramified). QED

More generally (same proof, tested in `cyclo_check.py`): in `Z[zeta_{2N}]/p^2`, for every prime `p` not dividing `2N`,
`S_p(u+v,uv) == s^{Frob}/s`, where `s = 2i sin(theta1) sin(theta2)/sin(g)`.

## Lemma (the list of rational instances is a Niven-type statement)

If `b, c in Q` for a rational-angle triangle as above, then `(b,c)` is one of the 12 listed pairs.

Proof. `c/D = -1/(4 sin^2 g)`, so `2cos(2g) = 2 - 4 sin^2(g)` is rational, hence in `{0, +-1, -2}` (Niven; `+2` is
excluded by `sin g != 0`), so `4 sin^2(g) in {1,2,3,4}` and `g` is a multiple of `pi/12`. Then
`sin^2(theta1) + sin^2(theta2) = b sin^2(g)` and `sin^2(theta1) sin^2(theta2) = c sin^4(g)` are rational, so
`2cos(2 theta_j)` has degree at most 2 over `Q`. For `2 theta_j = 2 pi k/n` in lowest terms the degree is `phi(n)/2`
(`n >= 3`), so `phi(n) <= 4`, `n in {1,2,3,4,5,6,8,10,12}`, and `theta_j` is a multiple of `pi/120`. Moreover
`4 sin^2(g) * b` and `(4 sin^2 g)^2 * c` are rational algebraic integers, so `b, c` have denominators dividing 4·3 and 16·9.
Enumerating all triangles with angles in `(pi/120) Z` (`niven_enum.py`, 40 digits) gives exactly
`(2,1), (1,1/4), (2/3,1/9), (3,2), (4,3), (7,12), (5/3,4/9), (2,1/2), (4/3,1/9), (1,1/16), (1,1/8), (1,3/16)`. QED

## What the proof does not give

* The converse ("the congruence holds for all p only for these (b,c)") is not proved. By Theorem A it is the
  statement that `U_p(v-u-1,u) + U_p(u-v-1,v) - U_p(u+v-1,uv) == (D|p) (mod p^2)` for all `p` forces the root-of-unity
  condition, a Wieferich-type independence statement that is out of reach in general. It is false without the
  restriction `b != 0`: `(0,1/8), (0,1/16), (0,3/16)` also pass (these are the known half-range sums
  `sum_{k<=(p-1)/2} C(2k,k) c^k`), by a different cancellation.
* The hunter's guess of a single Lucas term `U_{p-(D|p)}(b-1,c)` is not the right formula: for `(b,c) = (3,4)`
  one has `(b-1)^2 = c`, the roots of `X^2-2X+4` have ratio a cube root of unity, yet the congruence fails at `p = 5`.
  All three Lucas numbers of Theorem A are needed, one per angle of the triangle.
