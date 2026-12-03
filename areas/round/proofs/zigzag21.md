# det[E(2i+j)] for Euler zigzag numbers (and det[Fub(2i+j+1)] for Fubini numbers) — Cauchy identities for O(2n) and Sp(2n)

**Claim (Z0).** With E = 1,1,1,2,5,16,61,... (A000111), det[E(2i+j)]_{0<=i,j<n} = prod_{k=0}^{n-1} k!(2k)!/2^k.

**Step 1 (E as a polylogarithm moment).** sec x + tan x = tan(x/2 + pi/4) = -i + 2i/(1+u), u = i e^{ix}.
Since d/dx = i u d/du, and (u d/du)^k [1/(1+u)] = sum_{m>=0} (-1)^m m^k u^m (as rational functions of u), putting u = i gives

    E(k) = 2 i^(k+1) g(k),   g(k) = sum_{m>=0} eps_m m^k q^m at q = -i,  eps_0 = 1/2, eps_m = 1 (m >= 1),

where the sum is understood as the rational function of q it defines for |q| < 1 (the -i only changes the k = 0 term and is the
half weight at m = 0).

**Step 2 (the determinant is a sum over strict partitions).** For |q| < 1, by multilinearity and antisymmetrisation,

    det[g(2i+j)] = sum_{m_1 > ... > m_n >= 0} eps(m) q^(|m|) det[m_s^(2i)] det[m_s^j]
                 = sum_{m_1 > ... > m_n >= 0} eps(m) q^(|m|) Delta(m^2) Delta(m),      eps(m) = 1/2 if m_n = 0, else 1.

**Step 3 (Weyl dimension formulas).** Put m_i = lambda_i + n - i. Then s_lambda(1^n) = Delta(m)/prod_{k<n} k!, and the
dimension of the irreducible O(2n)-module of highest weight lambda is o_lambda(1^{2n}) = c(lambda) Delta(m^2)/prod_{0<=a<b<n}(b^2-a^2)
with c = 2 if lambda_n > 0 and c = 1 if lambda_n = 0.  So the sum in Step 2 is (1/2) K_n q^(n(n-1)/2) sum_lambda o_lambda(1^{2n}) s_lambda(q,...,q),
K_n = prod_{k<n} k! prod_{0<=a<b<n} (b^2-a^2).

**Step 4 (Cauchy identity for orthogonal characters, Littlewood/Koike–Terada/Sundaram).**
sum_{l(lambda)<=n} o_lambda(x_1^{+-1},...,x_n^{+-1}) s_lambda(y_1..y_n) = prod_{i<=j}(1-y_i y_j) / prod_{i,j}(1-x_i y_j)(1-y_j/x_i).
At x = 1, y = q:  (1-q^2)^(n(n+1)/2)/(1-q)^(2n^2).  Hence, as rational functions of q,

    det[g_q(2i+j)]_{n} = (1/2) K_n q^(n(n-1)/2) (1+q)^(n(n+1)/2) / (1-q)^(n(3n-1)/2).            (G)

**Step 5.** Put q = -i: det[E(2i+j)] = (2i)^n i^(3n(n-1)/2) * (G)(-i); using (1+q)/(1-q) = -i and 1/(1-q)^2 = i/2 this simplifies to
prod_{k<n} k!(2k)!/2^k (the simplification is checked exactly, together with (G) at q = 1/3, -2/5, 7/2 for n <= 7 and (Z0),(Z1) for
n <= 30, by `check_zigzag21.py`).

**(Z1) and Fubini.** The same computation with an extra factor prod m_i (matrix a(2i+j+1)) leads to symplectic dimensions
sp_lambda(1^{2n}) ~ prod m_i Delta(m^2) (m_i = lambda_i + n - i + 1 >= 1, no half weight) and the Cauchy identity
sum sp_lambda(x^{+-}) s_lambda(y) = prod_{i<j}(1-y_i y_j)/prod(1-x_i y_j)(1-y_j/x_i).  It gives a product for every q, in particular
q = -i (zigzag, (Z1)) and q = 1/2 (Fubini numbers Fub(k) = (1/2) sum_m m^k 2^-m; det[Fub(2i+j+1)] has ratio of ratios 12(n+1)^2(2n+3)).
Without the extra factor the unweighted sum is *not* a product for generic q, which is why det[Fub(2i+j)] is not round while
det[E(2i+j)] is (the -i in Step 1 supplies exactly the half weight).
