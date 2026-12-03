# det[a(2i+j)] for interleaved products of Gamma-quotient sequences — Krattenthaler's Lemma 3

**Lemma 3 (Krattenthaler, Advanced Determinant Calculus, 1999).**
det_{1<=i,j<=n}[(X_i+A_n)...(X_i+A_{j+1}) (X_i+B_j)...(X_i+B_2)] = prod_{i<j}(X_i-X_j) prod_{2<=i<=j<=n}(B_i-A_j).

**Family.** Let b, c be sequences with b(k+1)/b(k) = beta (k+b1)/(k+b2), c(k+1)/c(k) = gamma (k+c1)/(k+c2), and let
a(n) = b(floor((n+s)/2)) c(floor((n+t)/2)) with |s-t| = 1 (so that exactly one of the two indices increases when n -> n+1).
Then a(2i+j) = b(i+p_j) c(i+q_j) where (p_j, q_j) is a staircase: p_j + q_j = j + const and each step j -> j+1 increases
exactly one of p, q.  Write b(i+p) = b(i) beta^p (i+b1)_p/(i+b2)_p (same for c), multiply row i by (i+b2)_P (i+c2)_Q
(P, Q the largest p, q occurring).  The (i,j) entry becomes a row factor times a column factor times a product of linear
factors in X_i = i in which the step j -> j+1 *adds* one factor (i+b1+p) or (i+c1+q) and *removes* one factor (i+b2+p) or
(i+c2+q).  That is exactly the shape of Lemma 3 (the added factors are the B's, the removed ones the A's), so the determinant
is prod_{i<j}(i-j) prod(B_i-A_j) times explicit row and column factors: a product of small primes.

**Instances.** y(n) = Cat(floor((n+1)/2)) Cat(floor((n+2)/2)) (A005817) and w(n) = C(n,floor(n/2)) C(n+1,floor((n+1)/2)) (A005566)
(b, c = central binomial / C(2k+1,k)).  For y the reduction is carried out explicitly and compared with the determinant for
n <= 30 in `check_interleave_lemma.py` (exact agreement including sign).  The factors (3m+1), (3m+2) in the ratio-of-ratios come
from the row factors 1/((i+2)_P (i+2)_Q) with P, Q ~ n/2 and i up to n.
The scan `interleave_scan.py` found 96 distinct round instances of this mechanism among 2160 screened.
