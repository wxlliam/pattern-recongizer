# Claim 6 - independent recomputation (Go, standard library only)

## What is computed

For n = 1..15:

- `sequences`: |A_n|, the number of ascent sequences of length n with
  (i) no i with w_i < w_{i+1} < w_{i+2} and
  (ii) no i, k with k >= i+2 and w_i < w_k < w_{i+1}.
- `by_ascents`: the same words split by their number of ascents k = 0..floor(n/2).
- `tableaux`: the number of standard Young tableaux with n cells and at most 5 rows.
- `by_ascents_formula`: C(n,2k) * (Cat_k * Cat_{k+2} - Cat_{k+1}^2).
- `mismatches`: (number of n with sequences != tableaux) + (number of n whose
  by_ascents row differs from the formula row).
- `sequences_n4`, `tableaux_n4`: the explicit objects of size 4.

## Result

`mismatches` = 0. The statement holds for every n from 1 to 15, both the
totals and the refinement by number of ascents.

    sequences = tableaux =
    1, 2, 4, 10, 26, 75, 225, 715, 2347, 7990, 27908, 99991, 365587, 1362310, 5159208

## Method

Words (main method). A_n is closed under taking prefixes, so a single
depth-first search to depth 15 visits every member of every A_n exactly once.
The search carries: last letter, ascent count, whether the last step was an
ascent, and a bit mask of banned values. When a step from a up to b is an
ascent, the values strictly between a and b are added to the mask (they are
banned from the next position on, which is exactly k >= i+2). A candidate
letter v in 0..asc+1 is rejected if it is banned, or if it is an ascent
directly after an ascent. Counts are tallied per (length, ascents).

Words (second method, inside the program). For n = 1..11 every ascent
sequence is generated from the definition alone (ascent count recomputed from
scratch on each prefix), then conditions (i) and (ii) are tested by plain
loops on the finished word. The unrestricted counts are checked against
1, 2, 5, 15, 53, 217, 1014, 5335, 31240, 201608, 1422074, and the restricted
counts per number of ascents, as well as the list of members of A_4, are
compared with the main search. Any disagreement exits non-zero.

Tableaux. Three methods, none of them using the refinement formula:

- A: grow shapes with at most 5 rows one cell at a time, carrying for each
  shape the number of ways to reach it (this is the reported value);
- B: hook length formula, summed over the partitions of n with at most 5
  parts, in exact big-integer arithmetic (checked to divide exactly);
- C: for n = 1..12, the tableaux are written down one by one and counted;
  for n <= 8 each one is re-checked against the definition.

A = B is required for n = 0..15 and A = C for n = 1..12, else exit non-zero.
`tableaux_n4` comes from method C with no row restriction (4 cells cannot
have more than 4 rows); its length is checked against the count for n = 4.

Formula. Binomials from Pascal's triangle; Catalan numbers from the
convolution recurrence, cross-checked against C(2m,m)/(m+1). All in math/big.

Exit code. Non-zero only when two methods for the same quantity disagree.
A disagreement between the two sides of the claim would be reported through
`mismatches` (and on stderr) with exit code 0; nothing is adjusted.

## Running time

About 0.4 s of computation (0.11 s for the full word search, 0.28 s for the
brute force up to length 11, a few ms for the tableaux); about 1.2 s for
`go run .` including compilation. Go 1.24.7, 4 cores, single threaded.

## Ambiguities and how they were resolved

- Condition (ii) is read with i ranging over ascent positions only (if
  w_i >= w_{i+1} there is no value strictly between), and k over all
  positions from i+2 to n. Letters equal to w_i or to w_{i+1} are allowed.
- "exactly k ascents": positions j in 1..n-1 with w_j < w_{j+1}. Under (i)
  this is at most floor(n/2), which matches the stated row length; the
  program checks that no word exceeds it.
- The lists start at n = 1 (index 0 of each list is n = 1). n = 0 is not
  reported.
- `sequences_n4`: all letters are single digits, so the 4-character strings
  are unambiguous; sorted as plain strings (same as lexicographic on words).
- `tableaux_n4`: "all standard Young tableaux with 4 cells" - listed without
  a row restriction, which is the same set as "at most 5 rows" for 4 cells.
  Sorted with Go's `sort.Strings` (byte order, "/" before digits).
- No contradiction with the statement was found. The size hint (|A_15| about
  five million) agrees: 5159208.
