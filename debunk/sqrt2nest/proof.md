# Proof of S4-0002 (sqrt2nest)

**Theorem.** Let a(1) = a(2) = a(3) = 2 and a(n) = a(a(n-3)) + a(n-1-a(n-2)) for n >= 4.
Then a(n) is defined for every n >= 1 (both inner indices lie in [1, n-1]) and

    a(n) = f(n) := 2 (n - floor(n/sqrt 2))      for all n >= 1.

Length and level: about one page, completely elementary (floor functions, the irrationality of sqrt 2, a
four-row case table). It is the standard "one-dimensional rotation" verification for Beatty-type closed
forms: because (1/sqrt 2)^2 is rational, every quantity in the recurrence is an integer plus a piecewise
linear function of the single number x = frac(n/sqrt 2).

## Notation

s = 1/sqrt 2 (so 2s = sqrt 2, s^2 = 1/2), K(m) = floor(m s) for any integer m, f(m) = 2(m - K(m)).
For n >= 1 write k = K(n) and x = n s - k. Since s is irrational, 0 < x < 1, and the numbers frac(j s),
j = 1, 2, 3, ..., are pairwise distinct.

Two facts used repeatedly:

* (F1) sqrt2 * k = n - sqrt2 * x.   (Because n = sqrt2 * (n s) = sqrt2 (k + x).)
* (F2) K(n - j) = k + floor(x - j s) for every integer j.

Constants: c1 = 3s - 2 = 0.1213..., c2 = sqrt2 - 1 = 0.4142..., s = 0.7071...; 0 < c1 < c2 < s < 1.
Note c1 = frac(3s), c2 = frac(2s), s = frac(1 s). Exact products (each is a one-line computation in
Q(sqrt 2)):

    (2+sqrt2) c1 = sqrt2 - 1,   (2+sqrt2) c2 = sqrt2,   (2+sqrt2) s = 1 + sqrt2,
    (1+sqrt2) c1 = 1 - s,       (1+sqrt2) c2 = 1,       (1+sqrt2) s = 1 + s.

## Step 1: the inner indices are legal

For j >= 1: j s - 1 < K(j) < j s, hence  2 <= f(j) < (2 - sqrt2) j + 2.  (Lower bound: K(j) <= j - 1.)

Let n >= 4, m1 = f(n-3), m2 = n - 1 - f(n-2).

* 2 <= m1 < (2 - sqrt2)(n-3) + 2 < (n-3) + 2 = n - 1.  So 1 <= m1 <= n-1.
* m2 <= n - 1 - 2 = n - 3.  And m2 > n - 1 - (2-sqrt2)(n-2) - 2 = (sqrt2 - 1)(n-2) - 1, which is > 0 as
  soon as n - 2 >= 3 (3 (sqrt2-1) = 1.24...). So m2 >= 1 for n >= 5; for n = 4, m2 = 3 - f(2) = 1.
  So 1 <= m2 <= n-1.

## Step 2: the identity f(n) = f(m1) + f(m2) for n >= 4

Put e3 = floor(x - 3s) and e2 = floor(x - 2s). By (F2), K(n-3) = k + e3 and K(n-2) = k + e2, so

    m1 = 2(n - 3 - k - e3),          m2 = n - 1 - 2(n - 2 - k - e2) = 2k + 2 e2 + 3 - n.

Compute K(m1) and K(m2) using (F1) and sqrt2 * n = 2 n s = 2k + 2x:

    m1 s = sqrt2 (n - 3 - k - e3) = (2k + 2x) - (n - sqrt2 x) - sqrt2 (3 + e3)
         = (2k - n) + [ (2 + sqrt2) x - sqrt2 (3 + e3) ],
    m2 s = sqrt2 k + (2 e2 + 3) s - n s = (n - sqrt2 x) + (2 e2 + 3) s - (k + x)
         = (n - k) + [ (2 e2 + 3) s - (1 + sqrt2) x ].

Hence K(m1) = 2k - n + A and K(m2) = n - k + B with

    A = floor( (2 + sqrt2) x - sqrt2 (3 + e3) ),      B = floor( (2 e2 + 3) s - (1 + sqrt2) x ).

Therefore

    (f(m1) + f(m2)) / 2 = (m1 - K(m1)) + (m2 - K(m2))
        = [2n - 6 - 2k - 2 e3 - 2k + n - A] + [2k + 2 e2 + 3 - n - n + k - B]
        = (n - k) + (2 e2 - 2 e3 - 3 - A - B),

and since f(n)/2 = n - k:

    f(m1) + f(m2) = f(n)   <=>   A + B = 2 e2 - 2 e3 - 3.                         (*)

Now x - 3s lies in (-3s, 1 - 3s) = (-2.12.., -1.12..), so e3 = -3 if x < c1 and e3 = -2 if x >= c1;
x - 2s lies in (-1.41.., -0.41..), so e2 = -2 if x < c2 and e2 = -1 if x >= c2.
The expression inside A is increasing in x, the one inside B is decreasing in x; using the exact
products above:

| range of x      | e3 | e2 | inside A = (2+sqrt2)x - sqrt2(3+e3)     | A  | inside B = (2e2+3)s - (1+sqrt2)x     | B  | A+B | 2e2-2e3-3 |
|-----------------|----|----|------------------------------------------|----|---------------------------------------|----|-----|-----------|
| 0 < x < c1      | -3 | -2 | (2+sqrt2)x in (0, sqrt2-1)               | 0  | -s-(1+sqrt2)x in (-1, -s)             | -1 | -1  | -1        |
| c1 < x < c2     | -2 | -2 | (2+sqrt2)x - sqrt2 in (-1, 0)            | -1 | -s-(1+sqrt2)x in (-1-s, -1)           | -2 | -3  | -3        |
| c2 <= x < s     | -2 | -1 | (2+sqrt2)x - sqrt2 in [0, 1)             | 0  | s-(1+sqrt2)x in (-1, s-1]             | -1 | -1  | -1        |
| s < x < 1       | -2 | -1 | (2+sqrt2)x - sqrt2 in (1, 2)             | 1  | s-(1+sqrt2)x in (-1-s, -1)            | -2 | -1  | -1        |

In every row (*) holds. The only points of (0,1) not covered are x = c1 and x = s (at both, the
expression inside B equals -1 exactly and (*) fails by one). But x = frac(n s), c1 = frac(3 s),
s = frac(1 s), and the fractional parts frac(j s) are pairwise distinct; so x = c1 only for n = 3 and
x = s only for n = 1. For n >= 4 neither occurs, and (*) holds. (x = c2 is n = 2; it sits inside row 3.)

## Step 3: induction

f(1) = f(2) = f(3) = 2 (K = 0, 1, 2), matching the seeds. Let n >= 4 and suppose a(j) is defined and
equals f(j) for all j < n. Then a(n-3) = f(n-3) = m1 and n - 1 - a(n-2) = m2; by Step 1 both lie in
[1, n-1], so a(n) is defined and a(n) = a(m1) + a(m2) = f(m1) + f(m2) = f(n) by Step 2.  QED

## Remarks

1. Mechanical cross-check (not part of the proof): `verify_proof.py` confirms the six products exactly with
   sympy, and confirms the formulas for m1, m2, K(m1), K(m2), the table values (e3, e2, A, B), and the
   bounds of Step 1 against exact integer arithmetic for every 4 <= n <= 3*10^6 (`verify_proof.log`).
2. The statement is also inside a decidable class: a(n)/2 = ceil(n(1 - 1/sqrt 2)) is a Sturmian/Beatty
   sequence with quadratic slope, and the identity of Step 2 is a first-order statement about floor(n sqrt 2),
   decidable in the Ostrowski (Pell) numeration system by the method of Schaeffer, Shallit and Zorcic,
   arXiv:2402.08331 (Walnut). The hand proof above makes that unnecessary.
3. The same recurrence with seed (1, 2, 1) appears to give the companion sequence
   c(n) = n + 2 - a(n+1) = 2 floor((n+1)/sqrt 2) - n (which is exactly the second inner index:
   c(n-3) = n - 1 - a(n-2)); checked for n <= 10^6 only, not proved here (the same method would do it).
