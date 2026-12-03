# Proof of S6-0016: T(n) = 2*A006068(n) + 1 for 3-colour totalistic code 1749

Every numbered statement below is checked numerically by `verify_proof.py`
(all statements for k <= 10, i.e. all times n <= 2048; Lemma 1 exhaustively).

## Setting

Configurations are maps v: Z -> {0,1,2} with finite support. F is the global map
F(v)_j = f(v_{j-1} + v_j + v_{j+1}), f(0..6) = 0,1,2,1,0,1,2.
X_n = F^n(delta_0) is the orbit of the single cell of value 1, T(n) = sum_j X_n(j).
G(n) = A006068(n): bit i of G(n) is the XOR of the bits of n at positions >= i.

Claim: T(n) = 2 G(n) + 1 for all n >= 0.

For n = 2^k + m with 0 <= m < 2^k, bits 0..k of G(n) are the complements of those of
G(m) (and G(m) < 2^k), so G(2^k + m) = 2^(k+1) - 1 - G(m). Hence the claim is equivalent to

    (R)   T(0) = 1,   T(2^k + m) = 2^(k+2) - T(m)   for 0 <= m < 2^k.

## Elementary facts about f

(F1) f(s) = s mod 2. So v mod 2 evolves by rule 150 (sum of three neighbours mod 2),
     which is linear over F_2. Odd cells have value 1; even cells are 0 or 2.
(F2) f(6 - s) = 2 - f(s). So F commutes with the complement c(v) = 2 - v
     (applied to all of Z; background 0 becomes background 2).
(F3) F commutes with reflections of Z. X_n is symmetric, supported in [-n, n],
     X_n(+-n) = 1 (as f(1) = 1), and X_n(0) = 1 (f(1 + 2a) = 1). Put
     h(n) = sum_{j>0} X_n(j), so T(n) = 1 + 2 h(n).
(F4) Parities. Let A_m = X_m mod 2 (coefficients of (1+x+x^2)^m mod 2, centred):
     support in [-m, m], symmetric. By F_2-linearity, for a finite set P of seed positions
     F^m(sum_{p in P} delta_p) mod 2 = sum_p A_m(. - p) mod 2.
     (1+x+x^2)^(2^k) = 1 + x^(2^k) + x^(2^(k+1)) mod 2, so A_(2^k) = delta_{-2^k} + delta_0 + delta_{2^k}.
(F5) Locality. If v = a + b where the supports of a and b lie in intervals at distance
     >= 2t + 1 (seed sets at distance D >= 2t+1), then F^t(v) = F^t(a) + F^t(b) and the
     two summands have disjoint supports.

## Lemma 1 (walls)

For a cell p let tau_p(v) be v with every cell j > p replaced by 2 - v_j.
If v_p = 1 and v_{p-1} = v_{p+1} mod 2, then F(v)_p = 1 and F(tau_p v) = tau_p F(v).

Proof. Cells j < p see the same neighbourhood in v and tau_p v. Cells j > p see a
neighbourhood contained in [p, oo), on which tau_p v = 2 - v (because 2 - v_p = 1 = v_p),
so by (F2) the new value is 2 - F(v)_j. At j = p the two sums are
v_{p-1} + 1 + v_{p+1} and v_{p-1} + 1 + (2 - v_{p+1}); both are odd because
v_{p-1} + v_{p+1} is even, so both give 1. QED

The hypothesis only involves parities, and tau preserves parities, so the lemma can be
iterated along an orbit and applied to several walls at once.

Corollary 2 (persistent walls). Let P be a finite seed set, v = sum_{p in P} delta_p,
p in P, and d the distance from p to the nearest other seed. Then for 0 <= t <= d - 1,
F^t(tau_p v') = tau_p F^t(v') for every v' obtained from v by flips tau_q, q in P.

Proof. By (F4), for t <= d - 2 the cells p-1, p, p+1 of F^t(v) only receive the copy
A_t centred at p (other copies reach at most distance t <= d-2 < d-1), so the value at p
is odd (=1) and the two neighbours have the same parity A_t(1). Apply Lemma 1 for
steps t -> t+1, t = 0..d-2. QED

In words: a cell of value 1 whose two neighbours have equal parity is a wall; the
dynamics on its two sides are independent up to complementing one side.

## The induction

Write N = 2^k, and for k >= 1, H = N/2. E_M = delta_0 + delta_M is the "pair" with
spacing M. For 0 <= m < M both seeds of F^m(E_M) are still 1 (by (F4)); put

    I(M, m) = sum of F^m(E_M) over 0 < j < M,     O(M, m) = sum over j < 0 and j > M.

By reflection symmetry each side contributes O/2.

Statements (for N = 2^k):

    S(k):  X_N = 1 2^(N-1) 1 2^(N-1) 1 on [-N, N]   (ones at -N, 0, N, twos between).
    Z(k):  X_{N-1} takes only the values 0 and 1.
    PL(k): I(N, m) = O(N, m) for all 0 <= m < N.
    P(k):  F^(N-1)(E_N) takes values in {0,1} outside [0, N] and in {1,2} on 0 < j < N.
    R(k):  T(N + m) = 4N - T(m) for 0 <= m < N.

Base cases (direct): X_0 = 1, X_1 = 111, X_2 = 12121 give S(0), S(1), Z(0), Z(1);
PL(0), P(0) concern E_1 = 11 at time 0 (no interior cells, nothing outside);
R(0) is T(1) = 3 = 4 - 1.

### Step A: the pair. S(k-1), PL(k-1), P(k-1) imply PL(k), P(k)  (k >= 1, M = N = 2H)

For t <= H - 1 the two seeds do not interact ((F5), D = 2H >= 2t+1):
F^t(E_M) = X_t + X_t(. - M). So for m <= H-1, I(M,m) = 2h(m) = O(M,m).

At time H - 1 the copies occupy [-H+1, H-1] and [H+1, 3H-1], both ending in 1, with
the single empty cell H between them. So F^H(E_M) agrees with X_H on j <= H-1, with
X_H(. - M) on j >= H+1, and equals f(1+0+1) = 2 at j = H. By S(k-1):

    F^H(E_M) = ones at -H, 0, 2H, 3H and twos at all other cells of [-H, 3H]
             = tau_{-H} tau_{3H} (S_4),   S_4 = delta_{-H} + delta_0 + delta_{2H} + delta_{3H}.

In S_4 the walls -H and 3H have d = H, so by Corollary 2, for 0 <= m' <= H-1,

    F^(H+m')(E_M) = complement on (-H, 3H) of F^m'(S_4),

and by (F5) (the two halves of S_4 are at distance 2H >= 2m'+1)
F^m'(S_4) = F^m'(E_H)(. + H) + F^m'(E_H)(. - 2H), with disjoint supports; the left
pair lives in [-2H+1, H-1], the right pair in [H+1, 4H-1].

Counting (cells 0 and 2H are 1):
  * interior 0 < j < 2H: all 2H - 1 cells are complemented and carry the right
    outside of the left pair and the left outside of the right pair:
    I(M, H+m') = 2(2H-1) - O(H, m').
  * j < 0: outside of the left pair on j < -H (O(H,m')/2), the wall -H (1), and the
    complemented interior of the left pair (2(H-1) - I(H,m')). Doubling,
    O(M, H+m') = O(H,m') + 4H - 2 - 2 I(H,m').
By PL(k-1), I(H,m') = O(H,m'), so both equal 4H - 2 - O(H,m'). This is PL(k).

For P(k) take m' = H-1: on j < -H the values are those outside a pair E_H at time H-1,
in {0,1} by P(k-1); on -H < j < 0 they are complements of interior values, 2 - {1,2} = {0,1};
on 0 < j < 2H they are complements of outside values or of untouched background 0,
hence in {1,2}. With the reflection, this is P(k).

### Step B: the single seed. S(k), S(k-1), PL(k-1), R(k-1) imply R(k)  (k >= 1)

By S(k), X_N = tau_{-N} tau_N (W_0) with W_0 = delta_{-N} + delta_0 + delta_N. The walls
+-N have d = N, so by Corollary 2, for 0 <= m <= N-1,

    X_{N+m} = complement on (-N, N) of F^m(W_0)        (cell N itself is 1).      (*)

Case m <= H-1. By (F5), F^m(W_0) is three disjoint copies of X_m. Then
T(N+m) = (h+1) + [2(2N-1) - (h + T(m) + h)] + (1+h) = 4N - T(m), h = h(m), T(m) = 1+2h.

Case m = H + m', 0 <= m' <= H-1. As in Step A, at time H-1 the three copies of X_{H-1}
are separated by single empty cells at +-H, which become 2. With S(k-1):

    F^H(W_0) = ones at -3H, -2H, 0, 2H, 3H, twos elsewhere on [-3H, 3H]
             = tau_{-3H} tau_{3H} (S_5),  S_5 = delta_{-3H} + delta_{-2H} + delta_0 + delta_{2H} + delta_{3H}.

Walls +-3H of S_5 have d = H; Corollary 2 and (*) give, for m' <= H-1,

    X_{3H+m'} = complement on (-3H,-2H) and on (2H,3H) of F^m'(S_5),

and by (F5) (distance 2H >= 2m'+1 between the groups)
F^m'(S_5) = F^m'(E_H)(. + 3H) + X_m' + F^m'(E_H)(. - 2H), disjoint supports.
Each outer pair has its interior complemented and its outside untouched, so it
contributes O(H,m') + 2 + 2(H-1) - I(H,m') = 2H by PL(k-1). Hence

    T(3H + m') = T(m') + 4H.

By R(k-1), T(m') = 4H - T(H+m'), so T(N + m) = 8H - T(H + m') = 4N - T(m). This is R(k).

### Step C: S(k), S(k-1), Z(k-1), P(k-1) imply Z(k+1) and S(k+1)  (k >= 1)

Take m' = H-1 in the description of X_{3H+m'} above; 3H + H - 1 = 2N - 1. The centre
piece is X_{H-1}, values in {0,1} by Z(k-1). The outer pairs are F^(H-1)(E_H): outside
values in {0,1}, interior values in {1,2} which are complemented to {0,1} (P(k-1)).
All other cells are 0. So X_{2N-1} has no 2: Z(k+1).

Then X_{2N-1} equals its parity pattern A_{2N-1} = a, and (1+x+x^2) a = 1 + x^(2N) + x^(4N)
mod 2. Indexing a from its left end, a_0 = a_1 = 1 and a_i = a_{i-1} + a_{i-2} for
2 <= i < 2N, so a = 1,1,0,1,1,0,... on indices 0..2N-1 (zeros isolated), the centre
a_{2N-1} = 1, and the right half is the mirror image. Hence no window of three
consecutive cells meeting [-(2N-1), 2N-1] is all zero. A cell j of X_{2N} with
|j| <= 2N, j not in {-2N, 0, 2N}, is even by (F4), so its window contains 0 or 2 ones,
hence exactly 2, and its value is f(2) = 2. The cells -2N, 0, 2N are odd, i.e. 1.
This is S(k+1).

### Order of the induction

Bases: S(0), S(1), Z(0), Z(1), PL(0), P(0), R(0).
For k = 1, 2, 3, ...: Step A gives PL(k), P(k) from level k-1 (and S(k-1));
Step B gives R(k); Step C gives Z(k+1), S(k+1). All hypotheses are of lower level or
already established at level k. Hence R(k) holds for all k, which is (R), and the
claim T(n) = 2*A006068(n) + 1 follows.  QED

## By-products (all checked numerically)

* X_{2^k} = 1 2...2 1 2...2 1 and X_{2^k - 1} is the 0/1 pattern 11.11.11...1...11.11.11.
* T(3*2^(k-1) + m') = 2^(k+1) + T(m') for m' < 2^(k-1).
* The "pair" 1 2^(M-1) 1 (M a power of 2) has constant total 2M for M - 1 steps.
* Number of cells equal to 1 at step n is A071053(n) (rule 150); the number of cells
  equal to 2 is therefore (2*A006068(n) + 1 - A071053(n)) / 2.

## Size and nature of the proof

Elementary (parity = rule 150, the symmetry v -> 2 - v, and a "wall" lemma), but not a
one-liner: a five-statement simultaneous induction with a two-level collision analysis,
about a page and a half. The rule is not additive (it is the Z_4-linear rule followed by
the fold 3 -> 1, and the fold does not commute with it); the wall lemma is what replaces
linearity.
