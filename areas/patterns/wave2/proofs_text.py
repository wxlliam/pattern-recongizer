"""Proof texts for the wave-2 lemmas (written to proofs/<id>.md by record2.py)."""
P = {}
P["STRUCT"] = r"""# Structure of C_n = Av_n(23-1, 32-1); size, sign balance, Foata-type description

Definition. sigma in S_n lies in C_n iff there are no positions i < i+1 < j with sigma(j) < min(sigma(i), sigma(i+1)).

Claim 1. sigma is in C_n iff the value 1 stands in position 1 or 2 and the word that follows the 1 (standardised) is in C.
Proof. If 1 = sigma(p) with p >= 3, then positions 1, 2, p form an occurrence. If p <= 2, an occurrence (i, i+1, j)
cannot have 1 among sigma(i), sigma(i+1) (nothing is below 1) and cannot have j = p; so i > p and the occurrence lies in
the suffix after the 1.  Conversely an occurrence in the suffix is an occurrence in sigma.  QED.

Consequences.
* |C_n| = |C_{n-1}| + (n-1) |C_{n-2}|, the involution numbers A000085 (known: Claesson 2001 for this pair of dashed patterns).
* Unrolling Claim 1: sigma = B_1 B_2 ... B_k where each block is (m) or (a m), m being the smallest value not yet used.
  So C_n is the set of words obtained from the involutions of [n] by writing every cycle with its minimum LAST and
  listing the cycles by increasing minimum: a variant of the fundamental (Foata) transformation restricted to
  involutions.  The statements S3-0001 and the 2-cycle statement of wave 2 are statements about the cycle type of this
  transformed involution.
* Sign balance: for n >= 2 exchanging the VALUES n-1 and n maps C_n to itself.  The defining condition only compares
  sigma(j) with min(sigma(i), sigma(i+1)); exchanging n-1 and n changes such a comparison only if the two compared
  values are n-1 and n, i.e. min(sigma(i), sigma(i+1)) = n-1 and sigma(j) = n or the reverse; the minimum of two distinct
  values cannot be n, and if it is n-1 the pair is {n-1, n} and sigma(j) is neither.  The map is a fixed-point-free
  involution that reverses sign, so exactly half of C_n is even.

Checked against the generic census (cyc2.c) for n <= 12 and by invclass.c (which generates C_n from Claim 1) up to n = 18.
"""
P["DERFIX"] = r"""# Derangements versus one fixed point inside a descent class

Des(sigma) = {i : sigma(i) > sigma(i+1)}.

Lemma. For every n >= 1 and every D subset of [n-1]:
  #{derangements with descent set D} - #{permutations with exactly one fixed point and descent set D}
     = (-1)^n if D = {1,...,n-1} (the decreasing permutation), and 0 otherwise.

Proof. Gessel-Reutenauer (J. Combin. Theory A 64 (1993), Thm 2.1): the number of permutations of cycle type lambda with
descent set D is <L_lambda, r_D>, r_D the ribbon Schur function, L_lambda = prod_i h_{m_i}[L_i], L_1 = h_1.
Let Der_m be the sum of L_lambda over lambda |- m without parts 1.  Permutations with exactly k fixed points have
symmetric function h_k Der_{n-k}, and summing over k gives all permutations, h_1^n.  Hence
  sum_m Der_m = (sum_k h_k)^{-1} (1 - h_1)^{-1} = (sum_j (-1)^j e_j) (1 - h_1)^{-1},   Der_m = sum_j (-1)^j e_j h_1^{m-j},
so Der_n - h_1 Der_{n-1} = (-1)^n e_n.  Finally <e_n, r_D> = 1 if D = [n-1] and 0 otherwise.  QED.

Corollary. Let X_n be any set of permutations that is a union of descent classes (for instance the permutations with no
three consecutive decreasing entries, no three consecutive increasing entries, both, or no peak).  Then
der(X_n) - fix1(X_n) = (-1)^n if the decreasing permutation is in X_n, and 0 otherwise.
 * Av(consecutive 321): der = fix1 for n >= 3.         * Av(consecutive 123): der - fix1 = (-1)^n.
 * Av(consecutive 123 and 321): der = fix1 for n >= 3.

Checked: for every D and n <= 8 by verify_lemmas.py (pure Python); the three classes to n = 12 by cyc2.c.
"""
P["POW2"] = r"""# Permutations with sigma^(2^k) = 1: descent set versus complementary descent set

Lemma. Let T be any set of positive multiples of 4 (possibly empty) and let S = {1, 2} union T, or S = T.
For every n and every D subset of [n-1], the number of permutations of [n] all of whose cycle lengths lie in S and whose
descent set is D equals the number with descent set [n-1] \ D.
In particular (S = {1, 2, 4, ..., 2^k}) this holds for the permutations with sigma^(2^k) = 1, k >= 1; k = 1 is the classical
statement for involutions.

Proof. By Gessel-Reutenauer the count is <F_S, r_D> with F_S = prod_{d in S} H[L_d], H = sum_m h_m, and
<f, r_{complement of D}> = <omega f, r_D>.  So it suffices that F_S is omega-invariant.
 * L_d = (1/d) sum_{e | d} mu(e) p_e^{d/e}, and omega p_e^{d/e} = (-1)^{(e-1) d/e} p_e^{d/e}.  If 4 | d and e is squarefree
   then either e is odd or d/e is even, so omega L_d = L_d; as deg L_d is even, omega(H[L_d]) = H[omega L_d] = H[L_d].
 * L_1 = h_1 and L_2 = e_2.  omega(H[h_1]) = E[h_1] = sum e_m and omega(H[e_2]) = H[h_2].  By Littlewood's identities
   H[h_1] H[e_2] = prod_i (1-x_i)^{-1} prod_{i<j} (1-x_i x_j)^{-1} = prod_i (1+x_i) prod_{i<=j} (1-x_i x_j)^{-1} = E[h_1] H[h_2].
Hence omega F_S = F_S.  QED.

The hypothesis cannot be dropped: for S = {1,3}, {1,2,3}, {1,2,6} the symmetry fails (n = 6), and for a single n-cycle it
holds exactly when n is not 2 mod 4 (Gessel-Reutenauer).

Consequence seen in the census: the consecutive-123 avoiders and the consecutive-321 avoiders contain the same number of
involutions and the same number of permutations with sigma^4 = 1, for every n.

Checked: every D, n <= 8, for S = {1,2}, {1,2,4}, {1,2,4,8}, {1,2,8}, multiples of 4 (verify_lemmas.py).
"""
P["EXC"] = r"""# Excedances and anti-excedances in classes closed under inverse or reverse-complement

exc(sigma) = #{i : sigma(i) > i}, aexc(sigma) = #{i : sigma(i) < i}.
 * i is an excedance of sigma iff sigma(i) is an anti-excedance of sigma^{-1}; so exc(sigma^{-1}) = aexc(sigma).
 * rc(sigma)(i) = n+1-sigma(n+1-i); i is an excedance of rc(sigma) iff n+1-i is an anti-excedance of sigma.
Both maps preserve the number of fixed points.  Hence in a class closed under inverse or under reverse-complement
(for example Av(P) with P closed under one of them) the totals agree and
   total excedances = (n |C_n| - total fixed points) / 2.
This explains every "average number of excedances" hit of the census that was not already Elizalde's theorem:
e.g. (n-1)/2 on average for Av(132) and Av(321), where total fixed points = |C_n|.
"""
P["SUM321"] = r"""# Fixed points in sum-closed subclasses of Av(321)

Lemma 1. If sigma avoids 321 and sigma(i) = i, then sigma = alpha (+) 1 (+) beta with |alpha| = i-1.
Proof. If some j < i had sigma(j) > i, then (pigeonhole) some k > i has sigma(k) < i, and sigma(j), i, sigma(k) is a 321.

So in a 321-avoider the fixed points are exactly the summands of size 1 of its direct-sum decomposition.

Lemma 2. Let C be a class inside Av(321) that is closed under direct sums and under taking summands (e.g. C = Av(321, B)
with every element of B sum-indecomposable).  If A(x) = sum |C_n| x^n = 1/(1 - I(x)), then
     sum_{sigma in C} t^{fix(sigma)} x^{|sigma|} = 1 / (1 - I(x) + x - t x).
In particular the whole distribution of the number of fixed points depends only on the enumeration of C.

Applications.
 * Av(321, 2341), Av(321, 3142) (same as Av(321, 2413) up to inverse) and Av(321, 3412) all have
   A(x) = (1-2x)/(1-3x+x^2) (odd-indexed Fibonacci numbers; West), so they have the same number of members with exactly
   k fixed points for every k and n; I(x) = (x-x^2)/(1-2x) and the derangements have g.f. (1-2x)/(1-2x-x^2): Pell numbers.
 * The same decomposition gives total fixed points = |C_n| whenever [x^n] x A(x)^2 = [x^n] A(x) (Av(321) itself, and the
   coordinator's proof of S3-0002).
Checked: the three classes to n = 18 by cyc2.c.
"""
P["COMP"] = r"""# Av(231, 321): cycles are the parts of a composition

A permutation avoids 231 and 321 iff it is a direct sum of blocks of the form k 1 2 ... (k-1) (k >= 1)
(Simion-Schmidt 1985: 2^(n-1) permutations).  The block k 1 2 ... (k-1) is a single k-cycle.  So the cycle type of the
permutation is the composition of n recording the block sizes, and
  total cycles = total number of parts of all compositions of n = (n+1) 2^(n-2),
  total fixed points = number of parts equal to 1 = (n+2) 2^(n-3),   total 2-cycles = (n+1) 2^(n-4)   (n >= 4),
  involutions = compositions into parts 1, 2 (Fibonacci), sigma^4 = 1: parts in {1,2,4} (A060945), exactly one n-cycle.
Checked to n = 12 by cyc2.c.
"""
P["SWAP"] = r"""# Sign balance from an adjacent swap

Lemma. Let P be a set of classical patterns closed under one of the four operations
  (a) exchange the last two letters, (b) exchange the first two letters,
  (c) exchange the two largest values, (d) exchange the two smallest values
(applied to each pattern).  Then for n >= 2 the same operation maps Av_n(P) to itself; it is a fixed-point-free
involution that changes the sign, so Av_n(P) contains equally many even and odd permutations.

Proof for (a).  Let sigma' be sigma with its last two entries exchanged and suppose sigma' contains p in P at positions Q.
If Q contains neither or exactly one of n-1, n, replace n-1 by n or n by n-1 if necessary: the same values appear in the
same order in sigma, so sigma contains p.  If Q contains both, sigma contains at Q the pattern p with its last two
letters exchanged, which is in P.  (b) is the reverse-complement-free mirror image, (c), (d) follow by taking inverses.

Applications in the census (pairs of length-4 patterns, up to symmetry): {1234,1243} (a), {1243,2143} (b), {1324,1342} (a),
{1342,1432} (c), {1342,2341} (d), {1342,3142} (b), {1432,2431} (d), {2341,2431} (c), {2413,2431} (a), {2431,4231} (b),
{3412,3421} (a), {3421,4321} (b).

A second trivial mechanism: if Av(P) is closed under sigma -> reverse(sigma^{-1}) (e.g. P = {2413}, since the reverse of
2413^{-1} = 3142 is 2413), then, as sign(reverse(tau)) = (-1)^{n(n-1)/2} sign(tau), the class is sign-balanced for
n = 2, 3 mod 4.

The classes Av(1243,1342), Av(1234,1432), Av(1432,3412) are sign-balanced in the data but are NOT covered by this lemma.
"""

P["INVSYM"] = r"""# Permutations lying in a class together with their inverse: complement symmetry

For a pattern set P (classical, vincular or consecutive) put J_n(P) = #{sigma in S_n : sigma and sigma^{-1} both avoid P}.

Lemma. If P is invariant under reverse-complement, then J_n(P) = J_n(c(P)) = J_n(r(P)), c = complement, r = reverse.
Proof. c(sigma) = w0 o sigma and r(sigma) = sigma o w0, so c(sigma)^{-1} = r(sigma^{-1}).  If sigma and sigma^{-1} avoid P
then c(sigma) avoids c(P), and c(sigma)^{-1} = r(sigma^{-1}) avoids r(P) = c(rc(P)) = c(P).  So sigma -> c(sigma) is a
bijection between the two sets (its inverse is the same map with P replaced by c(P), which is again rc-invariant).  QED.

Examples from the census: P = {123 consecutive} versus {321 consecutive} (1,2,5,15,55,238,1187,6719,42530,...),
{1-2-3-4, 123} versus {4-3-2-1, 321}, {123, 3-4-1-2} versus {321, 2-1-4-3}.
For classical P, J_n(P) = |Av_n(P union P^{-1})| and the lemma is the usual complement symmetry.
"""

P["CYC3421"] = r"""# A permutation avoiding 3421 and 4312 that contains 321 has a fixed point or an adjacent 2-cycle

Notation. For a point X = (position x, value sigma(x)) of the permutation diagram let NW(X) be the set of points to the
left of and above X, SE(X) the points to the right of and below X, SW(X) the points left and below.  Counting the values
below sigma(x) and the positions before x gives sigma(x) - 1 = |SW| + |SE| and x - 1 = |SW| + |NW|, so for EVERY permutation
      sigma(x) - x = |SE(X)| - |NW(X)|.                                                       (*)

Step 1. Let sigma avoid 3421 and 4312 and let B be a point with NW(B) and SE(B) both non-empty.  Then NW(B) and SE(B)
are decreasing sequences.  Indeed, if C1, C2 in NW(B) with C1 left of C2 and C1 below C2, then C1, C2, B, A is a 3421
for any A in SE(B); if A1, A2 in SE(B) with A1 left of and below A2, then C, B, A1, A2 is a 4312 for any C in NW(B).

Step 2. Suppose sigma contains 321.  Take a decreasing subsequence D_1, ..., D_m (left to right, values decreasing)
that contains an occurrence of 321 and cannot be extended; m >= 3.  For 1 < t < m the point D_t has NW and SE non-empty,
so by Step 1 NW(D_t) is a decreasing sequence containing D_1..D_{t-1}; an extra point Z in NW(D_t) would be comparable
(in the decreasing order) with all D_s, s < t, and lies NW of D_t, ..., D_m, so the sequence could be extended.  Hence
NW(D_t) = {D_1, ..., D_{t-1}} and likewise SE(D_t) = {D_{t+1}, ..., D_m}.  By (*), sigma(d_t) - d_t = (m - t) - (t - 1),
where d_t is the position of D_t.

Step 3. If m is odd, t = (m+1)/2 gives a fixed point.  If m = 2s (so s >= 2), then sigma(d_s) = d_s + 1 and
sigma(d_{s+1}) = d_{s+1} - 1, and both D_s and D_{s+1} are interior points of the sequence.  A point X in a position strictly
between d_s and d_{s+1} would lie (by its value) either between the two (the sequence could be extended), or above D_s,
hence in NW(D_{s+1}) = {D_1..D_s} (impossible), or below D_{s+1}, hence in SE(D_s) = {D_{s+1}..D_m} (impossible).  So
d_{s+1} = d_s + 1 and (d_s, d_s + 1) is a 2-cycle.   QED.

Corollaries.
 * A permutation in Av(3421, 4312) with no fixed point and no 2-cycle avoids 321.
 * For n >= 3 the n-cycles of Av_n(3421, 4312) are exactly the n-cycles of Av_n(321) (counted by A309508), and more
   generally the two classes contain the same permutations of every cycle type without parts 1 and 2.
Checked: the set statement exhaustively for n <= 8 (pure Python), the two counts to n = 13 (cyc2b.c, statistic no12), the
n-cycle counts further (see the ledger entry).
"""
