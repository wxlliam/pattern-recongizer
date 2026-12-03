# graveyard — independent second implementation

Go, standard library only (`math/big`, `encoding/json`). Nothing under `hunter/`,
`areas/`, `verify/`, `debunk/` or `evidence/` was read; git was not run. Everything
is recomputed from the definitions in the brief.

Run: `cd independent/graveyard && go run .` — prints one JSON object
`{"claim":"graveyard","data":{...}}` on stdout and nothing else.
Run time: about 2 s wall clock including compilation (about 1 s of CPU) on a 4-core box.
`GRAVEYARD_DEBUG=1 go run .` additionally writes diagnostics to stderr (stdout is unchanged).

Output conventions: every integer is a decimal string (as `docs/INDEPENDENT_PROTOCOL.md`
asks; the brief allows either form). Lists are JSON lists of such strings. A search that
reaches its limit without a hit would be written as JSON `null` (this did not happen).

Files: `main.go` (JSON assembly), `combinatorics.go` (items 1, 3), `automata.go`
(items 2, 4, 7), `numbers.go` (items 5, 6, 8, 9, 10, 11).

## Result summary

All eleven items agree with the "said to be" values in the brief. No contradiction found.

| # | key | my numbers | said | match |
|---|-----|-----------|------|-------|
| 1 | ascent_catalan | first_diff_n = 9 (4861 vs C_9 = 4862); n=10: 16780 vs 16796; n=11: 58635 vs 58786 | 9 | yes |
| 2 | sandpile | first_diff_n = 28 (9 topplings vs formula 8) | 28 | yes |
| 3 | rogers_ramanujan_mimic | first_diff_n = 34 (190 vs 189) | 34 | yes |
| 4 | rule154 | formula exact for n = 3..18; predicted_38 = 608; period_of_state_1_5 = 1022 | same | yes |
| 5 | goebel | squares_start_2 = 43; cubes_start_11 = 601 | 43, 601 | yes |
| 6 | division_recurrence | first_noninteger_index = 46; digits_of_last_integer = 181754 | 46, 181754 | yes |
| 7 | moore | first_diff_step = 50; 512 vs 528 | 50, 512, 528 | yes |
| 8 | sigma_mod_12 | first_n = 31213, sigma = 39214 | 31213 | yes |
| 9 | sigma_of_tau | violations_below = 0; tau(210^6) = 2401; sigma = 2801; residue 5 | (none given) | n/a |
| 10 | nested_death | undefined_at = 684913; a_n_minus_2 = 717212 | 684913 | yes |
| 11 | gcd_steps | first_composite_n = 19385; step = 25; prime_steps_before = 55 | 19385, 25, 55 | yes |

## Method and hand checks, per item

### 1. ascent_catalan
Method: for each n = 1..11, depth-first enumeration of *all* ascent sequences
(w_1 = 0, 0 <= w_i <= 1 + asc(w_1..w_{i-1})), then a direct double loop over (i, k),
k > i+1, testing pattern A (w_i < w_k < w_{i+1}) and pattern B (w_{i+1} < w_i < w_k)
on each complete sequence. No pruning, no transfer matrix. Catalan numbers come from
the convolution recurrence C_{k+1} = sum C_i C_{k-i}.
Check: the totals enumerated are 1, 2, 5, 15, 53, 217, 1014, 5335, 31240, 201608, 1422074
(the Fishburn numbers, as they must be).
Hand check: n = 3 has the five sequences 000, 001, 010, 011, 012, none contains either
pattern (a pattern needs an adjacent jump of 2 or a descent followed by something larger
than both), so 5 = C_3. n = 4 has 15 sequences; the only one with a pattern is 0102
(positions 2,3 = 1,0 followed by 2: pattern B), so 14 = C_4.
Result: 1, 2, 5, 14, 42, 132, 429, 1430, 4861, 16780, 58635; first difference at n = 9.

### 2. sandpile
Method: literal simulation on a 49 x 49 integer grid (panics if the pile reaches the
edge; it does not). Repeated full sweeps toppling every site with >= 4 grains until a
sweep changes nothing; count topplings of the origin. By the abelian property the count
does not depend on the toppling order.
Hand check: n <= 3: 0. n = 4: one toppling. n = 8: two. n = 16: origin topples 4 times,
the four neighbours then hold 4 each and topple, returning 4 grains to the origin, which
topples a fifth time: o(16) = 5 = 4 + 1 = formula. Program agrees.
Result: first difference at n = 28 (o = 9, formula = 8); from there on the simulation is
one above the formula through n = 40.

### 3. rogers_ramanujan_mimic
Method: enumerate every partition of n (n = 0..40; 37338 partitions at n = 40) in
non-decreasing order and test both conditions on each: the gap rule exactly as stated
(j = 1-based index of the smaller part; j not a multiple of 5 needs l_{j+1} - l_j >= 2,
j a multiple of 5 needs only l_{j+1} >= l_j), and "all parts are 1 or 4 mod 5".
Check: partition totals 1, 1, 2, 3, 5, 7, 11, ... 37338 are p(n).
Hand check: n = 4: rule {4}, {1,3} = 2; product {4}, {1,1,1,1} = 2. Structural check:
with at most 5 parts the rule is the ordinary Rogers-Ramanujan "differences >= 2"
condition, so the two sides agree until a 6-part partition using the relaxed gap exists;
the smallest is 1+3+5+7+9+9 = 34, exactly where the program finds the first difference
(190 vs 189).
The empty partition is counted for n = 0 (both sides 1).

### 4. rule154
Method: lookup table for the eight neighbourhoods (asserted to encode 154); state =
bitmask, bit i = cell i, left neighbour of cell i is cell i-1, right neighbour is cell
i+1, cyclic. For n = 3..18 the whole functional graph on 2^n states is walked (each
state visited once, stamped with the walk that first reached it) and the longest cycle
recorded. Prediction n * 2^floor(log2 u), u = odd part of n, in integer arithmetic.
For n = 38 the state with live cells 1 and 5 is iterated until that exact state returns
(limit 2^24 steps).
Hand check: n = 3, 100 -> 011 -> 010 -> 101 -> 001 -> 110 -> 100, a 6-cycle = 3 * 2.
Result: longest cycles 6, 4, 20, 12, 28, 8, 72, 40, 88, 24, 104, 56, 120, 16, 272, 144
equal the prediction for every n = 3..18; predicted_38 = 608; the state {1, 5} on 38
cells recurs first after 1022 steps (1022 is not a divisor of 608, so the formula's
natural reading fails there).
Ambiguity: which neighbour is "left". It does not matter: mirroring the ring turns rule
154 into its mirror rule and turns the state {1, 5} into a rotation of itself, and
rotations commute with the rule, so the period (and the longest cycle length) is the
same under either orientation.

### 5. goebel
Method: p-adic, as suggested. For each prime p <= limit, x is tracked modulo p^k with
initial k = v_p(limit!) + 2. At step n the right-hand side (n-1)*x + x^e is computed
modulo p^k; writing n = p^v * m, it is divided by p one factor at a time — a non-zero
remainder means x(n) is not p-integral, stop for this p — then k drops by v and the
result is multiplied by m^{-1} mod p^k. Since the total loss up to the limit is
v_p(limit!), k never drops below 2 and the divisibility test is always decidable.
The answer is the minimum over primes of the first failing n. (x(n) is an integer iff
it is p-integral for all p; while every earlier term is an integer the track is exact,
and past the first failure of some other prime the track is still valid p-adically.)
Self-check built into the program: x(n) is also computed with exact big integers for
n <= 22 (squares) and n <= 11 (cubes) and compared with every prime's residue at every
one of those steps; the program panics on any mismatch. It does not.
Hand check: squares 2, 3, 5, 10, 28, 154 (e.g. x(4) = (3*5 + 25)/4 = 10); cubes
x(2) = (11 + 1331)/2 = 671.
Result: squares from 2: only p = 43 fails up to 60, at n = 43. Cubes from 11: up to 700
only p = 601 (at n = 601) and p = 643 (at n = 643) fail, so the first non-integer is 601.
Ambiguity: none really; "first n at which x(n) is not an integer" is taken as the first n
whose defining division is not exact.

### 6. division_recurrence
Method: exact `math/big`; x(n) = x(n-2) * (x(n-1) + x(n-3)) / x(n-4) with QuoRem, stop
at the first non-zero remainder (search limit 80). Digits = length of the decimal string
of x(n-1).
Hand check: x(4) = 3*(3+1)/1 = 12, x(5) = 3*(12+3)/1 = 45, x(6) = 12*(45+3)/3 = 192,
x(7) = 45*(192+12)/3 = 3060; program prints 1, 1, 3, 3, 12, 45, 192, 3060, 49680.
Result: first inexact division at n = 46; x(45) has 181754 decimal digits.

### 7. moore
Method: boolean grid of side 2*(52+3)+1, single live cell in the centre, 52 synchronous
steps, neighbour count by the eight explicit offsets. Rule X: birth on 1, 6, 8, no
survival. Rule Y: birth on 1, 6, 8, survival on 1, 6, 8. The pattern grows at most one
cell per step so the grid border is never reached.
Hand check: step 1 = the 8 neighbours (each sees exactly one live cell; the centre dies
in both rules, having 0 neighbours). Step 2: the four cells (+-2, +-2) each see one live
cell, the centre sees 8, every other candidate sees 2 or 3; ring cells have 2 or 4 live
neighbours so they die under Y as well: population 5 for both. Program: 1, 8, 5, 32, ...
Result: populations identical for steps 0..49; step 50: 512 (X) vs 528 (Y); then
2888 vs 2952 and 464 vs 480.

### 8. sigma_mod_12
Method: sigma by trial division up to sqrt(n) for n = 1, 2, 3, ... until the residue is 10.
Hand check: 31213 = 7^4 * 13, sigma = 2801 * 14 = 39214 = 12 * 3267 + 10.
Result: first_n = 31213, sigma = 39214.

### 9. sigma_of_tau
Method: tau and sigma both by trial division up to the square root; n = 1..300000
checked one by one; 210^6 built by repeated multiplication (85766121000000, fits in
int64) and its divisors counted by the same trial-division loop (about 9.3 million
iterations), no use of the factorisation.
Hand check: 210^6 = (2*3*5*7)^6, tau = (6+1)^4 = 2401 = 7^4, sigma(2401) = 1+7+49+343+2401
= 2801 = 12*233 + 5.
Result: 0 violations in 1..300000; tau = 2401, sigma_of_tau = 2801, residue 5.

### 10. nested_death
Method: plain array, a(n) = a(n - a(n-2)) + a(n - 2 - a(n-3)), stopping at the first n
where either index is outside 1..n-1 (search limit 2*10^7).
Hand check: a(5) = a(5-2) + a(3-1) = 2 + 1 = 3; a(6) = a(6-2) + a(4-2) = 2 + 1 = 3;
a(7) = a(7-3) + a(5-2) = 2 + 2 = 4. Program: 1, 1, 2, 2, 3, 3, 4, 5, 5, 5, 5, 7.
Result: undefined at n = 684913, where a(n-2) = a(684911) = 717212 > n, so the first
index n - a(n-2) = -32299 is out of range (the second index, 258317, is fine).

### 11. gcd_steps
Method: machine integers (n^2 < 4*10^8 at the answer), Euclid's gcd, trial-division
primality. Steps equal to 1 are neither prime nor composite and are skipped; the first
step that is > 1 and not prime ends the search (limit 2*10^6).
Hand check: a = 9, 10, 11, 12, 13, 14 for n = 1..6 (all gcds 1), n = 7: gcd(49, 14) = 7,
a = 21; then 22, 23, 24, 25, 26 and n = 13: gcd(169, 26) = 13.
Result: first composite step at n = 19385, step 25, preceded by 55 prime steps.

## Ambiguities and how they were resolved
- Integer encoding: decimal strings everywhere (protocol), including list entries and the
  values of the `longest_cycle` / `predicted` objects; their keys are "3".."18".
- Item 3: index j is the 1-based position of the smaller part in the non-decreasing
  listing; the empty partition counts for n = 0.
- Item 4: orientation of "left" is immaterial (argument above); "period" = number of
  steps until the exact start state first recurs.
- Item 5: only primes <= the search limit are tracked, which is sufficient because
  denominators can only come from dividing by 2..n.
- Item 6: "digits_of_last_integer" = decimal digits of x(n-1), n the first inexact index.
- Item 9: "violations" = n with sigma(tau(n)) mod 12 in {5, 10, 11}; 1 <= n <= 300000 inclusive.
- Item 11: "prime_steps_before" counts steps at n' < first_composite_n that are prime;
  steps equal to 1 are not counted.
