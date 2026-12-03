# Proof of S3-0051 (ascent sequences avoiding consecutive 012 and vincular 02-1)

Status: complete proof, about one page, elementary. It uses two classical facts:
the Lindström–Gessel–Viennot count of pairs of non-crossing Dyck paths, and the
Gessel / Gouyou-Beauchamps formula for the number of standard Young tableaux with
at most 5 rows. Every lemma below was also machine-checked (`verify_proof.py`).

## Notation

`C_k` is the k-th Catalan number and `M_k = C_k C_{k+2} - C_{k+1}^2`
(1, 1, 3, 14, 84, 594, ... for k = 0, 1, 2, ...; OEIS A005700).

A word `w = w_1 ... w_n` of non-negative integers is an *ascent sequence* if
`w_1 = 0` and `w_i <= 1 + asc(w_1 ... w_{i-1})` for `i >= 2`.
An *ascent* is a position `i` with `w_i < w_{i+1}`; `w_i` is its bottom and `w_{i+1}` its top.

* `w` avoids the consecutive pattern 012 iff no two ascents are at consecutive positions `i, i+1`.
* `w` avoids 02-1 iff for every ascent `i` and every `k >= i+2`, `w_k` is not in the open
  interval `(w_i, w_{i+1})`.

Call `w` an *avoider* if it is an ascent sequence avoiding both. `W(n,k)` is the set of
avoiders of length `n` with exactly `k` ascents, and `a(n) = sum_k |W(n,k)|`.

## Theorem

For all `n >= 1` and `k >= 0`:  `|W(n,k)| = binomial(n, 2k) * M_k`.
Hence `a(n) = sum_k binomial(n,2k) (C_k C_{k+2} - C_{k+1}^2)`, which is the number of
standard Young tableaux with `n` cells and at most 5 rows (A049401).

## Step 0. Two remarks on ascent sequences

(a) If `w_{i} <= w_{i-1}` (a non-ascent step) and `w_1 ... w_{i-1}` is an ascent sequence, then
`w_i <= w_{i-1} <= 1 + asc(w_1 ... w_{i-2}) <= 1 + asc(w_1 ... w_{i-1})`. So the ascent-sequence
condition only ever has to be checked at ascent tops.

(b) If `w` has ascents at positions `p_1 < ... < p_k`, the top of the t-th ascent must satisfy
`w_{p_t + 1} <= 1 + (t-1) = t`.

## Step 1. Cores

Let `U_k` be the set of words `c = b_1 c_1 b_2 c_2 ... b_k c_k` of integers such that

* (U1) `b_1 = 0` and `0 <= b_t < c_t <= t` for all `t`;
* (U2) `b_{t+1} <= c_t` for `1 <= t < k`;
* (U3) for all `s < t`: neither `b_t` nor `c_t` lies in the open interval `(b_s, c_s)`.

(`U_0` contains only the empty word.)

For `w` in `W(n,k)` with ascents at `p_1 < ... < p_k` put `b_t = w_{p_t}`, `c_t = w_{p_t+1}` and
`core(w) = b_1 c_1 ... b_k c_k`. Because 012 is avoided, `p_{t+1} >= p_t + 2`, so the `2k` letters
are distinct positions of `w`. `core(w)` is in `U_k`:
before `p_1` and between `p_t + 1` and `p_{t+1}` there are no ascents, so `w` is weakly decreasing
there; this gives `b_1 = w_1 = 0` and (U2). (U1) is remark (b). (U3) is 02-1-avoidance.

## Step 2. Every core has exactly binomial(n, 2k) preimages of length n

Fix `c` in `U_k`, `k >= 1`. For `0 <= t <= k` let `A_t` be the set of non-negative integers lying in
none of the open intervals `(b_s, c_s)`, `s <= t` ("values still allowed after t ascents").
By (U3), `b_{t+1}, c_{t+1}` are in `A_t`, and trivially `c_t` is in `A_t`.

The words `w` with `core(w) = c` that are avoiders are exactly the concatenations
`w = B_0 B_1 ... B_k` where

* `B_0 = 0 0 ... 0`, of length `l_0 >= 1`;
* for `1 <= t <= k-1`: `B_t` is a weakly decreasing word of length `l_t >= 2`, with first letter
  `c_t`, last letter `b_{t+1}`, and all letters in `A_t`;
* `B_k` is a weakly decreasing word of length `l_k >= 1`, with first letter `c_k`, all letters in `A_k`.

Indeed: the ascents of such a concatenation are exactly the `k` junctions `B_{t-1} | B_t`
(bottom `b_t`, top `c_t`); no two are consecutive because `l_t >= 2` for `1 <= t <= k-1`; the
ascent-sequence condition holds by remark (a) and `c_t <= t`. For 02-1: a letter is constrained by
the ascents whose top lies strictly before it. For a letter of `B_t` other than the first these are
the ascents `1..t`, so the condition is that it lies in `A_t`; for the first letter `c_t` they are
the ascents `1..t-1`, and `c_t` avoids their intervals by (U3). Conversely every avoider with core
`c` has this form (Step 1).

Count them by total length with a variable `q`.
Let `j_t + 1` be the number of elements of `A_t` in `[b_{t+1}, c_t]` (`1 <= t <= k-1`, `j_t >= 0`), and
`e_t` the number of elements of `A_t` in `[0, c_t]` (`1 <= t <= k`).

* `B_0` contributes `q/(1-q)`.
* `B_t`, `1 <= t <= k-1`: a weakly decreasing word of length `l` from the top to the bottom of a chain
  with `j_t + 1` elements is a composition of `j_t` into `l-1` non-negative parts, so there are
  `binomial(j_t + l - 2, l - 2)` of them, with generating function `q^2 / (1-q)^(j_t + 1)`.
* `B_k`: a weakly decreasing word of length `l` starting at the top of a chain with `e_k` elements:
  `binomial(e_k + l - 2, l - 1)` of them (multisets of size `l-1`), generating function `q / (1-q)^(e_k)`.

So the preimages of `c` have generating function `q^(2k) / (1-q)^E` with
`E = 1 + sum_{t<k} (j_t + 1) + e_k`.

Now `e_1 = 2` (the only interval is `(0,1)`, which contains no integer, and `c_1 = 1`), and
`A_{t+1} ∩ [0, c_{t+1}] = (A_t ∩ [0, b_{t+1}]) ∪ {c_{t+1}}`, where `A_t ∩ [0, b_{t+1}]` has
`e_t - j_t` elements. Hence `e_{t+1} = e_t - j_t + 1`, so `e_k = k + 1 - sum_{t<k} j_t` and

`E = 1 + (k-1) + sum j_t + k + 1 - sum j_t = 2k + 1`,

independently of `c`. Since `q^(2k)/(1-q)^(2k+1) = sum_n binomial(n,2k) q^n`, each core has exactly
`binomial(n,2k)` preimages in `W(n,k)`. For `k = 0` the only avoider is `0^n`, and `binomial(n,0) = 1`.

Therefore `|W(n,k)| = binomial(n,2k) |U_k|`. (For `n = 2k` this says `core` is a bijection
`W(2k,k) -> U_k`: `U_k` is the set of "up-down" avoiders `w_1 < w_2 >= w_3 < w_4 >= ... < w_{2k}`.)

## Step 3. |U_k| = M_k

Fix `c` in `U_k`. For `1 <= t <= k` let `L_t = A_t ∩ [0, t+1]`. Since every `c_s <= s <= t`, the value
`t+1` lies in no interval, so `t+1 = max L_t`; also `b_t, c_t` are in `L_t` and are consecutive
elements of it. Put

`x_t = #{v in L_t : v < b_t}`,  `y_t = #{v in L_t : v > c_t} >= 1`,  `z_t = x_t + y_t`,

so `|L_t| = z_t + 2`, and `(x_1, z_1) = (0, 1)` because `L_1 = {0,1,2}`, `b_1 = 0`, `c_1 = 1`.

Given `(L_t, b_t, c_t)`, conditions (U1)–(U3) for the next pair `(b,c) = (b_{t+1}, c_{t+1})` say exactly:
`b < c`, both in `L_t`, and `b <= c_t`. Then `L_{t+1} = (L_t minus (b,c)) ∪ {t+2}` and

* `x_{t+1} = #{v in L_t : v < b}`, which takes each value in `0 .. x_t + 1` exactly once as `b` runs
  over the elements of `L_t` that are `<= c_t`;
* `z_{t+1} = x_{t+1} + #{v in L_t : v > c} + 1`, and as `c` runs over the `z_t + 1 - x_{t+1}` elements of
  `L_t` above `b`, the middle term runs over `0 .. z_t - x_{t+1}`; so `z_{t+1}` takes each value in
  `x_{t+1} + 1 .. z_t + 1` exactly once.

By induction, `c -> (x_t, z_t)_{t=1..k}` is a bijection from `U_k` onto the set of sequences with

`(x_1, z_1) = (0,1)`,  `0 <= x_{t+1} <= x_t + 1`,  `x_{t+1} < z_{t+1} <= z_t + 1`.

Writing `g_t = x_t` and `h_t = z_t - 1`, these are the pairs `(g, h)` of *Catalan words*
(`g_1 = 0`, `0 <= g_{t+1} <= g_t + 1`, same for `h`) of length `k` with `g_t <= h_t` for all `t`.

A Catalan word `g` corresponds to the Dyck path `D(g) = U D^{g_1+1-g_2} U D^{g_2+1-g_3} ... U D^{g_k+1}`,
whose height just after its t-th up-step is `g_t + 1`; this is a bijection onto Dyck paths of
semilength `k`. The t-th up-step of `D(g)` is step number `2t - (g_t + 1)`, so `g_t <= h_t` for all `t`
iff every up-step of `D(h)` comes no later than the corresponding up-step of `D(g)`, iff `D(h)` is
weakly above `D(g)`. So `|U_k|` is the number of pairs `(P, Q)` of Dyck paths of semilength `k` with
`P` weakly below `Q`.

This number is `C_k C_{k+2} - C_{k+1}^2`. Work with paths of steps `(1,1)`, `(1,-1)` staying at height
`>= 0`. Replace `Q` by `Q' = UU Q DD`, drawn from `(-2,0)` to `(2k+2,0)`; on `[0,2k]` it is `Q` raised by 2.
Two such paths have heights of the same parity at each abscissa, so `P` weakly below `Q` iff `P` and `Q'`
share no vertex. Conversely a path `(-2,0) -> (2k+2,0)` sharing no vertex with `P` has height 2 at
abscissa 0 and at abscissa `2k` (height 0 is occupied by `P`), so it starts `UU`, ends `DD`, and stays
strictly above `P` in between; it is some `Q'`. So the pairs are exactly the vertex-disjoint pairs of
paths `(0,0) -> (2k,0)`, `(-2,0) -> (2k+2,0)`. A path `(-2,0) -> (2k,0)` and a path `(0,0) -> (2k+2,0)`
always meet (their height difference is even, `>= 0` at abscissa 0 and `<= 0` at abscissa `2k`), so the
Lindström–Gessel–Viennot lemma gives the determinant `| C_k  C_{k+1} ; C_{k+1}  C_{k+2} |`.
This is classical (Gouyou-Beauchamps 1989; OEIS A005700).

## Step 4. Tableaux with at most 5 rows

Steps 2 and 3 give `a(n) = sum_k binomial(n,2k) (C_k C_{k+2} - C_{k+1}^2)`. Since
`C_k C_{k+2} - C_{k+1}^2 = 6 C_k C_{k+1} / ((k+2)(k+3)) = 6 C_k (2k+2)! / ((k+2)! (k+3)!)`
(use `C_{k+1} = C_k (4k+2)/(k+2)`), this is

`a(n) = 6 sum_k binomial(n,2k) C_k (2k+2)! / ((k+2)! (k+3)!) = sum_k 3! n! (2k+2)! / ((n-2k)! k! (k+1)! (k+2)! (k+3)!)`,

which is the formula for `y_5(n)`, the number of standard Young tableaux with `n` cells and at most
5 rows: D. Gouyou-Beauchamps, *Standard Young tableaux of height 4 and 5*, European J. Combin. 10
(1989) 69–82; R. P. Stanley, *Enumerative Combinatorics* vol. 2, Exercise 7.16(b); quoted in this form
in M. Mishna, *On standard Young tableaux of bounded height*, arXiv:1805.08130, and in the OEIS entry
A049401. (Independent check, not part of the proof: a direct tableau count by adding one cell at a
time agrees with the formula for all n <= 150, see `check_bfile.py`.)
By Robinson–Schensted, `y_5(n)` is also the number of involutions of `[n]` with no decreasing
subsequence of length 6. QED.

## Remarks

1. The proof gives more than the claim: the joint distribution with the number of ascents,
   `|W(n,k)| = binomial(n,2k) M_k`, which matches "3-noncrossing partial matchings of [n] with k arcs".
2. The statement is not an instance of a general "runs of length <= r correspond to blocks of size <= r"
   principle. Ascent sequences avoiding 02-1 alone are counted by A108304 (3-noncrossing set
   partitions; checked to n = 300), and "no 012" would correspond to "all blocks of size <= 2"; but
   the analogous statement for 0123 and blocks of size <= 3 is false at n = 9
   (11143 sequences, 11144 three-noncrossing and 11157 three-nonnesting partitions).
3. Sketch only, not needed for the theorem: without the 012 condition the same "allowed values" state
   gives the generating tree `(s,e) -> (s+j, e-j) for 0 <= j < e; (s', e+1) for 0 <= s' <= s`, root `(0,1)`,
   which is the tree obtained by inserting the largest element into 3-nonnesting set partitions
   (`e` = block maxima that may still be extended and have no arc starting to their right, `s` = those
   that have one). That would prove the A108304 statement, given Chen–Deng–Du–Stanley–Yan.
