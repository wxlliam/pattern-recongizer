# Claim 1 — independent recomputation

## What was computed

The automaton from the statement (cells in {0,1,2}, new cell = f(left + self + right),
f(0..6) = 0,1,2,1,0,1,2, single 1 at position 0 at step 0) was simulated directly for
steps n = 0..N, N = 32768 (first command-line argument overrides N). T(n) is the sum of
the row after n steps. It is compared with 2*G(n)+1, where G(n) is built bit by bit from
its definition (bit i of G = XOR of the bits of n at positions >= i), never from T.

Result for N = 32768: **mismatches = 0**, checksum = 21995064492031.
T(0..15) = 1, 3, 7, 5, 15, 13, 9, 11, 31, 29, 25, 27, 17, 19, 23, 21.

Nothing in the output contradicts the statement.

## Method

`main.go` contains two simulators written in unrelated styles. Both run on every
invocation (in two goroutines) and must agree on every T(n), 0..N, and on rows 0..32,
otherwise the program prints the disagreement to stderr, exits 1 and prints no JSON.

- **A, bit-planes (source of the printed numbers).** Plane `a` marks cells equal to 1,
  plane `b` marks cells equal to 2, 64 cells per `uint64`. With l, c, r the three
  neighbourhood cells, s = (a_l+a_c+a_r) + 2(b_l+b_c+b_r), so
  bit0(s) = a_l^a_c^a_r and bit1(s) = maj(a_l,a_c,a_r) ^ b_l^b_c^b_r.
  The table 0,1,2,1,0,1,2 depends only on s mod 4 (0->0, 1->1, 2->2, 3->1), hence
  new a = bit0, new b = bit1 AND NOT bit0. T(n) = popcount(a) + 2*popcount(b).
  No lookup table and no integer neighbour sum appear in this simulator.
- **B, sliding window (referee).** One byte per cell, a running window sum updated by
  `s += old[i+2] - old[i-1]`, and the rule table literally as given in the statement.

Only the cells -n..n can be nonzero after n steps (the neighbourhood has radius 1), so
each step touches only that window; the arrays are sized for -N..N plus padding, so
nothing is ever truncated at the edges.

The checksum is accumulated in `math/big`. No floating point anywhere.

## How it was checked

1. Hand computation from the rule (done before running anything):
   - row 0: `1`
   - row 1: sums at -1,0,1 are 1,1,1 -> `111` (T = 3)
   - row 2: sums at -2..2 are 1,2,3,2,1 -> f gives `12121` (T = 7)
   - row 3: sums at -3..3 are 1,3,4,5,4,3,1 -> f gives `1101011` (T = 5)
   - row 4: sums at -4..4 are 1,2,2,2,1,2,2,2,1 -> `122212221` (T = 15)

   Rows 0..3 are hard-coded in the program as an assertion; row 4 was compared by eye.
   The string `12121` suggested in the brief for row 2 is correct.
   Hand values of G: G(1)=1, G(2)=3, G(3)=2, G(4)=7, giving 3, 7, 5, 15 — equal to the
   hand T values above.
2. Simulators A and B agree for all n = 0..32768 and on rows 0..32.
3. A throwaway Python script (dictionary of nonzero cells, not kept in the repository)
   reproduced T(0..3000), rows 0..32 and the checksum of `go run . 3000`.
4. The N = 32768 checksum equals the sum of (n+1)*(2*G(n)+1) computed separately in
   Python with a different G routine (G = n ^ n>>1 ^ n>>2 ^ ...), consistent with
   mismatches = 0.

## Run time

`go run .` (including compilation): about 4 s wall clock on a 4-core Linux machine.
The compiled binary: about 1.4 s CPU. Almost all of that is referee B (about 1.07e9
cell updates); simulator A alone needs about 1.7e7 word operations and is negligible.

## Ambiguities and how they were resolved

- **Integer formatting.** `docs/INDEPENDENT_PROTOCOL.md` says every integer is written
  as a decimal string; the brief for this claim says `T` and `formula` are JSON
  integers and only `checksum` is a string. The brief is the more specific instruction
  and was followed: `N`, `T`, `formula`, `mismatches` are JSON numbers, `checksum` is
  a string, `rows` are strings of digits.
- **"Inverse Gray code".** Taken exactly as defined in the statement (prefix XOR from
  the top bit), which gives 0,1,3,2,7,6,4,5,15,... as listed. Not the Gray code
  n ^ (n>>1).
- **Range of the count.** `mismatches` and `checksum` run over n = 0..N inclusive
  (N+1 values).
- **Row format.** Row n is cells -n..n left to right, 2n+1 digits, including zeros at
  the ends if any (rows are left-right symmetric, so the direction does not matter).
- **N below 255.** `T`, `formula` (256 entries) and `rows` (33 entries) are always
  printed at full length; the simulation then runs to step 255, while `mismatches` and
  `checksum` still cover only 0..N.
