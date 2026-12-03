# Short proofs for the wave-2 lemmas (S2-round, wave 2)

Notation: TH(a; a0; eps, c)_n = det[a(|i-j|) + eps*a(i+j+c)]_{0<=i,j<n}, with a(0) := a0.

## L1 (sign lemma) — candidate "alternating-sign symmetry"
Let a'(k) = (-1)^k a(k). Then TH(a'; a0; eps, c)_n = TH(a; a0; eps*(-1)^c, c)_n.
Proof. Entry (i,j) of the a'-matrix is (-1)^(i-j) a(|i-j|) + eps (-1)^(i+j+c) a(i+j+c) = (-1)^(i+j) [a(|i-j|) + eps(-1)^c a(i+j+c)].
Conjugating by diag((-1)^i) does not change the determinant. QED.
Consequence: if a(k) = 0 for all odd k then TH(a;a0;+,c) = TH(a;a0;-,c) for odd c (this is why the +H1 and -H1 determinants of
P_k(0) coincide).

## L2 (parity-block lemma) — candidate "Legendre values at 0 split into central-binomial blocks"
Let a(k) = 0 for odd k and put b(k) = a(2k). For even c = 2c',
  TH(a; a0; eps, c)_n = TH(b; a0; eps, c')_{ceil(n/2)} * TH(b; a0; eps, c'+1)_{floor(n/2)}.
Proof. The entry a(|i-j|) + eps*a(i+j+c) vanishes unless i = j (mod 2), because |i-j| and i+j+c have the parity of i+j.
Reorder rows and columns: even indices first. The matrix becomes block diagonal. For i = 2i', j = 2j' the entry is
b(|i'-j'|) + eps*b(i'+j'+c'); for i = 2i'+1, j = 2j'+1 it is b(|i'-j'|) + eps*b(i'+j'+1+c'). The same permutation is applied to
rows and columns, so the sign is +1. QED.
With a(k) = P_k(0) (Legendre), b(k) = (-1)^k C(2k,k)/4^k, and by L1 the b-blocks are the central-binomial determinants
TH(cb; a0; eps*(-1)^c'', c'') with cb(k) = C(2k,k)/4^k. The same argument applies to lower-triangular Toeplitz + Hankel matrices
of the coefficients of f(z^2), e.g. (1 - z^2)^b: they split into two blocks built from the coefficients of f(w).

## L3 (triangular trinomial determinants)
(a) det[ [z^(2i-2j+1)] (1+bz+dz^2)^(2i+1) ]_{0<=i,j<n} = b^n (2n-1)!!.
Proof. The entry vanishes for j > i (negative power of z), so the matrix is lower triangular with diagonal entries
[z^1](1+bz+dz^2)^(2i+1) = (2i+1) b. QED.
(b) det[ [z^i] (1+bz+dz^2)^(i+j) ]_{0<=i,j<n} = b^(n(n-1)/2).
Proof. Write P = 1+bz+dz^2. Column operations replace P^j by (P-1)^j = z^j (b+dz)^j (a unitriangular change of basis of the span
of 1, P, ..., P^(n-1)); the determinant is unchanged. The new entry is [z^i] P^i z^j (b+dz)^j = [z^(i-j)] P^i (b+dz)^j, which is 0
for j > i and b^j for j = i. QED.

## L4 (spanning trees of the discrete torus and of the square grid)
(a) For odd n the number of spanning trees of C_n x C_n is a perfect square; for even n it is twice a perfect square.
Proof. tau = n^(-2) * prod over (a,b) != (0,0) in (Z/n)^2 of L(a,b), L(a,b) = 4 - 2cos(2 pi a/n) - 2cos(2 pi b/n).
L(a,b) = L(-a,-b). For odd n the involution (a,b) -> (-a,-b) has no fixed point other than (0,0), so the product is H^2 with H the
product over a set of orbit representatives; H is fixed by every Galois automorphism zeta -> zeta^k (it permutes the orbits), so H
is rational, and tau = (H/n)^2 is the square of a rational number, hence of an integer. For even n the extra fixed points
(n/2,0), (0,n/2), (n/2,n/2) contribute 4*4*8 = 2 * 8^2. QED.
(b) The number of spanning trees of the n x n grid graph P_n x P_n is n times a perfect square for odd n and 2n times a perfect
square for even n.
Proof. tau = n^(-2) * prod over (a,b) != (0,0), 0 <= a,b < n, of L(a,b), L(a,b) = 4 - 2cos(pi a/n) - 2cos(pi b/n).
L(a,b) = L(b,a), so the product is Q^2 * prod_{a=1}^{n-1} L(a,a) with Q = prod_{a<b} L(a,b), which is Galois invariant, hence a
rational integer. prod_{a=1}^{n-1} L(a,a) = prod 8 sin^2(pi a/(2n)) = 8^(n-1) * n / 4^(n-1) = 2^(n-1) n, using
prod_{a=1}^{n-1} sin(pi a/(2n)) = sqrt(n)/2^(n-1). Hence tau = 2^(n-1) n (Q/n)^2. QED.
