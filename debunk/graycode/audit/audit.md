# Audit of `debunk/graycode/proof.md` (T(n) = 2*A006068(n) + 1 for totalistic code 1749)

## Summary verdict

SOUND

I was told to assume the proof contains an error and I did not find one. Every statement
in the proof is true as stated, every hypothesis is available where it is used (all
range checks at t = d-1, m = H-1, m = N-1, m = 0, k = 0, 1 come out exactly right, with no
slack and no overrun), the simultaneous induction is well founded, and (R) does imply
the claim. What I did find is one wording inconsistency (W1) and five places where the
text is terse but correct (T1-T5); for each I give the expanded argument below. None of
them repairs a false statement or a non-sequitur. All intermediate claims were also
confirmed by an independent simulator for every k <= 12 (all times n <= 8192 for the
structural identities, n <= 65536 for the final formula), and the claimed parameter
ranges turned out to be sharp: one step past each claimed range the identities do fail
for some k, and the proof never uses them there.

## Step-by-step notes

Line numbers refer to `proof.md`.

**L8-11 Setting.** W1: configurations are declared to have finite support, but
`tau_p v` (L39) and `c(v)` (L24-25) have background 2. L25 itself says "background 0
becomes background 2", so the intent is clear; F is given by the same local formula on
all of {0,1,2}^Z. Wording only. (All sums T, I, O are taken over configurations that
really are finitely supported, because every complement that is finally used is on a
bounded interval.)

**L15-18 Reduction to (R).** Correct. For i <= k bit i of G(2^k+m) is 1 XOR (bit i of
G(m)); G(m) has no bit at positions >= k because m < 2^k; so G(2^k+m) = (2^(k+1)-1) - G(m),
and 2G+1 satisfies T(2^k+m) = 2^(k+2) - T(m), T(0) = 1. (R) for all k >= 0, 0 <= m < 2^k
covers every n >= 1 exactly once and determines T. Checked: k = 0, m = 0 gives T(1) = 3.

**L22-23 (F1), L24-25 (F2).** Checked on all seven values of s. Correct.

**L26-28 (F3).** Correct. X_n(n) = f(0+0+X_{n-1}(n-1)) = f(1) = 1; X_n(0) =
f(2a + X_{n-1}(0)) = f(2a+1) = 1 by induction, a = X_{n-1}(1) in {0,1,2}.

**L29-32 (F4).** Correct (Frobenius for (1+x+x^2)^(2^k) mod 2).

**L33-35 (F5).** T1: stated without proof, and "distance" is not defined (gap between
the two intervals, i.e. min supp(b) - max supp(a)). With that reading it is true and
the threshold 2t+1 is exactly sharp (at gap 2t the two supports touch/overlap in every
random test). Used at L86, L100, L125 and L138, each time with gap 2H and
t <= H-1, i.e. 2t+1 <= 2H-1: inside the true range. L125 and L138 apply it to three
groups, which is two applications. Proof supplied below.

**L39-46 Lemma 1.** Correct and complete. Holds for arbitrary v: Z -> {0,1,2} (no finite
support needed). The parity hypothesis is needed: without it the centre sum is even, so
F(v)_p = 1 fails (all 8424 such cases in the exhaustive enumeration).

**L48-49 remark.** T2: correct, but it is carrying three unstated facts that the later
steps rely on: (a) F^t(v') = F^t(v) mod 2 whenever v' = v mod 2 (from F1); (b) the taus
commute and tau_p tau_q (p < q) is the complement on the half-open interval (p, q];
(c) that is the complement on the open interval (p, q) exactly when cell q has value 1.
Expanded below.

**L51-58 Corollary 2.** Statement true (exhaustive test over all seed sets inside
{0..10}). The range is right: copies centred at q, |q-p| >= d, reach p+-1 only when
t >= d-1, so Lemma 1's hypothesis holds at times 0..d-2 and gives commutation at times
0..d-1. T3: the proof verifies the hypothesis for F^t(v), while Lemma 1 is applied to
F^t(v'); this is fact (a) above. Also the corollary does not *state* that the wall cell
keeps value 1 for t <= d-1, although that is used at L98 ((-H,3H) instead of (-H,3H]),
L108 ("the wall -H (1)"), L123 ("cell N itself is 1") and L136. It follows in one line
from (F4) (and for the pair seeds it is stated separately at L66). Strengthened
statement and proof below. Not always tight at t = d (the commutation survives one
more step in 28196 of the 45012 finite-d cases), which is harmless.

**L65-70 definitions of I, O.** "Both seeds are still 1 for m < M": parity at 0 is
A_m(0) + A_m(-M) = 1 + 0 for m < M. Correct and sharp (at m = M the seeds are 0 or 2).
O/2 per side: F^m(E_M) is symmetric about M/2. Correct.

**L72-82 statements and base cases.** S(0): X_1 = 111. S(1): X_2 = 12121. Z(0): X_0 = 1.
Z(1): X_1 = 111. PL(0): m = 0 only, I = O = 0. P(0): time 0, E_1 = 11. R(0): T(1) = 3.
All correct; these are exactly the seven bases the induction needs.

**L84-116 Step A.**
- L86-87: F5 with gap 2H, t <= H-1. Right half of the left copy lies in [1, H-1] inside
  (0, M). I = 2h(m) = O. Correct.
- L89-94: at time H-1 the copies are [-H+1, H-1] and [H+1, 3H-1] with ends 1 (F3) and
  cell H empty; F^H is as stated; equals tau_{-H} tau_{3H}(S_4) (complement on (-H, 3H],
  S_4(3H) = 1). Checked by hand for k = 1 (E_2 -> 1 1 2 1 1).
- L96-98: Cor 2 at walls -H (nearest seed 0) and 3H (nearest seed 2H), d = H,
  m' <= H-1 = d-1: exactly the allowed range. Uses the two-walls form (v' = tau_{3H} S_4).
- L100-102: F5, gap between {-H,0} and {2H,3H} is 2H >= 2m'+1. Supports as stated.
- L104-111: arithmetic re-derived; both counts are right. Cells 0 and 2H are 1 because
  they are pair seeds (L66) and the complement fixes 1.
- L113-116: region by region, correct. Cell -H (=1) and cell H (untouched background,
  complemented to 2) are covered.
- Only PL(k-1), P(k-1), S(k-1) are used. Correct as labelled.

**L118-145 Step B.**
- L120-123 (*): d = N for walls +-N of W_0, m <= N-1. Correct.
- L125-126: F5 twice, gap N = 2H >= 2m+1 iff m <= H-1. Bookkeeping re-derived:
  (h+1) + [2(2N-1) - (2h + T(m))] + (1+h) = 4N - T(m). Correct.
- L128-132: copies at time H-1 are [-3H+1,-H-1], [-H+1,H-1], [H+1,3H-1]; cells +-H
  become f(1+0+1) = 2. Correct, including k = 1 (1 1 2 1 2 1 1).
- L134-136: T4, the densest line of the proof ("Corollary 2 and (*) give"). It is a
  composition of two complements; correct; expanded below.
- L138-143: gap 2H between the three groups; each outer pair contributes
  O + 2 + 2(H-1) - I = 2H by PL(k-1) (the "+2" are the pair seeds, value 1 by L66).
  Correct.
- L145: R(k-1) is used for m' < H, which is its range. 4H + 4H - T(H+m') = 4N - T(m).
- The two cases cover 0 <= m <= N-1 exactly.

**L147-161 Step C.**
- L149-152: uses the description at L136 with m' = H-1 (allowed), Z(k-1) for the
  centre, P(k-1) for the pairs. That description depends only on S(k), S(k-1),
  Cor 2, F5, not on PL or R, so the listed hypotheses suffice.
- L154-160: T5, the junction of the two mirrored halves is not spelled out. Correct;
  expanded below.

**L163-169 order of the induction.** Dependency table (level of each hypothesis):

| derived | from |
|---|---|
| PL(k), P(k) (Step A, k >= 1) | S(k-1), PL(k-1), P(k-1) |
| R(k) (Step B, k >= 1) | S(k), S(k-1), PL(k-1), R(k-1) |
| Z(k+1), S(k+1) (Step C, k >= 1) | S(k), S(k-1), Z(k-1), P(k-1) |

Processing k = 1, 2, 3, ... in the order A, B, C: S(k) is a base (k = 1) or was produced
by Step C at level k-1; Z(k-1) is a base (k = 1, 2) or was produced by Step C at level
k-2; everything else is at level k-1. No statement is used before it is established,
and no statement at level k depends on itself. Well founded.

**L171-177 by-products.** All consistent with the proof and numerically true.
"11.11.11...1...11.11.11" is schematic (the centre is "11.1.11" or "11.111.11" according
to 2N-1 mod 3). The pair total 2M and PL are special to M a power of two (see checks).

**L181-185 remark on Z_4.** f(s) = fold(s mod 4) is true. Not part of the proof.

## Gaps and fixes

No gap in the sense of a step that does not follow. One wording erratum and five
expansions:

**W1 (L8).** Replace "with finite support" by: "Configurations are maps v: Z -> {0,1,2};
F is defined on all of them. X_n and all orbits of finite seed sets have finite support;
complements on a half-line have background 2 on that side (f(6) = 2, so the background
is stationary)."

**T1 (F5, L33-35), proof.** Let supp(a) lie in (-oo, alpha], supp(b) in [beta, +oo) with
beta - alpha >= 2t+1. Claim: for 0 <= s <= t, F^s(a+b) = F^s(a) + F^s(b), with
supp F^s(a) in (-oo, alpha+s] and supp F^s(b) in [beta-s, +oo). Induction on s; s = 0 is
the hypothesis. Let s <= t-1 and write a' = F^s(a), b' = F^s(b). The support bounds for
s+1 follow from f(0) = 0. A cell j <= beta-s-2 has its whole window in (-oo, beta-s-1],
where b' = 0, so F(a'+b')_j = F(a')_j and F(b')_j = f(0) = 0. A cell j >= alpha+s+2 has its
window in [alpha+s+1, +oo), where a' = 0, so F(a'+b')_j = F(b')_j and F(a')_j = 0. Every
integer j satisfies one of the two conditions because alpha+s+2 <= beta-s-1, i.e.
beta-alpha >= 2s+3, which holds since 2s+3 <= 2t+1. At time t the supports are disjoint
because alpha+t < beta-t. For three groups apply this twice. (Sharp: at gap 2t the
supports are no longer disjoint.)

**T2 (L48-49), expansion.** (a) By (F1), (F(v))_j mod 2 = v_{j-1}+v_j+v_{j+1} mod 2, so
the parity pattern evolves autonomously: v' = v mod 2 implies F^t(v') = F^t(v) mod 2 for
all t. tau_q changes no parity. (b) tau_p and tau_q commute, and for p < q the cells
j > q are complemented twice, so tau_p tau_q is the complement on (p, q]. (c) If cell q
has value 1 it is fixed by the complement, so tau_p tau_q is then the complement on the
open interval (p, q).

**T3 (Corollary 2), strengthened statement and proof.** Let P be a finite seed set,
v = sum_{q in P} delta_q, p in P, d the distance from p to the nearest other seed
(d = oo if none), and v' any configuration with v' = v mod 2 (in particular any image of
v under flips tau_q). Then for 0 <= t <= d-1:
(i) F^t(v')_p = 1, and (ii) F^t(tau_p v') = tau_p F^t(v').

Proof. By T2(a) and (F4), F^t(v') = sum_q A_t(. - q) mod 2, and A_t(. - q) is supported
in [q-t, q+t]. For q != p, |q-p| >= d. If t <= d-1 none of these copies reaches p, so
the parity at p is A_t(0) = 1 (F3) and the value, being odd, is 1: this is (i). If
t <= d-2 none reaches p-1 or p+1 either, so the parities there are A_t(-1) = A_t(1)
(symmetry). Hence w = F^t(v') satisfies the hypothesis of Lemma 1 at p for every
t <= d-2. (ii) by induction: t = 0 is trivial; if (ii) holds at t <= d-2 then
F^(t+1)(tau_p v') = F(tau_p F^t(v')) = tau_p F(F^t(v')) by Lemma 1. QED

Several walls: if p_1 < ... < p_r are seeds with distances d_1..d_r and
t <= min d_i - 1, then F^t(tau_{p_1}...tau_{p_r} v) = tau_{p_1}...tau_{p_r} F^t(v): apply
(ii) to p_1 with v' = tau_{p_2}...tau_{p_r} v, then to p_2, and so on. With r = 2 and
(i) at p_2, T2(c) turns this into "complement on the open interval (p_1, p_2)".

**T4 (L134-136), expansion.** By S(k) and T2, X_N = tau_{-N} tau_N W_0, and by T3 with
d = N, X_{N+m} = tau_{-N} tau_N F^m(W_0) for m <= N-1. Take m = H + m', m' <= H-1.
F^m(W_0) = F^{m'}(F^H(W_0)) = F^{m'}(tau_{-3H} tau_{3H} S_5) = tau_{-3H} tau_{3H} F^{m'}(S_5)
by T3 applied to the seed set S_5 (walls +-3H, d = H, m' <= d-1). Therefore
X_{3H+m'} = tau_{-2H} tau_{2H} tau_{-3H} tau_{3H} F^{m'}(S_5): the complement on
(-2H, 2H] composed with the complement on (-3H, 3H], i.e. the complement on
(-3H, -2H] and (2H, 3H] (cells in (-2H, 2H] are complemented twice). By T3(i) applied
to the seeds -2H and 3H of S_5 (each has d = H > m') these two cells are 1, so the
closed ends can be dropped: complement on (-3H, -2H) and on (2H, 3H). This is L136.

**T5 (L154-160), expansion.** Index a = X_{2N-1} from the left end: a_i is the cell
i-(2N-1), 0 <= i <= 4N-2. The coefficient of x^i in (1+x+x^2)a is a_i+a_{i-1}+a_{i-2}
and vanishes mod 2 for 1 <= i <= 2N-1, with value 1 at i = 0. So a_0 = a_1 = 1 and
a_i = a_{i-1}+a_{i-2} for 2 <= i <= 2N-1: a_i = 0 exactly when i = 2 mod 3, for
0 <= i <= 2N-1. The centre is i = 2N-1; 2N is a power of two, so 2N-1 is 0 or 1 mod 3
and a_{2N-1} = 1 (also by F3). By symmetry a_{2N-1+r} = a_{2N-1-r}. Two adjacent zeros
would have to lie both in the left half, both in the right half, or straddle the
centre; the first two are excluded by the period-3 pattern and the third by
a_{2N-1} = 1. So zeros are isolated on the whole support, and a_0 = a_{4N-2} = 1. A
window {j-1, j, j+1} with |j| <= 2N meets the support; if it lies inside the support it
contains a 1 because zeros are isolated; if it sticks out it contains an end cell,
which is 1. Since X_{2N-1} is 0/1-valued, the window sum is the number of ones, which is
between 1 and 3 and, for j not in {-2N, 0, 2N}, even by (F4): it is 2 and the new value
is f(2) = 2. At j in {-2N, 0, 2N} the parity is odd, value 1. Outside [-2N, 2N] the
value is 0. This is S(k+1).

## Independent numerical checks

Script: `debunk/graycode/audit/audit_checks.py` (own code; numpy simulator with constant
backgrounds on both sides, so half-line complements are simulated literally;
cross-checked against a second, dict-based simulator written separately; nothing
imported from the project). Run `audit_checks.py 12 16`: 45 checks, 0 failures, 95 s on
one core. Log: `audit/checks_K12.log`, machine-readable: `audit/checks_K12.json`.
Self-test of the checker: with one entry of f altered (`AUDIT_MUTATE=rule`) 22 of the
checks fail, so the checks are not vacuous.

| what | how far | result |
|---|---|---|
| T(n) = 2G(n)+1 | all n <= 65536 | holds |
| G(2^k+m) = 2^(k+1)-1-G(m), G(m) < 2^k; (R) alone reproduces 2G+1 | k <= 14 exhaustive, n < 65536 | holds |
| F1, F2 | all s | holds |
| F3 (symmetry, support, ends and centre = 1, T = 1+2h) | all n <= 8192 | holds |
| F4 (X_n mod 2 = separate rule-150 run; A_(2^k)) | n <= 8192, k <= 13 | holds |
| F5, arbitrary a, b with values 0..2, gap 2t+1 and 2t+2, t <= 9 | 4000 random pairs | holds; at gap 2t fails in 3584/3584 |
| Lemma 1 | exhaustive: all 3^7 windows x 4 backgrounds x all wall positions, 11988 cases | holds; in the 8424 cases without the parity hypothesis F(v)_p = 1 fails |
| Corollary 2, t <= d-1 | exhaustive: every seed set inside {0..10}, every wall, 4 flip patterns (45056 cases); plus 4000 random sets with gaps <= 40, random flips, half with arbitrary same-parity v' | holds |
| S(k), Z(k) | k <= 13 | holds; among n <= 1024, X_n is 0/1-valued exactly for n = 2^k - 1 |
| PL(k), P(k), R(k), pair seeds = 1, mirror symmetry | k <= 12, every m < N | holds |
| Step A: F^t(E_M) = X_t + X_t(.-M) for t <= H-1; F^H(E_M) explicit = tau tau S_4; F^(H+m')(E_M) = complement on (-H,3H) of F^m'(S_4); S_4 orbit = two disjoint E_H orbits with the stated supports; both counting formulas; P(k) region by region | k = 1..12, every m' <= H-1, full configurations compared | holds |
| Step B: (*); three disjoint copies for m <= H-1; bookkeeping; F^H(W_0) explicit = tau tau S_5; F^(H+m')(W_0) = complement on (-3H,3H) of F^m'(S_5); X_(3H+m') formula; S_5 orbit = E_H + X_m' + E_H disjoint; outer pair contributes 2H; T(3H+m') = T(m')+4H | k = 1..12, every m <= N-1 / m' <= H-1 | holds |
| Lemma 1 hypothesis at every wall actually used (S_4, W_0, S_5) for t <= d-2, wall value 1 for t <= d-1 | k = 1..12 | holds |
| Step C: X_(2N-1) 0/1-valued, equal to the (1,1,0)-periodic pattern mirrored, centre 1, (1+x+x^2)a = 1+x^(2N)+x^(4N); no zero window meeting the support; X_(2N) | k = 1..12 | holds |
| By-products: T(3*2^(k-1)+m') = 2^(k+1)+T(m') (k < 16); #ones = first 32 terms of A071053 | | holds |

Boundary and generality probes (things the proof does not claim):

- One step past the claimed ranges: the Step A wall identity at m' = H fails for even k
  (2..12) and happens to hold for odd k; (*) at m = N fails for odd k and happens to
  hold for even k; the pair seeds at m = M are 2 (k even) or 0 (k odd). So the ranges
  m' <= H-1, m <= N-1, m < M cannot be extended, and the proof uses exactly them.
- PL (I = O for all m < M), the P-type statement, and "pair 1 2^(M-1) 1 has total 2M
  for M-1 steps" hold, among spacings M <= 96, exactly for M in {1,2,4,8,16,32,64}. They
  are false for other spacings. The proof only invokes them for M = 2^k and
  H = 2^(k-1), so it does not lean on a false generalisation.
- F5 and Corollary 2 are true in the generality stated (arbitrary a, b; arbitrary
  finite seed sets and flips), and the proof uses them only inside their stated ranges.

## Residual doubts

- This is one referee's reading plus finite numerics. The numerics confirm the truth
  of every intermediate statement for k <= 12, not the validity of the inferences; the
  inferences were checked by hand, and the expanded arguments above are my own and
  have not been reviewed by anyone else.
- I read `verify_proof.py` only to keep my tests independent and did not run or rely on
  it. From that reading, the header claim at L3-4 ("every numbered statement is
  checked") is slightly generous: it tests Lemma 1 locally and the instances of F5 and
  Corollary 2 that the proof uses, not those two statements in general. My script
  covers them in general.
- The A071053 terms used for the by-product check were typed from memory, not fetched;
  that by-product is not part of the theorem.
- "A006068 = inverse Gray code with bit i = XOR of bits at positions >= i" was taken
  from the task statement and checked only for self-consistency (prefix-XOR
  implementation against the literal bit definition), not against OEIS data.
