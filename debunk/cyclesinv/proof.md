# Proof of S3-0001: n-cycles in Av_n(23-1, 32-1) are counted by I(n-2)

Written by the debunker (claim tag `cyclesinv`). Length: about one page of argument once the notation is set.
Tools: the block decomposition of the class, a relabelling symmetry, and a telescoping product. Nothing beyond
elementary counting is used. Every lemma below was also checked by brute force (see "Numerical checks" at the end).

## Statement

Permutations are written in one-line notation, sigma = sigma(1) ... sigma(n). Av_n is the set of permutations of [n]
with no positions i, i+1, k (i+1 < k) such that sigma(k) < min(sigma(i), sigma(i+1)) (this is "no 23-1 and no 32-1").
I(n) is the number of involutions of [n]: I(0) = I(1) = 1, I(n) = I(n-1) + (n-1) I(n-2).

**Theorem.** For n >= 2 the number of sigma in Av_n that are n-cycles is I(n-2).

**Refinement (what is actually proved).** Call a sequence S = (b_1, ..., b_t) of 1s and 2s with sum n a *block structure*.
Every sigma in Av_n has a block structure (Lemma 1). Let W(S) be the number of sigma in Av_n with block structure S.
If b_1 = 1 no such sigma is an n-cycle (n >= 2). If b_1 = 2 and n >= 3, exactly W(S)/(n-1) of them are n-cycles.

## Lemma 1 (block decomposition; standard)

A word w without repeated letters over a finite set of integers is *block-built* if it is a concatenation of blocks,
each block being `[m]` or `[x, m]`, where m is the smallest letter not used in the earlier blocks and x is any other
letter not used in the earlier blocks. Then: sigma is in Av_n iff sigma is block-built (over [n]).

*Proof.* (=>) Let sigma be in Av_n and let k be the position of the letter 1. If k >= 3 then positions k-2, k-1, k
violate the condition. So sigma starts with `[1]` or `[sigma(1), 1]`. The rest of sigma is a suffix, so it still has
no forbidden triple (adjacency inside a suffix is adjacency in sigma); apply the same argument to it, with its own
smallest letter in the role of 1. (<=) Let sigma be block-built and take positions i, i+1 and k > i+1. Either position
i is the last position of its block, and then sigma(i) is a block minimum, hence smaller than every later letter, so
sigma(k) > sigma(i) >= min(sigma(i), sigma(i+1)); or i is the first position of a 2-block `[x, m]`, i+1 is its second
position, and sigma(k) > m = min(sigma(i), sigma(i+1)). QED

Consequences. The sequence of block sizes is the block structure S of sigma. Choosing the blocks from left to right, a
1-block allows one choice and a 2-block allows (number of unused letters) - 1 choices of x. Hence |Av_n| = I(n), and the
number of sigma in Av_n whose first block is a 2-block is (n-1) I(n-2) (n-1 choices of x = sigma(1), then an
arbitrary block-built word on the remaining n-2 letters). If the first block is `[1]` then sigma(1) = 1 and sigma is
not an n-cycle for n >= 2.

So the Theorem follows from the Refinement by summing over all S with b_1 = 2:
sum W(S)/(n-1) = (n-1) I(n-2)/(n-1) = I(n-2). (For n = 2 the only candidate is 21, a 2-cycle, and I(0) = 1.)

## Set-up for the Refinement

Fix n >= 3 and a block structure S = (b_1, ..., b_t) with b_1 = 2. A *boundary* is a partial sum
p = b_1 + ... + b_i with p < n. For a boundary p a *prefix* is a block-built word u of length p with block sizes
b_1, ..., b_i and letters in [n] (these are exactly the length-p prefixes of the sigma in Av_n with structure S).
For a prefix u put

* V(u) = [n] minus the set of letters of u (the unused values), r = n - p = |V(u)|;
* G(u) = the directed graph on the vertex set [n] with the p edges i -> u(i), 1 <= i <= p.

In G(u) every vertex has in-degree <= 1 and out-degree <= 1, so the components are directed paths (a single vertex
counts as a path) and directed cycles. The vertices of out-degree 0 are exactly p+1, ..., n; the vertices of in-degree 0
are exactly the elements of V(u). Call u *open* if G(u) has no cycle. If u is open, every component is a path, each
path has exactly one start (in V(u)) and one end (in {p+1..n}), so

  f_u : V(u) -> {p+1, ..., n},  f_u(v) = end of the path starting at v,

is a bijection, and the number of paths is r.

(O1) If sigma is an n-cycle then each of its prefixes at a boundary p < n is open: a cycle of G(u) is a cycle of sigma
that avoids the vertex n.

(O2) If u is open (p >= 1) then m(u) := min V(u) satisfies m(u) <= p. Otherwise V(u) = {p+1..n}, u is a permutation
of [p], and G(u) has a cycle.

Let O_p be the set of open prefixes at the boundary p, H_p = |O_p|, and for u in O_p let
e(u) = f_u(m(u)) in {p+1..n} (the end of the path that starts at the smallest unused value).

## Lemma 2 (symmetry)

For every boundary p >= 1 and every j in {p+1..n}: #{u in O_p : e(u) = j} = H_p / r.

*Proof.* Let psi be a permutation of [n] fixing 1, ..., p pointwise, and let psi.u be the word
psi(u(1)) ... psi(u(p)).

(a) psi.u is a prefix (block-built, same block sizes) with the same block minima as u. Induct over the blocks. Before a
block that starts at position s <= p, the sets of unused letters are V' for u and psi(V') for psi.u. Only s-1 <= p-1
letters are used, so min V' <= s <= p; psi fixes [p] pointwise and maps {p+1..n} onto itself, so
psi(V') and V' have the same elements <= p, hence the same minimum m. A block `[m]` of u becomes `[m]`, a block `[x, m]`
becomes `[psi(x), m]` with psi(x) in psi(V') minus {m}. Both are legal blocks.

(b) G(psi.u) is the image of G(u) under the vertex relabelling psi: the edge i -> u(i) (i <= p) goes to
psi(i) -> psi(u(i)) = i -> (psi.u)(i). So psi.u is open iff u is, V(psi.u) = psi(V(u)), m(psi.u) = m(u) (by (O2) it is
<= p, hence fixed by psi), and f_{psi.u}(psi(v)) = psi(f_u(v)). Therefore e(psi.u) = psi(e(u)).

So the group of permutations of {p+1..n} acts on O_p and e is equivariant. The group is transitive on {p+1..n}, so
all fibres of e have the same size. QED

## Lemma 3 (one non-final block)

Let p >= 1 be a boundary, r = n - p, and let the next block have size b with p + b < n. Then

  H_{p+1} = H_p (r-1)/r   if b = 1,    H_{p+2} = H_p (r-1)(r-2)/r   if b = 2.

*Proof.* Every prefix at p+b restricts to a prefix at p, and a prefix whose restriction is not open is not open. So
count, for each u in O_p, its open extensions. Write m = m(u), f = f_u.

b = 1. The only extension is u.m, with the new edge (p+1) -> m. Since m is the start of a path ending at f(m) and
p+1 is the end of a path, a cycle appears iff f(m) = p+1, i.e. e(u) = p+1. By Lemma 2, H_{p+1} = H_p - H_p/r.

b = 2. The extensions are u.x.m with x in V(u) minus {m} (r-1 of them), with new edges (p+1) -> x and (p+2) -> m.
A new cycle must use at least one new edge, so a cycle appears iff
 (i) f(x) = p+1 (cycle through the first new edge only), or
 (ii) f(m) = p+2 (cycle through the second new edge only), or
 (iii) f(x) = p+2 and f(m) = p+1 (cycle through both).
Fix u with e(u) = f(m) = j. As x runs over V(u) minus {m}, f(x) runs bijectively over {p+1..n} minus {j}. Hence the
number of x giving an open extension is: 0 if j = p+2 (by (ii)); r-2 if j = p+1 (only the x with f(x) = p+2 is bad, by
(iii); (i) cannot happen); r-2 if j is neither (only the x with f(x) = p+1 is bad, by (i)). By Lemma 2 each value of j
occurs for H_p/r prefixes, so H_{p+2} = (H_p/r) (r-1) (r-2). QED

## Lemma 4 (first and last block)

(first) H_2 = n - 2: the prefixes at p = 2 are `[x, 1]`, 2 <= x <= n, with edges 1 -> x and 2 -> 1; there is a
cycle iff x = 2.

(last) Let p = n - b_t be the last boundary. The number of n-cycles with block structure S is H_p if b_t = 1 and
H_p/2 if b_t = 2.

*Proof of (last).* By (O1) the prefix at p of an n-cycle is open. Conversely let u be in O_p.
If b_t = 1 then r = 1: G(u) is a single path through all n vertices, from the unique unused value m to n, and the only
extension adds the edge n -> m, giving an n-cycle. If b_t = 2 then r = 2: G(u) consists of two paths, starting at m
and at the other unused value x; the only extension adds (n-1) -> x and n -> m. If f(m) = n-1 (hence f(x) = n) the
result is the single cycle n-1 -> x ~> n -> m ~> n-1 through all vertices; if f(m) = n the edge n -> m closes a cycle
that misses x. By Lemma 2 exactly H_p/2 of the u in O_p have e(u) = n-1. QED

## Proof of the Refinement

Let W_p be the number of all prefixes at the boundary p. Then W_2 = n-1, W_{p+1} = W_p after a 1-block and
W_{p+2} = (r-1) W_p after a 2-block (r = n-p), and W(S) = W_p for the last boundary p (the last block allows
exactly one choice: r-1 = 1 if b_t = 2).

Claim: H_p = W_p (n-p)/(n-1) for every boundary p >= 2. For p = 2: H_2 = n-2 = (n-1)(n-2)/(n-1). If it holds at p and
the next block is not the last one, Lemma 3 gives
 b = 1: H_{p+1} = W_p (r/(n-1)) ((r-1)/r) = W_{p+1} (n-p-1)/(n-1);
 b = 2: H_{p+2} = W_p (r/(n-1)) ((r-1)(r-2)/r) = W_{p+2} (n-p-2)/(n-1).

At the last boundary p: if b_t = 1 then p = n-1 and the number of n-cycles is H_{n-1} = W_{n-1}/(n-1) = W(S)/(n-1);
if b_t = 2 then p = n-2 and the number of n-cycles is H_{n-2}/2 = W_{n-2} (2/(n-1))/2 = W(S)/(n-1). QED

## Corollaries

1. (the claim) #{n-cycles in Av_n(23-1, 32-1)} = I(n-2) for all n >= 2.
2. Number of n-cycles in Av_n with exactly k two-blocks (k >= 1): the members with first block of size 2 and k two-blocks
   number (n-1) C(n-2, 2k-2) (2k-3)!!, so the n-cycles among them number C(n-2, 2k-2) (2k-3)!!, the number of
   involutions of [n-2] with k-1 two-cycles. (Observed in the data for n <= 21.)
3. In probabilistic words: build sigma block by block, choosing each x uniformly; given that the first block is a
   2-block, sigma is an n-cycle with probability exactly 1/(n-1), whatever the block structure. The proof is the
   analogue of the sequential proof that a uniform random permutation of [n] is an n-cycle with probability 1/n:
   Lemma 2 says that the one piece of information the next step needs (where the path of the smallest unused value
   ends) is uniformly distributed, exactly as it would be for a uniform random permutation.

## A further refinement, observed and only sketched (NOT part of the proved statement)

Observation (brute force: all block structures for n <= 11, totals for n <= 14): for every block structure with
b_1 = 2 and every l in {2..n}, exactly W(S)/(n-1) members have 1 in a cycle of length l. So in Av_n the number of
permutations in which 1 lies in an l-cycle is I(n-1) for l = 1 and I(n-2) for each l = 2..n; the Theorem is the case l = n.

Sketch of why. At a boundary p call the r paths of G(u) *strands*; a strand is *old* if it starts at a value <= p and
*isolated* if it is a single vertex > p. The argument of Lemma 2 shows more: given everything about G(u) up to the names
of the vertices > p, the ends of the old strands form a uniform random injection into {p+1..n}. One then checks that
one block step produces the same distribution of "which strands get concatenated / closed" as the corresponding step
for a uniformly random bijection between strand-ends and strand-starts, and leaves a state of the same kind. By
induction the set of strands in the final cycle of a given old strand is distributed as the cycle of a point in a
uniform random permutation of r objects (size uniform on 1..r). Applied at p = 2 (one old strand 2 -> 1 -> x, and n-3
isolated vertices) this gives the uniform distribution of the cycle length of 1 on {3..n} when x != 2. The
distributional statement used here was verified exhaustively for r <= 6 (explore5.py) but the case analysis is not
written out, so this refinement is reported as tested, not proved.

## Numerical checks of the lemmas (debunker's code, this directory)

* Lemma 1: `explore1.py` compares the block-built words with a direct pattern filter over all n! permutations, n <= 8;
  `brute.py` is the direct filter (n <= 10).
* Lemma 2, the formula H_p = W_p (n-p)/(n-1), and the Refinement, for every block structure and every boundary,
  n <= 11: `explore2.py` (columns (c), (d), (a)).
* The Theorem: `cyc.c` (enumeration of the block-built words with pruning at the first closed cycle), n <= 21;
  `brute.py` (no use of Lemma 1), n <= 10.
