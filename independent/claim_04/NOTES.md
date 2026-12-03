# Claim 4 - independent recomputation (Go, standard library only)

## What is computed

For every n = 1..14, all involutions of {1..n} are enumerated. Each is written
in cycle notation with every 2-cycle as `(larger smaller)` and the cycles in
increasing order of their smallest element; the parentheses are erased to give
a word w_1..w_n, which is read as the permutation i -> w_i. Recorded per n:

- `involutions`: number of involutions;
- `single_cycles`: number of words that are one cycle of length n;
- `by_pairs`: the single-cycle count split by the number k of 2-cycles of the
  involution (k = 0..floor(n/2));
- `cycle_of_1`: histogram of the length l (l = 1..n) of the cycle of i -> w_i
  that contains 1, over all involutions;
- `mismatches`: number of n in 2..14 with single_cycles(n) != I(n-2), plus the
  number of n in 1..14 with involutions(n) != I(n), where I comes from the
  recurrence I(0)=I(1)=1, I(m)=I(m-1)+(m-1)I(m-2);
- `examples_n4`: the 10 words for n = 4 with their cycle notation.

## Method

Method A (all n up to 14): recursive generation. The smallest unused element a
is either a fixed point (the word receives `a`) or is matched with an unused
b > a (the word receives `b a`). Since a is always the smallest unused element
the cycles appear already sorted by smallest element, so the word is built in
place. At each leaf the orbit of 1 under i -> w_i is walked; its length is the
`cycle_of_1` statistic, and the word is a single n-cycle exactly when that
length is n. 2,390,480 leaves at n = 14.

Method B (cross-check, n = 1..9): all n! permutations in lexicographic order,
filtered by p(p(i)) = i. The cycles are collected in reverse order, sorted by
smallest element, printed as text in the prescribed format, the parentheses
are stripped from the text and the integers parsed back to get the word; the
word is then fully decomposed into cycles with a visited array, and "single
cycle" means the decomposition has exactly one cycle. Methods A and B must
agree on every statistic for n <= 9, otherwise the program exits non-zero.
The n = 4 examples are taken from method B.

Further self-checks (exit non-zero on failure):
- by_pairs sums to single_cycles; cycle_of_1 sums to involutions;
  cycle_of_1 at l = n equals single_cycles;
- the number of involutions with exactly k two-cycles equals C(n,2k)(2k-1)!!
  for every n and k;
- the statement's worked example `(3 1)(4 2)` -> `3142` is reproduced.

The comparison with I(n-2) and I(n) is deliberately not a fatal check: a
disagreement would be counted in `mismatches` and printed on stderr.

All arithmetic is in int64 (largest value 2,390,480); no floating point.

## Result

`mismatches` = 0. The statement holds for every n = 2..14:
single_cycles = 1, 1, 1, 2, 4, 10, 26, 76, 232, 764, 2620, 9496, 35696, 140152
for n = 1..14, i.e. I(n-2) from n = 2 on.

Observations from the data (not part of the statement, simply what the
numbers show for n <= 14):
- cycle_of_1 is I(n-1) at l = 1 and the constant I(n-2) at every l = 2..n;
- by_pairs is 0 at k = 0 (n >= 2) and for k >= 1 the entries match
  C(n-2, 2(k-1)) (2k-3)!!, the number of involutions of an (n-2)-set with
  k-1 two-cycles (e.g. n = 14: 0, 1, 66, 1485, 13860, 51975, 62370, 10395).

## Running time

`go run .` takes about 0.3 s wall clock including compilation (single thread).

## Ambiguities and how they were resolved

- n = 1: the only word is `1`, a single cycle of length 1; counted as 1 as the
  task says. `by_pairs` for n = 1 is `[1]`.
- "Single cycle of length n" is taken literally: the permutation i -> w_i has
  exactly one cycle, containing all n points. For n >= 2 a word with any fixed
  position is therefore not a single cycle.
- `cycle_of_1` refers to the cycle through 1 of the word permutation i -> w_i,
  not of the involution; list position l-1 holds the count for length l.
- `by_pairs` entry k counts by 2-cycles of the involution (not of the word
  permutation).
- "Lexicographic order of the word" for n = 4: all letters are single digits,
  so string order and letter-by-letter numeric order coincide.
- Words in `examples_n4` are the letters concatenated without separators
  ("3142"); cycles are concatenated without spaces between them.
