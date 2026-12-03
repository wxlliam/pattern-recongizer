# Proof of S4-0001: b_r(n) = flipF_r(n+2) - 1 for all n >= 1, r >= 2

Length: about one page of real argument. Tools: induction, the formula
F(n+1) - F(n) = 1 - (F^r(n) - F^r(n-1)), and "who is next to whom" in a planar tree.
No numeration system, no automata. Every numbered step below was also machine-checked on the
actual trees (`lemmas.py`, r = 2,3,4,5,6,7,9,12,16,23, about 2*10^5 nodes each).

Throughout r >= 2 is fixed, F = F_r, F^j is the j-fold iterate.

## 0. The tree T_r and node types

**(0.1) F is slow.** F(0)=0, F(1)=1, and for n >= 1

    F(n+1) - F(n) = 1 - (F^r(n) - F^r(n-1)).                (1)

By induction F(n+1)-F(n) is 0 or 1: if F is nondecreasing with steps 0/1 on [0,n] then it maps
[0,n] into [0,n], so F^r has steps 0/1 on [0,n] and (1) gives the step at n+1. Also F(2)=1,
F(n) < n for n >= 2, F(n)+F(n-1) >= n (so F is onto). Hence in T_r (parent of n >= 2 is F(n))
depth is nondecreasing in the label, levels are intervals, label order is breadth-first planar
order, the children of a node are consecutive labels, and every node has a child.

**(0.2) Merge height.** For x >= 2 let h(x) = min{ j >= 1 : F^j(x) = F^j(x-1) } (finite: all
iterates end at 1 = F(1)). For j < h(x), F^j(x) = F^j(x-1) + 1. By (1),

    F(x+1) = F(x)  <=>  F^r(x) != F^r(x-1)  <=>  h(x) > r.            (2)

Let c be the first child of x >= 2. Then c-1 is a child of x-1, so h(c) = h(x) + 1, and by (2)
x has a second child c+1 iff h(c) > r iff h(x) >= r; then h(c+1) = 1, and there is no third
child (h(c+1) = 1 <= r).

**(0.3) Types.** type(x) = h(x) if h(x) <= r-1, and type(x) = 0 if h(x) >= r. By (0.2):

* a type 0 node has exactly two children, of types (0, 1) in left-to-right order;
* a type i node, 1 <= i <= r-1, has exactly one child, of type i+1 (read r as 0).

F(2) = F(1) gives h(2) = 1, so nodes 2,3,...,r have types 1,2,...,r-1, node r+1 has type 0, and
level k is the single node k for k <= r+1 (root = level 1).

## 1. The mirrored tree M_r

mir reverses every level, g = flipF_r = mir o F o mir is the parent function of the mirror image
M_r in breadth-first labels; nodes 1..r+1 are fixed. Give node m of M_r the type of mir(m). Then:

* **(M1)** a type 0 node has two children, of types (1, 0) in this order; a type i node
  (1 <= i <= r-1) has one child of type i+1 (r read as 0); nodes 2..r have types 1..r-1, node r+1
  has type 0.
* **(M2)** For x >= 3: x is a last child <=> type(x) != 1. (Type 1 nodes other than 2 are first
  children of binary nodes; type 0 nodes are second children or only children; types 2..r-1 are
  only children.)
* **(M3)** (planarity) For every node x and t >= 0, the label following the rightmost
  depth-t descendant of x is the leftmost depth-t descendant of x+1 (also when x ends a level).
* **(M4)** Every node x >= 2 has exactly one type 0 descendant at distance exactly r-1, namely
  its rightmost one. (From type i >= 1 the path is forced through types i+1,...,r-1,0, reaching
  type 0 at distance r-i <= r-1. Below a type 0 node, at distance s <= r-1, the rightmost
  descendant has type 0 and every other one left the rightmost path through a type 1 node and has
  type in {1,...,s}, never 0.) All type 0 nodes lie on levels >= r+1, so u -> g^{r-1}(u) maps
  type 0 nodes to nodes >= 2; by (M4) it is a bijection onto {2,3,...}, and it is nondecreasing,
  so **the j-th binary node q satisfies g^{r-1}(q) = j+1.**
* **(M5)** The leftmost descendant at distance r-1 of a node of type i has type r-1 if i = 0 and
  type i-1 if i >= 1. So it is unary <=> i != 1.

Write phi(x) = 1 if x is a first child (g(x) != g(x-1)), else 0; phi(2) = 0 since g(2)=g(1)=1.
Then g(m) - 1 = sum_{x=2..m} phi(x).

## 2. The recurrence as a rule on first differences

**Lemma B.** Let B be a slow sequence with B(i) = i for 1 <= i <= r, B(r+1) = r, and with
D(i) = B(i) - B(i-1) (D(1) = 1) suppose that for every n >= r+1

    D(n+1) = D(B(n-1))        if D(n-1) = 1,
    D(n+1) = D(n - B(n-1))    if D(n-1) = 0.                 (3)

Then B = b_r.

*Proof.* b_r(r+1) = b(b(r-1)) + b(r - b(r-1)) = (r-1) + 1 = r. Suppose B = b_r on [1,n], n >= r+1.
Both b(n) and b(n+1) are given by the recurrence; all arguments are in [1,n] because
1 <= b(i) <= i. If b(n-1) = b(n-2) = c (then c <= n-2):
b(n+1) - b(n) = [b(c) + b(n-c)] - [b(c) + b(n-1-c)] = D(n-c).
If b(n-2) = c, b(n-1) = c+1:
b(n+1) - b(n) = [b(c+1) + b(n-1-c)] - [b(c) + b(n-1-c)] = D(c+1).
By (3) this equals B(n+1) - B(n). QED

(This difference rule is Lemma 13 of Cloitre, "On the Mallows-Conway sequence", 2026, for the
complementary sequence n+1-b_r.)

## 3. The mirrored tree satisfies the rule

Put B(n) = g(n+2) - 1. By (M1): g(m) = m-1 for 2 <= m <= r+2 and g(r+3) = r+1, so B(i) = i for
i <= r and B(r+1) = r; B is slow; D(i) = phi(i+2). With m = n+1 >= r+2, rule (3) reads

    (R1) if phi(m) = 1:  phi(m+2) = phi(g(m) + 1);
    (R0) if phi(m) = 0:  phi(m+2) = phi(m - g(m) + 2).

**Proof of (R1).** m is a first child, p = g(m) >= r+1.
* p of type 0: m, m+1 are its children, m+2 is the first child of p+1, so phi(m+2) = 1; and p is
  a last child (M2), so phi(p+1) = 1.
* p of type 1 (p >= r+2, so p != 2): p is the first child of a binary node, p+1 is the second,
  of type 0. So phi(p+1) = 0; m is the only child of p and m+1, m+2 are the children of p+1, so
  phi(m+2) = 0.
* p of type i, 2 <= i <= r-1: let u be the ancestor of p at distance i-1; it has type 1 and
  u != 2 (the descendants of 2 at distance <= r-2 are 3..r, and p >= r+2). So u+1 is the type 0
  sibling of u, and by (M3) p+1 is the leftmost descendant of u+1 at distance i-1 <= r-2, of type
  i-1 >= 1: unary. Hence m, m+1 are the only children of p, p+1 and phi(m+2) = 1; and p is an only
  child, so phi(p+1) = 1.

**Proof of (R0).** m is the second child of a binary node q; say q is the j-th binary node, so m is
the j-th second child and m - g(m) = #{x in [2,m] : phi(x) = 0} = 1 + j. We must show
phi(m+2) = phi(j+3). Now m+1 is the first child of q+1, so phi(m+2) = 1 <=> q+1 is unary.
Let x = g^{r-1}(q) = j+1 (M4). q is the rightmost descendant of x at distance r-1, so by (M3) q+1
is the leftmost descendant of x+1 at distance r-1, and by (M5) it is unary <=> type(x+1) != 1
<=> x+1 is a last child (M2, x+1 >= 3) <=> phi(x+2) = 1. And x+2 = j+3. QED

## 4. Conclusion

B(n) = flipF_r(n+2) - 1 satisfies the hypotheses of Lemma B, hence equals b_r(n) for all n >= 1.
Substituting b(n) = g(n+2) - 1 into the recurrence gives g(n) = g(g(n-2)+1) + g(n-g(n-2)) - 1 for
n >= r+3.

## 5. Why r enters only through the seed, and the link to known work

Rule (3) is local: the next difference is copied from an earlier position selected by the letter
two places back. The seed 1,2,...,r,r is the chain of r unary nodes under the first binary node;
everything else is propagation. In Cloitre's language (Theorem 14 of the paper cited above) the
word type(3) type(4) type(5) ... is, after renaming types 1,...,r-1,0 as letters 2,...,r,r+1, his
word w_r = 3 sigma_r(w_r) with sigma_r: j -> j+1 (2 <= j <= r), r+1 -> 2 (r+1); (M1) is exactly
sigma_r. So the claim is the tree reading of Cloitre's substitution theorem for R_r = n+1-b_r.

Corollaries (not in the claim): R_r(n) = n + 2 - flipF_r(n+2) for Cloitre's family R_r;
with the OEIS formula flipG(n) = G(n-3) + 2 (A123070) this gives R_2(n) = n - G(n-1), which
Cloitre states only numerically.
