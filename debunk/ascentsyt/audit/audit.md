# Referee audit: `debunk/ascentsyt/proof.md` (ascent sequences avoiding consecutive 012 and 02-1; tableaux with at most 5 rows)

Verdict: **SOUND**, conditional (as the proof itself says) on one quoted theorem: the Gouyou-Beauchamps formula for the
number of standard Young tableaux with at most 5 rows. I did not read the 1989 paper. I checked the formula against two
direct tableau counts (cell-adding count for n <= 80, hook length formula for n <= 45) and against the formula and
reference lines of OEIS A049401 (looked up: "a(n) = 6 n! Sum (2k+2)!/((n-2k)! k! (k+1)! (k+2)! (k+3)!)" and
"Stanley, EC2, Problem 7.16(b), y_5(n), p. 452").
Only `proof.md` was read; the author's scripts were not read or run.
My programs: `check3.py` (log `check3.log`, run as `check3.py 12 7`, 0 failures), `extras3.py`, `extras3b.py` (remarks).

## Step by step

| Step | Status | Referee notes |
|---|---|---|
| Notation; the two avoidance conditions | correct as written | Same conditions as in the claim. M_k = 1, 1, 3, 14, 84, 594 agrees with A005700 (looked up). |
| Step 0 (a), (b) | correct as written | (a) for i = 2 uses asc of the empty word = 0; trivial. |
| Step 1: core(w) is in U_k | correct as written | So the core is well defined (ascent positions are pairwise non-adjacent, so the 2k letters sit at distinct positions) and satisfies (U1)-(U3). Machine: the core of every avoider of length <= 12 lies in U_k, where U_k is enumerated straight from (U1)-(U3) (cross-checked against a blind product enumeration for k <= 3). "The core is itself an avoiding sequence" is the case n = 2k of Step 2 (single preimage, the up-down word); confirmed. |
| Step 2: block description B_0 B_1 ... B_k | correct as written | Re-derived by hand: a letter is constrained exactly by the ascents whose top is strictly to its left, so the first letter of B_t must lie in A_{t-1} (true by (U3)) and the others in A_t. Machine: for every core with k <= 3 and every n <= 2k+3, the set of concatenations built from the description equals the set of avoiders with that core, with no word produced twice. |
| Step 2: the counts for B_0, B_t, B_k | correct as written | Stars and bars redone by hand. |
| Step 2: exponent bookkeeping (e_1 = 2, e_{t+1} = e_t - j_t + 1, E = 2k+1) | correct as written | Machine: for all 46313 cores with k <= 7, e_1 = 2, j_t >= 0, the set identity A_{t+1} cap [0, c_{t+1}] = (A_t cap [0, b_{t+1}]) u {c_{t+1}}, the recursion, and E = 2k+1. |
| Step 2: every core has C(n,2k) preimages | correct as written | Machine, independent of the bookkeeping: for every n <= 12 and every core in U_k with 2k <= n, the number of avoiders of length n with that core is C(n,2k). Hence \|W(n,k)\| = C(n,2k) \|U_k\|; also checked directly, \|W(n,k)\| = C(n,2k) M_k for all n <= 12 and all k. |
| Step 3: L_t, x_t, z_t; (U1)-(U3) for the next pair | correct as written | One clause could be added (optional): b_t is in A_t because it is in A_{t-1} by (U3) and is not in its own open interval. Machine: max L_t = t+1, b_t and c_t consecutive in L_t, y_t >= 1, \|L_t\| = z_t + 2, for all cores with k <= 7. |
| Step 3: c -> (x_t, z_t) is a bijection onto the stated sequences | correct as written | Machine: injective, and the image equals the independently enumerated set of sequences with (x_1,z_1) = (0,1), 0 <= x_{t+1} <= x_t + 1, x_{t+1} < z_{t+1} <= z_t + 1; k <= 7 (40898 cores at k = 7). |
| Step 3: (g,h) pairs of Catalan words, D(g), "g <= h iff D(h) weakly above D(g)" | correct as written | Machine: D is a bijection onto Dyck paths, height after the t-th up-step is g_t + 1, that step is number 2t - (g_t + 1), and the equivalence holds for every pair (g,h); k <= 7. Number of pairs P <= Q equals M_k for k <= 7. |
| Step 3: Lindstrom-Gessel-Viennot | correct as written | The family is the right one: sources (-2,0), (0,0), sinks (2k+2,0), (2k,0), paths with steps (1,+-1) at height >= 0. Machine (k <= 5): the vertex-disjoint pairs of a path (0,0)->(2k,0) and a path (-2,0)->(2k+2,0) are exactly the pairs (P, UU Q DD) with P <= Q, their number is M_k, and every pair of paths (-2,0)->(2k,0), (0,0)->(2k+2,0) shares a vertex, so the other permutation contributes nothing. The determinant entries C_k, C_{k+1}, C_{k+1}, C_{k+2} are right. The attribution of this count to Gouyou-Beauchamps is not load-bearing and was not checked. |
| Step 4: M_k = 6 C_k C_{k+1}/((k+2)(k+3)) and the factorial form | correct as written | Redone by hand; machine k < 300 and n <= 80 with exact rationals. |
| Step 4: the quoted formula for y_5(n) | correct (external theorem; numerically confirmed, not re-proved) | Formula equals a cell-by-cell count of standard Young tableaux with at most 5 rows for n <= 80 and the hook-length count for n <= 45; the same test rejects 4 rows and 6 rows. Agrees with the 29 terms listed in A049401. For n > 80 the identity rests on the citation. |
| Robinson-Schensted remark | correct as written | Involutions with no decreasing subsequence of length 6 counted directly for n <= 10: agree. |
| Theorem | correct as written | Direct enumeration (full filter over all ascent sequences for n <= 8, prefix-pruned search for n <= 12): 1, 2, 4, 10, 26, 75, 225, 715, 2347, 7990, 27908, 99991, and the distribution by ascents. |
| Remark 2 (numbers 11143, 11144, 11157; A108304) | correct as written | Confirmed by brute force: 11143 sequences at n = 9; set partitions of [9] with blocks of size <= 3: 11144 three-noncrossing, 11157 three-nonnesting; 02-1 alone gives 1, 2, 5, 15, 52, 202, 859, 3930, 19095 for n <= 9. |
| Remarks 1 and 3 | not audited | Remark 3 is marked as a sketch by the author. |

## Things I tried in order to break it
* Cores with b_{t+1} = c_t (a block B_t that is constant): counted correctly (j_t = 0, one word of each length >= 2).
* Whether the fibre size could depend on the core through e_k: it does not; E = 2k+1 for every core, and the fibre sizes were also counted without using the bookkeeping.
* Whether a letter equal to an interval endpoint is wrongly excluded or a letter inside an interval of a later ascent is wrongly constrained: the block description matches brute force exactly.
* LGV: a path from (-2,0) that touches height 0 at abscissa 0 or 2k would meet P there; confirmed that all disjoint partners have the form UU Q DD.

## Machine versus reading
By machine: every step on all cases up to n = 12 (sequences) and k = 7 (cores, Catalan words, path pairs; k <= 5 for the path families), the tableau formula for n <= 80. By reading: validity of each argument for all n and k. Not verified beyond numerics: the external theorem for y_5(n).
