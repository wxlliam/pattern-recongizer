# Claim 5 - independent recomputation (Go, standard library only)

## What was computed

Permutations s of {1..n} in one-line notation.

- Condition (i): no positions i < j < k with s(i) > s(j) > s(k).
- Condition (ii): no three consecutive entries s(i), s(i+1), s(i+2) in a given
  relative order. For the class C_n of the statement the forbidden order is
  "132", i.e. s(i) < s(i+2) < s(i+1).

For C_n, n = 1..14: the number of members, the total number of fixed points,
the histogram of members by number of fixed points (k = 0..n), and for every
position i = 1..n the number of members with s(i) = i.

For the comparison classes (condition (i) plus one forbidden consecutive order
out of 123, 132, 213, 231, 312) and for condition (i) alone, n = 1..12: the
number of members and the total number of fixed points.

`mismatches` is the number of n in 1..14 with |C_n| different from the total
number of fixed points over C_n.

## Result

`mismatches = 0`: for every n = 1..14 the total number of fixed points over
C_n equals |C_n|. The statement is confirmed on this range; nothing was
adjusted.

    n      : 1 2 3 4  5  6   7   8    9   10    11    12     13     14
    |C_n|  : 1 2 4 9 23 63 178 514 1515 4545 13827 42540 132124 413741
    fixed  : identical to the row above

Observations from the comparison data (n = 1..12), reported as computed:

- "213" gives the same count and the same fixed-point total as "132"
  (count = fixed for every n).
- condition (i) alone: count = fixed = Catalan numbers 1, 2, 5, 14, 42, ...
- "123": count 1, 2, 4, 7, 10, 19, 28, 56, 84, 174, 264, 561 and fixed
  1, 2, 2, 4, 4, 10, 10, 28, 28, 84, 84, 264 - not equal.
- "231" and "312" agree with each other: count 1, 2, 4, 9, 21, 51, 127, 323,
  835, 2188, 5798, 15511 and fixed 1, 2, 5, 12, 30, 76, 196, 512, 1353, 3610,
  9713, 26324 - not equal.

## Method

Three enumerations inside one program. The printed numbers come from A; B and
C are cross-checks, and the program exits with status 1 and prints no JSON if
any of them disagrees with A.

- **A (primary).** Build the permutation left to right. In a permutation
  satisfying (i), every entry that is not a left-to-right maximum must be the
  smallest value not yet used (otherwise that smaller value, placed later,
  closes a decreasing triple), and conversely any permutation built with the
  rule "next entry is either larger than everything so far or the smallest
  unused value" satisfies (i) because its non-maxima increase. So the
  generator has no dead ends for condition (i). Condition (ii) is tested on
  the last three entries as each entry is placed, by computing the rank
  pattern of the three values.
- **B (check, all sizes).** Plain backtracking over all unused values with no
  structural shortcut: a value v is rejected when a left-to-right scan of the
  prefix finds an earlier entry w > v that itself has a larger entry before it
  (the definition of a decreasing triple ending at v). Condition (ii) is
  tested with the inequalities written literally as in the statement. Run for
  the class to n = 14 and for all comparison classes to n = 12; the complete
  tallies (count, fixed, histogram, per-position counts) are compared with A.
- **C (check, n <= 10).** All n! permutations, with condition (i) tested by a
  triple loop over i < j < k and condition (ii) by the literal inequalities.
  Complete tallies for all six classes are compared with A.

Further internal checks: the histogram sums to the count, the weighted
histogram sum and the per-position sum both equal the fixed-point total, and
the count for condition (i) alone equals the Catalan number computed from the
recurrence Cat(n) = Cat(n-1) * 2(2n-1) / (n+1).

All arithmetic is in int64 (largest value is 413741; no overflow possible, no
floating point, math/big not needed).

## Running time

`go run .` takes about 5 seconds wall clock on the shared 4-core machine
(single-threaded; A about 0.3 s, C about 0.1 s, B about 4 s, the rest is
compilation).

## Ambiguities and how they were resolved

- "by_position" entry n is printed for i = 1..n in that order (index 0 of the
  list is position 1). "hist" entry n is printed for k = 0..n.
- Condition (ii) is vacuous for n < 3, so C_1 and C_2 contain all
  permutations of their size (1 and 2 members).
- The "siblings" entry "132" is the class C_n itself restricted to n = 1..12;
  it is taken from the same run of method A as the "class" object.
- "condition (i) alone" means no consecutive order is forbidden.
- Integers are printed as JSON numbers.
- The JSON object contains exactly the keys requested; all self-check
  messages and timings go to standard error.
- The naive check covers n <= 10 rather than the suggested n <= 8, since it
  costs only about 0.1 s.
