# Short lemmas

**invol21: det[I(2i+j)]_{0<=i,j<n} = prod_{k<n} 2^k k!  (I = involution numbers 1,1,2,4,10,26,...).**
I(m) are the moments of the normal law N(1,1); the monic orthogonal polynomials are He_k(x-1) and x^m = sum_k L(m,k) He_k(x-1)
with L(m,k) = C(m,k) I(m-k).  Since a(2i+j) = <x^(2i), x^j>, det[I(2i+j)] = det[I(i+j)] * det[L(2i,k)]_{i,k<n} = prod k! * det[L(2i,k)].
Now L(2i,k) = (2i)!/k! * c(2i-k), c(m) = I(m)/m! = [x^m] exp(x + x^2/2).  det[c(2i-k)] is the Jacobi–Trudi determinant of the
staircase partition delta_n = (n-1,...,1,0) in the specialisation h_m = c(m), i.e. p_1 = p_2 = 1, p_k = 0 (k>=3).  The staircase
is a 2-core, so by Murnaghan–Nakayama chi^delta vanishes on every cycle type containing a 2-cycle; hence
s_delta = f^delta / N! = 1/prod(hooks of delta_n), independent of p_2.  Therefore det[L(2i,k)] = prod (2i)!/(i! (2i-1)!!) = 2^(n(n-1)/2).
(More generally the same holds for N(c,1): the factor is (2c)^(n(n-1)/2).)  Checked for n <= 40 in `misc_checks.py`.

**toeplitz_split: symmetric Toeplitz determinants split into Toeplitz+-Hankel determinants.**
Let T_N = [a(|i-j|)]_{0<=i,j<N}.  T_N commutes with the flip J.  For N = 2n, in the basis (e_{n-1-k} +- e_{n+k})/sqrt 2 (k = 0..n-1)
T is block diagonal with blocks [a(|k-l|) +- a(k+l+1)], so T_{2n} = det[a(|k-l|)+a(k+l+1)] det[a(|k-l|)-a(k+l+1)].
For N = 2n+1, with e_n, (e_{n-k} + e_{n+k})/sqrt 2 (k=1..n) and (e_{n-k} - e_{n+k})/sqrt 2: the symmetric block is, after rescaling the
first basis vector, [a(|k-l|)+a(k+l)]_{0<=k,l<=n} with determinant divided by 2, the antisymmetric block is [a(|k-l|)-a(k+l+2)]_{0<=k,l<n}.
So T_{2n+1} = (1/2) det[a(|k-l|)+a(k+l)]_{n+1} det[a(|k-l|)-a(k+l+2)]_{n}.  (Checked numerically for Delannoy numbers, n <= 130.)

**holey_aztec: M(AD(n)) M(AD(n) minus central 2x2 block) = 2 M(AD(n) minus a central domino)^2.**
Kuo's graphical condensation (Kuo 2004, Thm 2.1/2.3 form for four vertices a,b,c,d appearing in cyclic order on one face, a,c in
one colour class, b,d in the other): M(G) M(G-{a,b,c,d}) = M(G-{a,b}) M(G-{c,d}) + M(G-{a,d}) M(G-{b,c}).
Take G = the dual graph of AD(n) and a,b,c,d the four central cells (they bound the central face).  The quarter-turn symmetry of
AD(n) maps the four central dominoes to each other, so all four numbers on the right are equal.  Checked n <= 28.

**hmax: det[a(max(i,j))]_{0<=i,j<n} = a(n-1) prod_{i=0}^{n-2} (a(i)-a(i+1)).**  Subtract row i+1 from row i (i = 0..n-2): the matrix
becomes upper triangular with diagonal a(i)-a(i+1) and last entry a(n-1).

**vandermonde: det[(2i+j)!] = prod_i (2i)! prod_{i<j} (2j-2i);  det[(2(2i+j)-1)!!] similarly.**  (x+j)! = x! (x+1)_j and (x+1)_j is a monic
polynomial of degree j in x, so det[(x_i+j)!] = prod x_i! prod_{i<j}(x_j-x_i).  For double factorials use Gamma(x+j+1/2).
