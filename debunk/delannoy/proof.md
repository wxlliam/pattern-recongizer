# Proof of the four Delannoy Toeplitz±Hankel determinant evaluations (S2-0004..0007)

Length: about two pages. Ingredients: the Chebyshev Gram-matrix identity (elementary), Gauss's continued
fraction for a ratio of contiguous 2F1 (classical), two textbook closed forms of 2F1 (DLMF 15.4.12, 15.4.16),
and three bordered tridiagonal determinants (elementary induction). Every numbered step is machine-checked
in `verify_proof.py` (exact arithmetic or symbolic).

Notation. D(k) = P_k(3) (Legendre), so sum_k D(k) t^k = (1-6t+t^2)^(-1/2).
For a linear functional M on polynomials, H_n(M) = det[M(xi^(i+j))]_{0<=i,j<n} (H_0 = 1); H_n is invariant
under translation of the variable. eps_k = (-1)^k.

## Step 0. Reduction to Hankel determinants (classical; Basor-Ehrhardt)

Let L be the functional on Q[x] with L(T_k) = D(k) (T_k Chebyshev, first kind). With x = cos(theta):

- T_j T_k = [cos((j-k)theta) + cos((j+k)theta)]/2
- (1-x^2) U_j U_k = [cos((j-k)theta) - cos((j+k+2)theta)]/2   (U_j second kind)
- (1+x) V_j V_k = cos((j-k)theta) + cos((j+k+1)theta)          (V_j = cos((j+1/2)theta)/cos(theta/2))
- (1-x) W_j W_k = cos((j-k)theta) - cos((j+k+1)theta)          (W_j = sin((j+1/2)theta)/sin(theta/2))

These are polynomial identities, so applying L gives the four matrices of the claim as Gram matrices.
Leading coefficients are 2^(j-1) (T_j, j>=1), 2^j (U_j, V_j, W_j). Put xi = x - 1. Then for n >= 1

    V_n = 2^(n+(n-1)(n-2)) H_n(L)          U_n = (-1)^n 2^(n(n-1)) H_n(kappa),   kappa = xi L
    W_n = 2^(n(n-1)) H_n(mu),  mu = (xi+2) L        X_n = (-1)^n 2^(n^2) H_n(nu),  nu = xi (xi+2) L

## Step 1. The functional L

From sum_k T_k(x) t^k = (1-xt)/(1-2xt+t^2) = 1/2 + (1-t^2)/(4t (s-x)), s = (t+1/t)/2 (formal in t, since 1/s is a
power series in t), applying L gives

    L(1/(s-x)) = (4t/(1-t^2)) [ (1-6t+t^2)^(-1/2) - 1/2 ]
               = 1/sqrt((s-1)(s-3)) + 1/sqrt((s+1)(s-3)) - 1/sqrt(s^2-1)

(use s-1 = (1-t)^2/2t, s+1 = (1+t)^2/2t, s-3 = (1-6t+t^2)/2t). So L = arcsine[1,3] + arcsine[-1,3] - arcsine[-1,1]
as a (signed) moment functional. With sigma = s - 1:

    F(sigma) := L(1/(sigma - xi)) = 1/sqrt(sigma^2-4) + 1/sqrt(sigma(sigma-2)) - 1/sqrt(sigma(sigma+2)),

equivalently L(xi^k) = C(k,k/2) for k even and 2 C(2k,k)/2^k for k odd. (The point 3 is special because {-1,1,3} is
symmetric about 1; for P_k(x0) with other x0 the determinants do not factor, see `legendre_family.py`.)
All identities below are identities of power series in 1/sigma (the functions are analytic at infinity).

Parametrise sigma = 2/sin(phi), 0 < phi < pi/2, c = cos(phi/2), s = sin(phi/2), so sigma = 1/(sc). Then
sqrt(sigma^2-4) = (c^2-s^2)/(sc), sqrt(sigma(sigma-2)) = (c-s)/(sc), sqrt(sigma(sigma+2)) = (c+s)/(sc), hence

    F = sc(1+2s)/(c^2-s^2),
    G_nu(sigma) := nu(1/(sigma-xi)) = sigma(sigma+2) F - (sigma+4) = 2(1+c+s-2c^2+2sc)/(c(c-s)).        (1)

## Step 2. nu is a Gauss continued fraction (this proves (d))

Gauss: 2F1(a,b+1;c+1;z)/2F1(a,b;c;z) = 1/(1 - g_1 z/(1 - g_2 z/(1 - ...))),
g_{2k+1} = (a+k)(c-b+k)/((c+2k)(c+2k+1)), g_{2k} = (b+k)(c-a+k)/((c+2k-1)(c+2k)).
Take (a,b,c) = (1/8,-1/8,1/2) and z = 4/sigma^2 = sin^2(phi). Then 4 g_k = b_k where

    b_k := (4k-2+eps_k)(4k+2+eps_k)/((4k-2)(4k+2))      (b_1 = 5/12, b_2 = 77/60, b_3 = 117/140, ...)

and, by DLMF 15.4.12 (F(-a,a;1/2;sin^2 z) = cos 2az) and 15.4.16 (F(a,1-a;3/2;sin^2 z) = sin((2a-1)z)/((2a-1) sin z)),

    T(sigma) := 1/(sigma - b_1/(sigma - b_2/(sigma - ...))) = (1/sigma) F(1/8,7/8;3/2;z)/F(1/8,-1/8;1/2;z)
              = (2/3) sin(3phi/4)/cos(phi/4) = (2/3) s(1+2c)/(1+c).                                   (2)

Claim: G_nu = 6T/(1 - 3T/2), i.e. G_nu = 6/(sigma - 3/2 - b_1/(sigma - b_2/(sigma - ...))).
Proof: by (1),(2) this is 2 s c (1+2c)(c-s) = (1+c+s-2c^2+2sc)(1+c-s-2sc), and both sides expand, using s^2 = 1-c^2,
to 2sc^2 + 4sc^3 - 2c - 4c^2 + 2c^3 + 4c^4. QED.

So nu has the J-fraction with nu_0 = 6, a_0 = 3/2, a_k = 0 (k>=1), b_k as above; all b_k != 0, hence monic orthogonal
polynomials q_k of nu exist, h_k := nu(q_k^2) = 6 b_1...b_k, xi q_k = q_{k+1} + a_k q_k + b_k q_{k-1}, and
H_n(nu) = h_0 h_1 ... h_{n-1}. Therefore

    X_n = (-1)^n 2^(n^2) h_0...h_{n-1},   X_1 = -12, X_2 = 240,   X_{n+2}X_n/X_{n+1}^2 = 4 b_{n+1}
        = (4n+e)(4n+e+4)/((2n+1)(2n+3)),  e = 3 (n odd), 1 (n even).                                  -- claim (d)

## Step 3. mu = (xi+2)L: claim (c)

xi mu = nu. In the monic basis {1, xi q_0, ..., xi q_{n-2}} the Gram matrix of mu is tridiagonal:
mu(1) = L(xi+2) = 4, mu(xi q_k) = nu(q_k) = 6 delta_{k0}, mu(xi q_j xi q_k) = nu(xi q_j q_k) = a_j h_j delta_{jk} + h_{max(j,k)} delta_{|j-k|,1}.
Diagonal (4, 9, 0, 0, ...), off-diagonal (6, h_1, h_2, ...). With Delta_k its leading k x k minor:
Delta_1 = 4, Delta_2 = 36 - 36 = 0, Delta_{k+1} = -h_{k-1}^2 Delta_{k-1} (k >= 2). Hence H_n(mu) = 0 for n even and
H_{2m+1}(mu) = (-1)^m (2 h_1 h_3 ... h_{2m-1})^2. So W_n = 0 for n even and W_{2m+1} = (-1)^m S_m^2 with

    S_m = 2^(m(2m+1)+1) h_1 h_3 ... h_{2m-1},  S_0 = 2, S_1 = 40,
    S_{m+2}S_m/S_{m+1}^2 = 16 b_{2m+2} b_{2m+3} = (8m+7)(8m+9)(8m+11)(8m+13)/((4m+3)(4m+5)^2(4m+7)).  -- claim (c)

## Step 4. kappa = xi L: claim (a)

(xi+2) kappa = nu. In the basis {1, (xi+2)q_0, ..., (xi+2)q_{n-2}} the Gram matrix of kappa is tridiagonal with
diagonal (kappa_0 = 2, (a_0+2)h_0 = 21, 2h_1, 2h_2, ...) and off-diagonal (6, h_1, h_2, ...). So Delta_1 = 2, Delta_2 = 6,
Delta_{k+1} = 2 h_{k-1} Delta_k - h_{k-1}^2 Delta_{k-1} (k >= 2). Put theta_k = 1 - eps_k/(4k-2); then b_k = theta_{k+1}(2 - theta_k)
(direct check for each parity). Claim rho_k := Delta_{k+1}/Delta_k = h_k/theta_{k+1} for k >= 1: true for k = 1 (3 = (5/2)/(5/6)), and
rho_k = h_{k-1}(2 - h_{k-1}/rho_{k-1}) = h_{k-1}(2-theta_k) = h_k/theta_{k+1}. Consequently, for k >= 2,
rho_k/rho_{k-1} = theta_k(2-theta_k) = 1 - 1/(4k-2)^2 = (4k-3)(4k-1)/(4k-2)^2, and rho_1 = 3. The sequence
4^(1-k) C(4k,2k)/C(2k,k) has the same initial value and the same ratio, so H_n(kappa) = 2 prod_{k=1}^{n-1} 4^(1-k) C(4k,2k)/C(2k,k) and

    U_n = (-1)^n 2^(2n-1) prod_{k=1}^{n-1} C(4k,2k)/C(2k,k).                                          -- claim (a)

## Step 5. L itself: claim (b)

All H_n(kappa) != 0, so kappa has monic orthogonal polynomials p_k with norms h'_0 = 2, h'_k = rho_k. Christoffel relations
between kappa and nu = (xi+2)kappa: (xi+2) q_k = p_{k+1} + c_k p_k with c_k = h_k/h'_k, and p_k = q_k + d_k q_{k-1} with
d_k = h'_k/h_{k-1}; hence xi p_k = p_{k+1} + (c_k + d_k - 2) p_k + d_k c_{k-1} p_{k-1}. Here c_0 = 3, c_k = theta_{k+1}, d_1 = 1/2, d_k = 2 - theta_k (k>=2), so
the Jacobi coefficients of kappa are

    a'_0 = 1,  a'_k = theta_{k+1} - theta_k = eps_k 2k/(4k^2-1) (k >= 1),   b'_1 = 3/2,  b'_k = (4k-3)(4k-1)/(4k-2)^2 (k >= 2).

Now xi L = kappa. In the basis {1, xi p_0, ..., xi p_{n-2}} the Gram matrix of L is tridiagonal with diagonal
(1, a'_0 h'_0, a'_1 h'_1, ...) and off-diagonal (2, h'_1, h'_2, ...): Delta'_1 = 1, Delta'_2 = -2,
Delta'_{k+1} = a'_{k-1} h'_{k-1} Delta'_k - h'_{k-1}^2 Delta'_{k-1}. Put c'_k = eps_k (4k-1)/(4k-2). Claim rho'_k := Delta'_{k+1}/Delta'_k = h'_k/c'_k (k >= 1):
true for k = 1 (-2 = 3/(-3/2)); and rho'_k = h'_{k-1}(a'_{k-1} - c'_{k-1}), where a'_{k-1} - c'_{k-1} = eps_k (4k-3)/(4k-2), and
c'_k eps_k (4k-3)/(4k-2) = b'_k, so rho'_k = h'_k/c'_k. Hence for n >= 2
rho'_n/rho'_{n-1} = b'_n c'_{n-1}/c'_n = -(4n-3)(4n-5)/((4n-2)(4n-6)), rho'_1 = -2, and
V_{n+1}/V_n = 2^(2n-1) rho'_n, i.e. V_1 = 2, V_2 = -8, (V_{n+1}/V_n)/(V_n/V_{n-1}) = -(4n-3)(4n-5)/((2n-1)(2n-3)).
The claimed product has the same two initial values and the same second ratio
(its consecutive factor ratio is (4n-3)(4n-5)/((2n-1)(2n-3)) and the sign (-1)^floor(n/2) contributes -1). So

    V_n = (-1)^floor(n/2) 2 prod_{m=1}^{n-1} 4 (4m-3)!!/((2m-3)!!(2m-1)!!).                            -- claim (b)

## Remarks

- Equivalent compact statement: the Stieltjes (S-)fraction of sum_k L(xi^k) sigma^(-k-1) has coefficients
  gamma_1 = 2, gamma_2 = -1, gamma_{2k} = eps_k (4k-3)/(4k-2) (k>=2), gamma_{2k+1} = eps_k (4k-1)/(4k-2) (k>=1); V and U are its even and odd contractions.
- Corollary (not in the claim): det[D(|i-j|)]_{N x N} = U_n W_n for N = 2n and V_{n+1} X_n / 2 for N = 2n+1; in particular it vanishes iff 4 | N.
- What is used from the literature: Gauss's continued fraction and the two DLMF closed forms. (2) was also checked numerically to 40 digits
  against both the continued fraction and mpmath's 2F1, and the resulting J-fraction of nu was checked exactly against the first 120 moments.
