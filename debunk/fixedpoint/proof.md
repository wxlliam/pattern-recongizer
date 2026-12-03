# Proof of S3-0002: in Av(321, consecutive 132) the total number of fixed points equals the size of the class

Length: about one page of argument (Sections 2 to 4) after a standard encoding (Section 1).
Tools: the classical Dyck-word encoding of 321-avoiding permutations, the factorisation of a
Dyck word into primes (first-return decomposition), ordinary generating functions. No
computer algebra is needed; the last step is a linear combination of two equations.
Every numbered statement below is also checked by exhaustive enumeration for n <= 11 in
`verify_lemmas.py`, and the final algebra by sympy in `algebra.py`.

## Statement

C_n = permutations sigma of [n] with no i<j<k such that sigma(i)>sigma(j)>sigma(k) and no i
such that sigma(i) < sigma(i+2) < sigma(i+1). Let c_n = |C_n| (c_0 = 1) and
f_n = sum over sigma in C_n of #{i : sigma(i) = i}.

**Theorem.** f_n = c_n for every n >= 1. More precisely, for 1 <= k <= n,

    #{sigma in C_n : sigma(k) = k} = c_{k-1} * b_{n-k},

where b_m is the number of sigma in C_m that do not start with a descent (b_0 = b_1 = 1), and
sum_k c_{k-1} b_{n-k} = c_n. Equivalently: the number of sum-indecomposable members of C_n
equals c_{n-1}.

## 1. Encoding (standard)

Let sigma avoid 321. Position i is a *record* if sigma(i) > sigma(j) for all j < i. Put
M_i = max(sigma(1..i)), M_0 = 0.

**(a)** If i is not a record then sigma(i) is the smallest value not among sigma(1..i-1).
*Proof.* If v < sigma(i) were unused, v = sigma(l) with l > i, and some j < i has
sigma(j) > sigma(i) > sigma(l): a 321. In particular the non-record values increase from
left to right.

**Word.** w(sigma) = b_1 b_2 ... b_n with *blocks* b_i = U^(M_i - M_(i-1)) D. So a record gives
a block U^k D with k >= 1 and a non-record gives the block D. The height after block i is
h_i = M_i - i >= 0 (the i values sigma(1..i) are distinct and <= M_i), and h_n = 0: w(sigma)
is a Dyck word of semilength n. The map is a bijection from Av_n(321) to Dyck words of
semilength n: from the word one reads the M_i, hence the records and their values, and the
other values by (a); conversely, for any Dyck word the same recipe (record value M_i for a
block with k >= 1, smallest unused value for a block D, which exists and is < M_(i-1) because
h_(i-1) >= 1) produces a permutation that is a union of two increasing sequences and has that
word. Also h_i = 0 iff sigma(1..i) = [i], so the prime factors of w(sigma) (factors between
consecutive returns to height 0) are the words of the sum-indecomposable components of sigma.

Give each block a *type*: N if it is D (non-record); F if it is a record block with h_i = 0;
R for the other record blocks. An F block is U^k D from height 1-k to height 0, so k = 1 and
it starts at height 0: the F blocks are exactly the prime factors equal to UD ("hills").
An N block never follows an F block (it needs height >= 1).

**(P1)** sigma(i) = i iff block i has type F.
*Proof.* For a record, sigma(i) = M_i, and M_i = i iff h_i = 0. For a non-record, by (a) all
values below sigma(i), and also M_(i-1) > sigma(i), are among sigma(1..i-1), so
sigma(i) <= i-1.

**(P2)** sigma(i) < sigma(i+2) < sigma(i+1) iff blocks i, i+1, i+2 have types (N or F, R, N).
*Proof.* (=>) i+2 is not a record. i+1 is a record, otherwise some j < i+1 has
sigma(j) > sigma(i+1) > sigma(i+2). If i were a record that is not a fixed point, then
M_i > i, so some value v < M_i = sigma(i) is unused after step i; v is not sigma(i+1), so by
(a) sigma(i+2) <= v < sigma(i), a contradiction. So i has type N or F.
(<=) sigma(i+2) < M_(i+1) = sigma(i+1) and sigma(i) < sigma(i+1) because i+1 is a record and
i+2 is not. If i has type N then sigma(i) < sigma(i+2) by (a). If i has type F then all of
[i] is used after step i, so sigma(i+2) > i = sigma(i).

So, calling a Dyck word **good** if it has no three consecutive blocks of types
(N or F, R, N): c_n is the number of good Dyck words of semilength n, and f_n is the total
number of F blocks (hills) in them.

## 2. Primes

Two more classes of Dyck words. P is **weakly good** if it has no three consecutive blocks of
types (N, R, N). P is in **W** if it is weakly good and its last two blocks are not of types
(N, F). (Good implies weakly good. The empty word is in all three classes.)

**Lemma 3.** For a Dyck word P: the prime word U P D is good iff P is in W. Hence, with
A(x) the generating function of good primes and W(x) that of W (by semilength), A = x W.
*Proof.* If P is empty, UD is good. Otherwise let P have blocks beta_1..beta_m with types
t_1..t_m. The blocks of UPD are U beta_1, beta_2, ..., beta_m, D; all heights are raised by 1,
so their types are t_1..t_m with every F replaced by R, followed by N. No F occurs, so UPD is
good iff this sequence has no window (N, R, N). A window inside the first m entries is a
window (N, R or F, N) of P, i.e. a window (N, R, N) of P since N never follows F. A window
using the final N means (t_(m-1), t_m) = (N, R or F), i.e. (N, F), because the last block of
a Dyck word ends at height 0.

Let P = P_1 P_2 ... P_r be the factorisation into primes. Blocks and types of P are those of
the P_j, concatenated. The first block of a prime is a record block. A prime other than UD
contains no F block, has at least two blocks, and its last block is N. Call a prime other
than UD **S-type** if its second block is N and **T-type** otherwise; call UD **H**.
(For sigma indecomposable of size >= 2: S-type means sigma(1) > sigma(2).)

Consider a window (X, R, N), X in {N, F}, at blocks i, i+1, i+2 of P. Block i+2 is N, hence
not the first block of a prime, so blocks i+1, i+2 lie in one prime P_j. Either block i is in
P_j too (then the window lies inside P_j and X = N), or block i+1 is the first block of P_j,
P_j is S-type, and block i is the last block of P_(j-1): it has type F if P_(j-1) = UD and
type N otherwise. Since for a prime "good" and "weakly good" coincide, this gives:

**Lemma 4.**
(a) P is good iff every P_j is good and no P_j with j >= 2 is S-type.
(b) P is weakly good iff every P_j is good and every S-type P_j with j >= 2 has P_(j-1) = UD.
(c) P is in W iff P is weakly good and not (r >= 2, P_r = UD, P_(r-1) != UD).

Generating functions of good primes by type: x (for H), s(x) (S-type), t(x) (T-type);
A = x + s + t. Let B = 1/(1 - x - t), the generating function of words whose prime factors are
good primes of type H or T (these are the good words not starting with an S-type prime, i.e.
the members of C not starting with a descent). Let C(x) = sum c_n x^n, F(x) = sum f_n x^n.

**Lemma 1.** F = x C B.
*Proof.* A good word with a marked hill P_j = UD is a triple (P_1..P_(j-1), UD, P_(j+1)..P_r).
By Lemma 4(a) the word is good iff the left part is good and the right part is a product of
good primes none of which is S-type.

**Lemma 2.** C = 1 + A B.
*Proof.* Lemma 4(a): a nonempty good word is any good prime followed by good primes of type
H or T.

Consequently **F = C - 1 is equivalent to A = x C**, which is what we prove.

## 3. Which words P give S-type and T-type primes U P D

Let P be in W. If P is empty, UPD = UD is H. If P = UD, UPD = UUDD is S-type. Otherwise P has
at least two blocks and the second block of UPD is the second block of P (with F read as R);
it is N iff the first prime P_1 of P is S-type. Hence

    UPD is S-type  iff  P = UD or P_1 is S-type;
    UPD is T-type  iff  P is not empty, P != UD, and P_1 is H or T-type.          (*)

Let Q be the set of words Q in W with Q != UD whose first prime (if any) is not S-type. By
Lemma 3 and (*), Q -> UQD is a bijection from Q onto the good primes of type H or T, so Q has
generating function (x + t)/x.

**Lemma 5 (peeling a first prime).** Let Q be a Dyck word.
(a) If P_1 is a good prime other than UD, then P_1 Q is in W iff Q is in Q.
(b) UD Q is in W iff Q is in W.
*Proof.* (a) By Lemma 4(b), P_1 Q is weakly good iff Q is weakly good and the first prime of
Q is not S-type (it would follow P_1 != UD; for the later primes the condition is the same in
Q and in P_1 Q). By Lemma 4(c) the end condition is the same for P_1 Q and for Q when Q has
at least two primes; when Q is a single prime, Q is always in W, while P_1 Q violates the end
condition exactly when Q = UD; when Q is empty both P_1 and Q are fine.
(b) Putting UD in front creates no constraint in Lemma 4(b) (an S-type first prime of Q is
allowed after UD, and allowed as a first prime), and the end condition of Lemma 4(c) is the
same for UD Q and Q (if Q is a single prime, neither is violated).

**Lemma 6.**

    (i)   s = x^2 + s (x + t)
    (ii)  t = x (s + t) + t (x + t)

*Proof.* (i) By (*), an S-type good prime is UUDD, or U P_1 Q D with P_1 an S-type good prime
and P_1 Q in W; by Lemma 5(a) the latter means Q in Q. This gives
s = x^2 + x * s * (x + t)/x.
(ii) By (*), a T-type good prime is U P D with P in W, P not in {empty, UD}, P_1 of type H or
T. If P_1 = UD then P = UD Q with Q nonempty and, by Lemma 5(b), Q in W: generating function
x * x * (W - 1) = x (A - x) = x (s + t) by Lemma 3. If P_1 is T-type then P = P_1 Q with Q in
Q by Lemma 5(a): generating function x * t * (x + t)/x.

## 4. Conclusion

From (i), s (1 - x - t) = x^2, i.e. s = x^2 B. From (ii), t (1 - x - t) = x (s + t), i.e.
t = x (s + t) B. Therefore

    A = x + s + t = x + x^2 B + x (s + t) B = x (1 + (x + s + t) B) = x (1 + A B) = x C

by Lemma 2. Then by Lemma 1, F = x C B = A B = C - 1.  QED.

The refinement by position is Lemma 1 read coefficientwise: the number of sigma in C_n with
sigma(k) = k is c_(k-1) b_(n-k).

## 5. By-products (all consistent with the OEIS; see `algebra.py`)

* s = x^2 B: indecomposable members of C_n starting with a descent are counted by b_(n-2).
* C = 1/(1 - x B) (from C = 1 + A B and A = x C), and C = B + x^2 B^2.
* Eliminating s and t: 1/B = 1 - x - t satisfies B = 1 + x(1-x) B^2 + x^3 B^3, which is the
  equation given in OEIS A102403 (Dyck paths with no ascent of length 2); and C satisfies
  x C^3 - (x+1) C^2 + (2x+1) C - x = 0, the equation given in A135307 (Dyck paths with no UDDU).
  So this also reproves |C_n| = A135307(n) (known: Pan, Qiu, Remmel, arXiv:1809.01384, Thm 2 at
  x = 0, after reversing permutations) and shows b_n = A102403(n).

## 6. What was checked by machine

* `verify_lemmas.py 11`: for every Dyck word of semilength <= 11 the encoding (bijection onto
  Av(321), records, (P1), (P2), primes vs sum components), Lemma 3 in both directions,
  Lemma 4(a)(b)(c), the type rule (*), and then the coefficient identities of Lemmas 1, 2, 5,
  6, the two solved forms s = x^2 B, t = x(s+t)B, A = xC and F = C - 1, up to degree 11.
* `algebra.py`: the identity (1-x-t)(A - xC) = [s(1-x-t) - x^2] + [t(1-x-t) - x(s+t)] with
  C = 1 + A/(1-x-t) (sympy, exact), the two cubic equations, and agreement of the resulting
  series with the independent DP of `dp.py` for all n <= 1000.

## 7. Remark on the method and on generality

Each step is a bijection, so the proof yields a recursive bijection between indecomposable
members of C_n and C_(n-1); I did not unwind it into a closed description. Note that the
"obvious" map U P D -> P does not work: it sends good primes onto W, and W != C as sets
(for semilength 3, UD.UUDD = 132 is in W but not good, while UUDD.UD = 213 is good but not
in W); only the cardinalities agree.

The same identity (total fixed points = class size) was observed numerically, not proved
here, for Av(321) together with the consecutive pattern 1 3 4 ... k 2 for k = 4..9
(n <= 400, `dp_family.py`). Among single consecutive patterns of length 3, 4, 5 added to
Av(321), it holds (n <= 11 or 12) exactly for 132, 1342, 13452 and their reverse-complements
213, 3124, 41235, and fails by n = 7 for all the others (`siblings.log`, `siblings5.log`).
In block types an occurrence of 1 3 4 ... k 2 is a window (N or F, R, ..., R, N) with k-2
records, so the argument above should adapt, with more cases; I have not written that out.
