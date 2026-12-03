# Proof: v_2( sum_k C(n,k)^(2m) ) = s_2(n) for all m >= 1, n >= 0

Independent of the literature proof (Beluhov, arXiv:2506.12789, Prop. 3, uses "abacus types" and finite
automata). Length: about one page. Tools: Legendre's formula, Kummer's carry rule, one induction.
Every step is checked numerically by `verify_proof.py` (output at the end).

Notation. s = s_2(n). O(N) = product of the odd integers j <= N (O(0) = 1). h(N) = O(N)^2.
x^(i) = floor(x / 2^i).

## 0. Factorisation of a binomial coefficient

N! = 2^(floor(N/2)) * floor(N/2)! * O(N), hence N! = 2^(v_2(N!)) * prod_{i>=0} O(N^(i)). With r = n - k,

    C(n,k) = 2^(c(k)) * prod_{i>=0} O(n^(i)) / ( O(k^(i)) O(r^(i)) ),

where c(k) = number of carries in the binary addition k + r = n (Kummer). So

    C(n,k)^(2m) = 4^(m c(k)) * U(k)^m,   U(k) = prod_i h(n^(i)) / ( h(k^(i)) h(r^(i)) ).      (1)

## 1. The ring R and the class 1 + 2R

Fix a cube {0,1}^f with coordinates x_1..x_f and put y_i = 2 x_i. Let R be the set of functions
{0,1}^f -> Z_2 of the form P(y_1,..,y_f) with P a polynomial with coefficients in Z_2. Because
y_i^2 = 2 y_i, R is the Z_2-span of the multilinear monomials y^T = prod_{i in T} y_i; it is a ring, and a
finitely generated (hence 2-adically closed) Z_2-module.

(a) 1 + 2R is a group under multiplication: products are clear, and (1+2ρ)^(-1) = sum_j (-2ρ)^j converges in R.
    In particular F in 1+2R implies F^m in 1+2R for every integer m.
(b) R is stable under the substitutions x_i -> 1 - x_i (y_i -> 2 - y_i), x_i -> 0, x_i -> 1, and under
    renaming or forgetting coordinates.
(c) Every function g: {0,1}^L -> Z_2 has 2^L g in R. Indeed g = sum_T a_T x^T with a_T in Z_2 (Moebius
    inversion on the cube), and x^T = 2^(-|T|) y^T. Moreover 2^(L-1) g is in R as soon as the top
    coefficient a_[L] = sum_x (-1)^(L-|x|) g(x) is even.
(d) If F is in 1 + 2R then sum over the cube of F is == 2^f (mod 2^(f+1)).
    Proof: F = 1 + 2 sum_T b_T y^T, and sum over the cube of y^T is 2^|T| * 2^(f-|T|) = 2^f.
    So the sum is 2^f (1 + 2 sum_T b_T).

## 2. Lemma H: N -> h(N) = O(N)^2, as a function of the binary digits of N, lies in 1 + 2R

Claim for N < 2^(L+1), as a function of (x_0,..,x_L), by induction on L.

Base L <= 1: h(0) = h(1) = h(2) = 1, h(3) = 9, so h = 1 + 8 x_0 x_1 = 1 + 2 y_0 y_1.

Step, L >= 2. Write N = x_L 2^L + N' with N' < 2^L. The odd numbers <= 2^L + N' are the odd numbers
below 2^L and the numbers 2^L + j with j odd, j <= N'. Hence

    h(N) = h(N') * Q(N')^(x_L),   Q(N') = h(2^L) * prod_{j odd, j <= N'} (1 + 2^L / j)^2.

It suffices to show Q in 1 + 4R (as a function of x_0..x_(L-1)), because then
Q^(x_L) = 1 + x_L (Q - 1) = 1 + y_L (Q-1)/2 is in 1 + 2R, and 1 + 2R is closed under products.

h(2^L) is an odd square, so it is in 1 + 8 Z_2. Write (1 + 2^L/j)^2 = 1 + 2^(L+1) u_j with
u_j = 1/j + 2^(L-1)/j^2 in Z_2, u_j odd (L >= 2). Then

    prod_{j odd <= N'} (1 + 2^(L+1) u_j) = sum_{t>=0} 2^((L+1)t) e_t(N'),

with e_t(N') the t-th elementary symmetric function of the u_j, a Z_2-valued function of L bits.
* t >= 2: by (c), 2^((L+1)t) e_t is in 2^((L+1)t - L) R, inside 2^(L+2) R, inside 4R.
* t = 1: 2^(L+1) e_1 = 4 * 2^(L-1) e_1, and by (c) 2^(L-1) e_1 is in R provided the top Moebius
  coefficient of e_1 is even. Modulo 2 that coefficient is sum_{N' < 2^L} e_1(N'), and
  e_1(N') == #{j odd, j <= N'} = ceil(N'/2) (mod 2), which is odd exactly for N' == 1, 2 (mod 4):
  2^(L-1) values of N', an even number since L >= 2.
So the product is in 1 + 4R, and so is Q. QED.

(For odd powers the lemma is false: O(N) on two bits takes the values 1,1,1,3, which is 1 + 2 x_0 x_1,
not in 1 + 2R. This is exactly where odd exponents break.)

## 3. Carry classes

Group the k in [0,n] by the carry sequence c = (c_0, c_1, ...) of k + (n-k) = n. At digit i, with carry-in
c_(i-1) and carry-out c_i, the pair (k_i, r_i) must satisfy k_i + r_i + c_(i-1) = n_i + 2 c_i:

    n_i  in  out   (k_i, r_i)
    0    0   0     (0,0)            forced
    0    0   1     (1,1)            forced
    0    1   1     (0,1) or (1,0)   free
    0    1   0     impossible
    1    0   0     (0,1) or (1,0)   free
    1    0   1     impossible
    1    1   0     (0,0)            forced
    1    1   1     (1,1)            forced

So a carry class is a cube {0,1}^(f(c)), f(c) = number of free positions, and on it every binary digit of k
and of r = n-k is one of: a constant, a coordinate x, or 1 - x (distinct positions use distinct
coordinates). By Lemma H and (b), each h(k^(i)) and h(r^(i)) is in 1 + 2R on this cube; h(n^(i)) is an odd
square constant. By (a), U and U^m are in 1 + 2R. By (d) and (1):

    sum_{k in class c} C(n,k)^(2m) = 4^(m|c|) * 2^(f(c)) * (odd),   |c| = number of carries.      (2)

Class c = 0 (no carries, i.e. the odd entries): f = s, so its sum is 2^s * odd.

Class c != 0: the carry sequence is a disjoint union of runs. A run starts at a position i with n_i = 0
(in 0, out 1), passes through positions with in = out = 1, and ends at a position j > i with n_j = 1
(in 1, out 0); it has l = j - i >= 1 carries. Let z = number of zeros of n strictly between i and j.
Inside [i, j] the run has z free positions, while n has 1 + (l - 1 - z) = l - z ones there (all of them
forced). Outside the runs, the free positions are exactly the ones of n. Therefore

    f(c) = s + sum_runs (2z - l),    2m|c| + f(c) - s = sum_runs ( (2m-1) l + 2z ) >= 2m - 1 >= 1.

So by (2) every class c != 0 contributes a multiple of 2^(s+1), and

    sum_k C(n,k)^(2m) == 2^s  (mod 2^(s+1)).      QED

## Remarks

* m >= 1 is used only in the last inequality. For m = 0 the sum is n + 1.
* The proof gives more: the odd entries alone sum to 2^s * odd and the even entries alone to a multiple
  of 2^(s+1); the same holds with C(n,k)^(2m) replaced by 4^(m c(k)) U(k)^a for any integer a.
* Not proved here: the odd-exponent statement (v_2 >= s with equality iff n has no two adjacent 1s);
  that is in Beluhov's Prop. 3 and agrees with my numbers.

## Numerical check of each step (`verify_proof.py`)

    step 0 (Legendre/Kummer factorisation) ok for n<80
    Lemma H ok for L<= 13                         (all Moebius coefficients a_T of h on 14 bits: v_2 >= |T|+1)
    O(N)^1 in 1+2R on 4 bits? False   O(N)^3? False
    induction step Q_L in 1+4R ok for 2<=L< 13
    carry-class statement ok for n<700, m in 1,2,3,5   (class sums have valuation exactly 2m|c|+f(c); >= s+1 if c != 0)
    U=(odd part)^2 in 1+2R on every carry class, n<260
