# S6-0030 (autocorr): partial proof

Status: the claim is PROVED here for unbordered words (AC(B) = {0}); for bordered words only
two general lemmas are proved and the claim is reduced to a sharper conjecture (H) that was
verified by machine. The proof is elementary (no named theorem beyond Guibas-Odlyzko counting),
about one and a half pages.

Notation. Ring Z_n, n > r. O(x) = {s : x_s..x_{s+r-1} = B} (occurrence set). G(x) = x + 1_{O(x)-1}
(cell s-1 flips for every s in O(x)). x' = G(x). P = (AC(B) \ {0}) ∪ {r} (the periods of B, r included).
"t+j" always means mod n. Two occurrences at distance 0 < d < r force d in AC.

## Lemma 1 (survival; any B)
t in O(x) stays in O(x') iff O(x) ∩ [t+1, t+r] is empty.
Proof. The window of t is changed iff one of its cells t..t+r-1 flips iff some s in O(x) has s-1 in it. ∎

## Lemma 2 (creation; any B)
Let t in O(x') and K = {k in [1,r] : t+k in O(x)} nonempty (so the window of t changed). Then
K = {k} with k in P, and x_t..x_{t+k-1} = b_1..b_{k-1} ¬b_k.
Proof. The window of t in x is B with the bits at the indices in K flipped. Let k = min K. If k = r
we are done. Otherwise B occurs at t+k in x, and comparing the two readings of the cells
t+k..t+r-1 gives, for 1 <= i <= r-k:  b_{k+i} ≠ b_i  iff  k+i in K.   (1)
Put A = {i >= 1 : k+i in K}. If A is empty, (1) says k in AC, so K = {k}, k in P. If A is not empty let
a = min A. Then t+k and t+k+a are occurrences in x at distance a < r, so a is a period of B, and
a <= r-k. By (1) the words u = b_1..b_a and v = b_{k+1}..b_{k+a} agree in their first a-1 letters and
differ in the last. But v is a length-a factor of a word with period a, hence a cyclic rotation of u,
hence has the same number of 1s as u. Contradiction. ∎

Checked by machine (occhash.c): 0 violations of Lemmas 1-2 over all words with r <= 8, n <= 15.

## Reduction (any B)
G^p(x) = x iff the sum over t < p of 1_{O(G^t x)} vanishes mod 2. Hence "x is on a cycle", the cycle
length, and the height of x above its cycle are functions of the occurrence history
H(x) = (O(x), O(Gx), O(G^2 x), ...). Therefore the following statement implies every part of the
claim except the count of states without preimage:

(H) For fixed r, n the multiset {H(x) : x in {0,1}^n} depends on B only through AC(B).

(H) is the right statement: it is position-exact and much stronger than the claim. Machine check
(occhash.c, 64-bit hash of the first 4n+1 occurrence sets, multiset compared inside each class):
all words with r <= 8, r < n <= 15: no class in which two words differ.
I did NOT prove (H) for bordered B.

## Theorem (unbordered B, i.e. AC(B) = {0}, P = {r})
All four statistics of the claim (and the joint law of cycle length and height) depend only on (r, n).
Moreover G_B is a permutation iff r does not divide n; if n = Mr the number of states without
preimage is r 2^(M-1).

Proof. Say t is a *form position*, t in F(x), if x_t..x_{t+r-2} = b_1..b_{r-1}. O(x) ⊆ F(x).

(U) If t in O(x) and u in F(x) then u - t is not in [1, r-1]. (Else b_{j+1..r} = b_{1..r-j} for j = u-t,
a border of B.)

By Lemmas 1, 2 and (U):  O(x') = {t in O : t+r not in O} ∪ {t in F \ O : t+r in O}.   (2)

Chains. C(x) = least set containing O(x) such that t in F(x), t+r in C(x) imply t in C(x).
So C is a union of progressions t, t+r, .., e ("chains") with e in O; C ⊆ F.

(a) Cells of the first r-1 letters of a window of t in C never flip. A flipped cell is s-1, s in O. If it lay
in [t, t+r-2] then s in [t+1, t+r-1]; if t is in O this contradicts unborderedness, otherwise t+r is in
C ⊆ F and s < t+r < s+r contradicts (U). Hence C(x) ⊆ F(x'), and by (2) O(x') ⊆ C(x).

(b) Wrapped case. Let W* = {x : r | n, O(x) nonempty, some residue class mod r lies in F(x)}. By (U) all
of O(x) lies in that class, x is determined by the class ρ and by δ = indicator of O on the class
(δ in Z_2^M \ {0}, M = n/r), and by (2) G acts as δ -> δ + σδ (σ = cyclic shift); the state δ = 1^M
goes to a state with no occurrence. |W*| = r(2^M - 1), and this action does not depend on B.

(c) Let Z = {x : O(x) empty} = Fix(G) and Y = the rest. For x in Y every element of C(x) reaches, in
steps of r inside C(x), an *end*: an element e of C with e+r not in C (otherwise the whole class is in
C ⊆ F and x in W*). An end is in O (a non-occurrence in C needs its successor in C) and e+r is not in O.
Ends survive by (2), so with (a): C(x) ⊆ C(x'). Conversely if u in F(x') \ C(x) and u+r in C(x) then u is
not in F(x), a cell of [u, u+r-2] flipped, i.e. some s in O(x) ∩ [u+1, u+r-1], and u+r in F(x) with
s < u+r < s+r contradicts (U). Hence C(x') = C(x), so G(Y) ⊆ Y.

(d) G is injective on Y. Let Gx = Gy = z, x, y in Y; C(x) = C(z) = C(y) = C. x and y agree off the cells
C - 1. For t in C put δ_x(t) = [t in O(x)] = [x_{t+r-1} = b_r]. At an end, δ_x = δ_y = 1. If t, t+r in C then
z_{t+r-1} = x_{t+r-1} + δ_x(t+r) = y_{t+r-1} + δ_y(t+r); by induction from the end leftwards
δ_x = δ_y on C and x = y on those cells; the cell left of the top u of a chain satisfies
z_{u-1} = x_{u-1} + δ_x(u) = y_{u-1} + δ_y(u). So x = y. Thus G permutes Y.

(e) Structure. {0,1}^n = Y ⊔ Z ⊔ W*; G permutes Y, fixes Z pointwise, and on W* is r copies of
δ -> δ + σδ on Z_2^M \ {0} with 1^M sent into Z. Preimages of points of Y lie in Y, of W* in W*. So:
states without preimage = r #{δ ≠ 0 of odd weight} = r 2^(M-1) if r | n, else 0; the transient states,
their heights and the cycles inside W* depend only on (r, M); |Z| is the number of cyclic words
avoiding B (Guibas-Odlyzko; depends on AC only).

(f) Cycles in Y. On a chain with end e and elements e - ir (1 <= i <= m) and top cell e - mr - 1, (2)
reads δ_i' = δ_i + δ_{i-1} with δ_0 = 1 (the top cell is δ_{m+1}), all other cells are frozen. So the
period of x in Y is a function of the shape C(x) alone: δ_i(t) = sum_j C(t,j) δ_{i-j}(0) mod 2, and since
the functions t -> C(t,j) mod 2, j < 2^q, are a basis of the functions of period 2^q, every state of a chain
with m non-end elements has exact period 2^ceil(log2(m+2)); the period of x is the maximum over its chains.
It remains to see that #{x : C(x) = C_0} depends only on (r, n, C_0). (If two chain segments
[top, end+r-1] of C_0 meet, or are adjacent with the second top at end+r, then (U) or the closure rule is
violated and the count is 0 for every unbordered B; so assume the segments are separated by gaps of
g >= 1 cells.) C(x) = C_0 iff: B at every end,
form position at every other element (2^(#non-ends) choices of the last letters), no B at any
t outside C_0, and u - r not in F(x) for each top u. By (U) every t outside C_0 whose window meets a
chain segment is automatically not an occurrence, and u - r is automatically not a form position
if its window meets the previous chain. So the count is 2^(#non-ends) times the product over the
gaps (maximal runs of g cells between chain segments) of
N(g) = #{z in {0,1}^g avoiding B whose letters g-r+1..g-1 are not b_1..b_{r-1}} = a(g) - a(g-r),
where a(m) = number of binary words of length m avoiding B (a(m) = 2a(m-1) - a(m-r), depends on r
only): indeed z = y b_1..b_{r-1} c avoids B iff c = ¬b_r and y avoids B, because an occurrence of B
overlapping the final block would give a border of B. ∎

Machine confirmation of the theorem's by-products: "permutation iff r ∤ n" and "leaves = r 2^(n/r-1)"
hold for all 12176 (unbordered word, n) pairs in my data (r <= 12).

## What is missing for bordered B
The same programme (chains whose steps are arbitrary elements of P, gaps counted by
Guibas-Odlyzko) should work, but an element of a chain can then be an occurrence without its
successor being one, chains branch, and I did not carry it out. Empirical law pointing the same way:
G_B is a permutation iff n is not a sum of elements of P (43176 (word, n) pairs, r <= 12, no exception).
The count of states without preimage is not covered by (H) and needs the structure theorem.
