# Referee audit: `debunk/cyclesinv/proof.md` (n-cycles in Av_n(23-1, 32-1) are counted by I(n-2))

Verdict: **SOUND**. I found no error and no gap in the proved statement (Theorem + Refinement).
Only `proof.md` was read; the author's scripts in the parent folder were not read or run.
My programs: `check1.py` (log `check1.log`, run as `check1.py 12 10`, 0 failures).

## Step by step

| Step | Status | Referee notes |
|---|---|---|
| Statement / pattern notation | correct as written | `sigma(k) < min(sigma(i), sigma(i+1))`, k > i+1, is exactly "no 23-1 and no 32-1". |
| Lemma 1 (block decomposition) | correct as written | Both directions re-derived by hand. The block structure is unique (the position of the smallest unused letter fixes the block). Machine: class by direct triple test over all n! permutations equals the set of block-built words, and \|Av_n\| = I(n), n <= 10. |
| Consequences (\|Av_n\| = I(n), (n-1) I(n-2) words with first block of size 2, b_1 = 1 gives a fixed point) | correct as written | Machine n <= 10. |
| Set-up: G(u), V(u), open, f_u | correct as written | In-degree-0 vertices = V(u), out-degree-0 vertices = {p+1..n}; machine-checked that f_u is a bijection V(u) -> {p+1..n} for every open prefix, n <= 12. |
| (O1) | correct as written | A cycle of G(u) lives on vertices <= p < n. Machine: every boundary prefix of every n-cycle is open, n <= 12. |
| (O2) | correct as written | Machine n <= 12. |
| Lemma 2 (a): psi.u is a prefix with the same block sizes and minima | correct as written | This was the main target. The argument is right: before a block starting at position s <= p only s-1 letters are used, so the minimum of the unused set is <= s <= p, hence fixed by psi, and psi(V') and V' have the same elements <= p. So psi maps a block `[m]` to `[m]` and `[x,m]` to `[psi(x),m]`, psi(x) != m. Machine: for every structure, every boundary, every prefix (open or not) and every psi (all of Sym{p+1..n} when r <= 4, all transpositions when r >= 5; prefixes subsampled only when prefixes x psis > 60000), psi.u parses as a block-built prefix with identical sizes and minima; 2.59 million (u, psi) pairs, n <= 12. |
| Lemma 2 (b): G(psi.u) = psi(G(u)), e(psi.u) = psi(e(u)) | correct as written | One clause could be added (optional): m(psi.u) = m(u) because m(u) <= p by (O2) and psi(V(u)), V(u) have the same elements <= p. Machine: openness preserved, m preserved, e equivariant, on the same 2.59 million pairs. |
| Lemma 2 conclusion (fibres of e all of size H_p / r) | correct as written | What is claimed and used is only transitivity of Sym{p+1..n} on the index set {p+1..n}, plus equivariance of e; nothing is claimed about transitivity on O_p, and nothing more is needed. Machine: all fibre sizes equal H_p / r for every structure and boundary, n <= 12. |
| Lemma 3, b = 1 | correct as written | Machine, pointwise: the extension u.m is open iff e(u) != p+1. |
| Lemma 3, b = 2 (three-case count) | correct as written | The three cases (i), (ii), (iii) are exhaustive (a cycle must use a nonempty subset of the two added edges) and the count 0 / r-2 / r-2 is right; the case f(x) = p+1 with x = p+1 an isolated vertex (a fixed point) is covered by (i). Machine, pointwise for every open u and every legal x: "extension has a cycle" iff (i) or (ii) or (iii); and the number of open extensions is 0 if e(u) = p+2, else r-2. n <= 12. |
| Lemma 4 (first) H_2 = n-2 | correct as written | Machine. |
| Lemma 4 (last) | correct as written | Machine, including pointwise for b_t = 2: u.x.m is an n-cycle iff e(u) = n-1. |
| Telescoping (H_p = W_p (n-p)/(n-1)) | correct as written | Algebra redone by hand; machine: the identity holds at every boundary of every structure with b_1 = 2, n <= 12, as do the recurrences for W_p. |
| Refinement | correct as written | Machine: #n-cycles with structure S equals W(S)/(n-1) exactly, all S with b_1 = 2, 3 <= n <= 12. (n = 2: S = (2), 1 = 1/1.) |
| Theorem | correct as written | Machine: direct count over all n! permutations (no use of Lemma 1), n <= 10; via block-built words, n <= 12 (I(10) = 9496). |
| Corollary 2 | correct but needs these extra words | For k = 1 the factor (2k-3)!! is (-1)!!, to be read as 1. With that convention the formula is right; machine n <= 11. |
| Corollary 3 | correct as written | Restatement. |
| "Further refinement" (cycle length of 1 uniform on 2..n) | not part of the proof; the author marks it as tested only | I confirm the observation per block structure for n <= 9. No proof was audited because none is given. |
| "Numerical checks" section | not audited | I did not open the author's scripts; the statements about them (ranges n <= 21 etc.) are unverified by me. |

## Things I tried in order to break it
* A prefix in which the smallest unused letter exceeds p (so that psi could move a block minimum): impossible before a block that starts at s <= p (pigeonhole), and at the end of the prefix it is exactly the non-open case excluded by (O2).
* Extensions where p+1 or p+2 is itself an unused value (isolated vertex): handled correctly by f(v) = v.
* Edge sizes: n = 3 (S = (2,1)), n = 4 (S = (2,2), where the first boundary is also the last), r = 1, r = 2 at the last boundary: all consistent.

## Machine versus reading
By machine: every lemma on all cases up to n = 12 (n = 10 for the direct n! filter). By reading: that each lemma's argument is valid for all n (the machine checks are finite).
