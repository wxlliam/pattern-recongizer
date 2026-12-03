# cyclicgap (S1-0001): short proof, and why it is a corollary of Xiong-Keith

Notation. m >= 2, M = mK, r_0 = 0, r_j in [1, M-1], r_j = j (mod m); S = {r_1, ..., r_{m-1}}
(m-1 distinct nonzero residues mod M, none divisible by m). D(a, b) := (r_a - r_b) mod M in [0, M-1].
A(n): partitions pi_1 >= ... >= pi_l > 0 of n with pi_j - pi_{j+1} >= D(pi_j mod m, pi_{j+1} mod m) for
j = 1..l, where pi_{l+1} := 0. (For equal classes D = 0, so this is exactly conditions (i) and (ii).)
B(n): partitions of n into parts that are multiples of m or lie in S mod M.

## Step 1 (gap decomposition; = Dousse-Konan, arXiv:1911.13189, Prop. 3.6, for the energy D)

Call a partition mu_1 >= ... >= mu_s > 0 *minimal* if mu_j - mu_{j+1} = D(mu_j mod m, mu_{j+1} mod m)
for all j <= s (mu_{s+1} = 0).

Put d_j = pi_j - pi_{j+1} and g_j = D(pi_j mod m, pi_{j+1} mod m). Since r_c = c (mod m) and m | M,
g_j = pi_j - pi_{j+1} = d_j (mod m). Hence pi is admissible iff d_j = g_j + m t_j with integers t_j >= 0.
Define mu_j = sum_{i >= j} g_i and nu = the partition with t_j parts equal to mj (conjugate-style insertion:
pi_j = mu_j + m (t_j + t_{j+1} + ...)). Then mu_j = r_{pi_j mod m} (mod M) by telescoping, in particular
mu_j = pi_j (mod m), so mu is minimal with the same residue word; |pi| = sum_j j d_j = |mu| + |nu|.
Conversely, given a minimal mu (padded with zeros) and any t_1, t_2, ... >= 0 (finitely many nonzero),
pi_j := mu_j + m sum_{i >= j} t_i has pi_j = mu_j (mod m), gaps g_j + m t_j, hence is admissible, and the two
maps are inverse. Therefore

    sum_n A(n) q^n = 1/(q^m; q^m)_inf * W(q),     W = sum over minimal mu of q^{|mu|}.

## Step 2 (what minimal partitions are)

In a minimal partition every part is = r_c (mod M) for its class c (telescoping, as above), so each part
lies in {0} u S mod M, every gap and the smallest part are in [0, M-1], i.e. mu is an **M-flat partition
all of whose parts lie in the residue classes {0} u S modulo M**. Conversely such a partition is minimal:
its gap mu_j - mu_{j+1} is in [0, M-1] and = r_a - r_b (mod M), hence equals D(a, b). So

    W = generating function of M-flat partitions with all parts in {0} u S (mod M).

## Step 3 (the word identity) -- two ways

(a) Citation. Xiong-Keith (Ramanujan J. 49 (2019), arXiv:1608.03635, Theorem 2), in the form quoted by Konan
(arXiv:2002.00300, Theorem 1.2): "the number of m-flat partitions of n with u_i parts congruent to i mod m is
equal to the number of m-regular partitions of n into u_i parts congruent to i mod m" (parts = 0 mod m of the
flat partition are not counted). Apply it with modulus M and sum over all (u_1..u_{M-1}) supported on S:
W = generating function of partitions into parts = r_i (mod M) = prod_{i=1}^{m-1} 1/(q^{r_i}; q^M)_inf.

(b) Self-contained (the hunter's argument, checked). A minimal partition with s parts is determined by its
residue word R_1 ... R_s (R_j in {0} u S, R_s != 0), and mu_j = R_j + M #{i >= j : R_i < R_{i+1}} (R_{s+1} = 0),
so |mu| = sum_j R_j + M sum_{j : R_j < R_{j+1}} j. Pad with zeros to length n >= s: appending 0 creates no
ascent. By MacMahon's theorem (major index on rearrangements of a word is q-multinomially distributed; apply it
with the alphabet order reversed, the multinomial being symmetric), words of length n with c_i letters r_i give
Q^{ascent positions} generating function (Q;Q)_n / ((Q;Q)_{n-|c|} prod_i (Q;Q)_{c_i}), Q = q^M. For fixed
content c a nonzero letter in position p forces an ascent in a position >= p - |c| (among positions
p-|c| .. p-1 one carries a 0), so each coefficient is eventually constant in n, and
W = sum_c prod_i q^{r_i c_i} / (Q;Q)_{c_i} = prod_i 1/(q^{r_i}; q^M)_inf by Euler.

## Conclusion

sum A(n) q^n = 1/(q^m;q^m)_inf prod_{i=1}^{m-1} 1/(q^{r_i};q^M)_inf = sum B(n) q^n, because the classes
r_i mod M are pairwise distinct (distinct mod m) and contain no multiple of m.   QED

Length: about 15 lines with MacMahon's theorem as a black box, 8 lines with Xiong-Keith as a black box.
Tools: conjugation / gap insertion, telescoping, one textbook theorem (Andrews, The Theory of Partitions,
Thm 3.7), Euler's 1/(x;q)_inf expansion. The bijective version is: admissible partition <-> (partition into
multiples of m, M-flat partition with residues in {0} u S) <-(Stockhofe-Keith map)-> (multiples of m, parts
in S mod M). It gives a refinement for free: for each j = 1..m-1, the number of parts = j (mod m) of the
A-partition equals the number of parts = r_j (mod M) of the B-partition (pi, mu and the word have the same
classes position by position, and Xiong-Keith / MacMahon preserve letter counts). Checked numerically for six
parameter sets to n = 24. This is the refinement Russell states for his cases (arXiv:2307.16753, Thms 7, 9, 10).

Numerical audit of every step: `audit_proof.py` (bijection and weight identities on every admissible
partition of n <= 24 for 81 parameter sets; W by direct enumeration of minimal partitions to n = 60 equals the
product; finite-n MacMahon statement for alphabets of size 3, 4, 5; the Xiong-Keith statement restricted to a
residue support S, refined by residue counts, n <= 26, ten (M, S)).
