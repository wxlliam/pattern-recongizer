# Claim 3 - independent recomputation (Go, standard library only)

## What is computed

For every word length r = 2..7, every binary word B of length r and every ring
size n = r+1..16 (2496 (word, n) pairs in total), the map G_B on the 2^n states
is tabulated and four statistics of its arrow diagram are computed: leaves,
recurrent states, cycle lengths with multiplicities, and the longest run-in.
Words of one length are grouped by overlap set (33 classes over r = 2..7) and,
for each (r, overlap set, n), all words of the class are compared with the
first word of the class. The two maps B = 100 and B = 110 on n = 6 are printed
in full together with their in-degree histograms.

## Result

`disagreements` = 0: in all 33 classes and all ring sizes up to 16 every word
of a class gives the same four statistics. The numbers do not contradict the
statement. The example confirms the parenthetical remark of the statement:
100 and 110 on n = 6 have the same four statistics but different in-degree
histograms ([[0,6],[1,52],[2,6]] against [[0,6],[1,54],[2,3],[4,1]]), so the
diagrams are not isomorphic.

## Method

Three computations that share no code beyond the output type, compared inside
the program (non-zero exit on any difference):

* A (all 2496 graphs): the map table is built with whole-word operations
  (flip mask = AND over j of the state rotated by j, complemented where
  b_j = 0). Leaves are states of in-degree 0; recurrent states are what is
  left after repeatedly removing in-degree-0 states; run-in is obtained by
  going through the removal order backwards (distance = distance of image
  + 1); cycles are traced among the remaining states.
* B (all 2496 graphs): the map table is built cell by cell from the wording
  of the statement. Each unvisited state is followed until the path meets
  itself (a cycle is found, its length recorded) or meets a state whose
  distance to its cycle is already known; distances are then filled in along
  the path. Leaves are counted from an "is an image" flag array.
* C (the 984 graphs with n <= 10): literal definitions. A state is a leaf if a
  scan of all states finds no preimage; x is recurrent if G^t(x) = x for some
  1 <= t <= 2^n, the least such t being its period; the number of cycles of
  length L is (number of states of period L) / L (divisibility is checked);
  run-in is the largest number of steps a state needs to hit a recurrent
  state.

Further checks: the two map tables are compared entry by entry for every
graph; the cycle lengths times multiplicities must add up to the recurrent
count; the overlap set is computed twice (index loop and string slices); the
n = 6 examples are recomputed and compared with the main table, and their
in-degree-0 count is compared with the leaf count.

The final numbers printed are those of method A (identical to B everywhere and
to C where C runs).

## Running time

`go run .` takes about 11-12 s wall time on the shared 4-core machine
(4 worker goroutines; most of the time is method C and the cell-by-cell
tables). Output is about 34 kB of JSON on stdout; two progress lines go to
stderr.

## Points of the statement that needed a decision

* "Increasing order as binary numbers" for the words: b_1 is taken as the most
  significant digit, which is the same as lexicographic order of the strings
  (all words of a class have the same length), as the statement itself says.
* State encoding (bit i = cell i) is only prescribed for the n = 6 example;
  the same encoding is used everywhere, and the statistics do not depend on it.
* A fixed state counts as a cycle of length 1 (t = 1 in the definition).
* "disagreements" is counted once per (r, overlap set, n) triple in which at
  least one word differs from the first word of the class, however many words
  differ. "Same statistics" means all four of leaves, recurrent, run_in and
  the full cycle list.
* Overlap sets are compared as plain sets of k in 1..r-1; classes are formed
  per word length only (words of different lengths are never compared).
* The "indegree" list contains only the degrees d that occur, including d = 0.
* Nothing else was found ambiguous.

## Observations (not part of the claim)

* Every class is closed under complement and reversal of the word, which is
  expected from the symmetries of the ring; the content of the claim is that
  classes also merge words not related by those symmetries (for example the
  40 words of length 7 with empty overlap set).
* Two different classes can agree on some ring sizes (for example r = 7,
  overlap sets [5] and [5,6] agree for n = 8, 9, 10), so the overlap set is
  not always separated by a single n.
