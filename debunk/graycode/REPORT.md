# Debunk report: graycode (S6-0016)

(Saved by the coordinator from the debunker's hand-back message; the debunker's own file write was blocked by the harness.)

## Restatement

Cells on Z take values in {0,1,2}. One step replaces every cell by f(left + centre + right) with f(0..6) = 0,1,2,1,0,1,2 (3-colour totalistic code 1749; f(s) is the distance from s to the nearest multiple of 4). Start from a single cell of value 1 on zeros and let T(n) be the sum of all cell values after n steps.

Claim: T(n) = 2*A006068(n) + 1 for every n >= 0, where bit i of A006068(n) is the XOR of the bits of n at positions >= i. Equivalent form: T(0) = 1 and T(2^k + m) = 2^(k+2) - T(m) for 0 <= m < 2^k.

## Attack 1: counterexample

`sim.c` (byte arrays, generic table f, generic seed) was written from the statement before reading any hunter code.

- **Range:** n = 0..131072 (2^17, about 6.5 times the stated range), 0 mismatches, 22 s.
- **Hunter's check:** `check_S6-0016.py 20000`, run afterwards, agrees.
- **Different method:** `verify_proof.py` rebuilds every row for n <= 2048 from the structural decomposition in the proof and compares cell by cell with direct simulation. All equal.

Siblings and edges (`siblings.py`):

- **All 729 codes with f(0) = 0, 64 steps:** code 1749 is the only one with this T. The only other codes whose T runs through the odd numbers blockwise are the 27 codes f = 0,1,1,1,*,*,*, which give a solid triangle of ones with T = 2n+1. So this is not one member of a family with a common reason.
- **Code 1893** (f = 0,1,0,1,2,1,2), the only other rule with both symmetries (parity is rule 150, commutes with v -> 2-v): no 2 ever appears and T = A071053.
- **Other seeds, code 1749, 200 steps:** seed 2 and seed 11 give T = 2*A071053(n); seed 12 gives T = 2n+3; seed 111 is the same orbit shifted one step.
- **Cell counts:** the number of 1s is A071053(n). The nonzero count (1,3,5,5,9,11,7,11,17,19,17,21,...) and the count of 2s (0,0,2,0,6,2,2,0,14,10,8,6,...) are not in the OEIS. They follow from the theorem: #2s = (2*A006068(n) + 1 - A071053(n))/2.
- **Suggested linear lifts fail:** the fold of the trinomial coefficients mod 4 is wrong from n = 3, and a product formula over the rows at powers of two mod 4 fails at n = 6. The rule is not the fold of the Z_4-linear rule.

Result: no counterexample.

## Attack 2: proof

Succeeded. Full proof in `proof.md`. Every step is checked by `verify_proof.py` for k <= 10 (n <= 2048), and the wall lemma exhaustively over all local neighbourhoods.

Ingredients:

1. **Parity.** f(s) = s mod 2, so parities follow rule 150 (linear over F_2) and odd cells are 1.
2. **Complement symmetry.** f(6-s) = 2 - f(s), so the rule commutes with v -> 2 - v.
3. **Wall lemma.** If a cell is 1 and its two neighbours have equal parity, it stays 1, and complementing everything on one side of it commutes with the rule. From a seed set, a seed whose nearest other seed is at distance d stays a wall for d-1 steps. This replaces additivity.
4. **Non-interacting half.** Row 2^k is 1 2..2 1 2..2 1, which through walls is three seeds at spacing 2^k with the inside complemented. For m < 2^(k-1) the seeds do not interact and T(2^k+m) = 2^(k+2) - T(m) is a direct count. This is the half the hunter had.
5. **Collision half.** At time 3H (H = 2^(k-1)) the row is, through walls, a free single seed plus two "pairs" (two seeds at spacing H, interior complemented).
   - Pair lemma: for two seeds at spacing M = 2^j and m < M, the sum strictly between the seeds equals the sum outside, so a complemented pair contributes exactly 2M.
   - It is proved by its own induction: a pair of spacing 2H becomes, through walls, two pairs of spacing H after H steps.
   - This gives T(3H + m') = 4H + T(m') for m' < H, and with the level k-1 recursion, T(2^k+m) = 2^(k+2) - T(m) for all m < 2^k.
6. **Auxiliary statements** carried in the induction to obtain row 2^(k+1): row 2^k - 1 has no 2s (it is the pattern 11.11.…1…11.11), and a pair at time M-1 has values {0,1} outside and {1,2} inside.

The proof is elementary but about a page and a half: a five-statement simultaneous induction (S, Z, PL, P, R in `proof.md`) with a two-level collision analysis. That length is why the verdict is PROVED-NONTRIVIAL rather than TRIVIAL.

By-products: T(3*2^(k-1) + m') = 2^(k+1) + T(m') for m' < 2^(k-1); the block 1 2^(M-1) 1 keeps total 2M for M-1 steps.

## Attack 3: prior art

**Local OEIS snapshot** (term lookups with shifts) for T, (T-1)/2, (T+1)/2, T+1, nonzero count, count of 2s and its half, count of 1s, 2n+1-T, n-A006068, and partial sums of T: (T-1)/2 = A006068; (T+1)/2 = A066194; count of 1s = A071053. Nothing for T itself.

**Local name searches:** "totalistic": 26 entries, none 3-colour. "code 1749": 0. "inverse Gray": 7, none about an automaton. "2*A006068": A268716 only.

**OEIS web:**
- Terms of T: only A309790 (signed, a(2n+1) = 2a(n)+1, a(2n+2) = -2a(n)+1, no automaton).
- T from n=1, nonzero counts, counts of 2s: 0 hits each.
- `"totalistic" "Gray code"`: 0. `totalistic "code 1749"`: 0.
- `"cellular automaton" A006068`: A268669 (a GF(2) polynomial quotient, unrelated).
- `"2*A006068(n)+1"`: A000069 and A105670.
- **A105670** is 1,1,3,3,7,7,5,5,15,15,... with the comment "a(2n-1) = a(2n) = 2*A006068(n-1)+1. - Jeffrey Shallit, Mar 15 2025". So the number sequence is already in the OEIS as a bisection, defined by the same bracketing recurrence, with no automaton.
- A006068: no cellular-automaton mention (the only "automat" match is the Rowland-Yassawi "Profinite automata" link). A071053 does not mention Gray code or 3-colour rules.

**arXiv** (8 phrasings: totalistic + Gray code; three-colour totalistic nested mod 4; "inverse Gray code" cellular automaton; linear CA over Z_4 + Gray code; additive CA + Gray code; exact cell counts for three-colour totalistic rules; solvable nonlinear CA with rule 150; domain walls + Gray code): nothing relevant. The nearest are rule 150 population papers and arXiv 2601.00486 on ternary CA from semigroups, neither about this rule.

**Web** (2 searches, logged with `log_external`): only Wolfram Atlas index pages and the NKS three-colour totalistic examples; nothing on cell sums or Gray code for code 1749.

Result: the integer sequence is known (2*A006068+1, bisection of A105670); the statement about the automaton was not found.

## Verdict

**PROVED-NONTRIVIAL.** The claim is true for all n and proved. The proof is elementary but not short, the rule is not additive, the formula is specific to this one code among its siblings, and no prior statement linking the automaton to the Gray code was found.

On its weight: it is an exact solution of one totalistic rule from one seed, in the same spirit as the rule 150 population formula, and the sequence itself is already in the OEIS without the automaton.

## How it could still be wrong

- **Proof error.** Each lemma and structural identity is checked cell by cell to n = 2048, and the final formula to n = 131072 by separate code. No second reader has checked the proof and it is not formalised.
- **Prior art outside the search.** Wolfram's NKS notes and the Atlas pages were searched, not read page by page, and Mathematica-community posts are not indexed by the tools used. A remark there about code 1749 would change the verdict to KNOWN, not the truth of the statement.
- **Verdict label.** PROVED-NONTRIVIAL versus TRIVIAL is a judgement on length. The proof uses only parity, one symmetry and induction, and could reasonably be filed as a lemma.
