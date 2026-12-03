// Claim 4: involutions of {1..n}, written in cycle notation with each
// 2-cycle as (larger smaller) and cycles sorted by smallest element; the
// parentheses are erased and the resulting word is read as a permutation
// i -> w_i.  We count how often that permutation is one n-cycle.
//
// Standard library only, integer arithmetic only.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"sort"
	"strings"
)

const N = 14

// stats holds everything recorded for one value of n.
type stats struct {
	n        int
	invs     int64
	single   int64
	byPairs  []int64 // index k = number of 2-cycles
	cycOf1   []int64 // index l-1, l = length of the cycle through 1
	pairHist []int64 // number of involutions with k 2-cycles (self-check only)
}

func blankStats(n int) *stats {
	return &stats{
		n:        n,
		byPairs:  make([]int64, n/2+1),
		cycOf1:   make([]int64, n),
		pairHist: make([]int64, n/2+1),
	}
}

// ---------------------------------------------------------------------
// Method A: direct generation.  The smallest unused element a is either a
// fixed point (word gets "a") or is matched with some unused b > a (word
// gets "b a").  Because a is always the smallest unused element, cycles
// come out already ordered by their smallest element.
// ---------------------------------------------------------------------

type gen struct {
	n    int
	word [N + 1]int // word[1..n]
	st   *stats
}

func (g *gen) rec(used uint32, pos int, pairs int) {
	n := g.n
	if pos > n {
		g.leaf(pairs)
		return
	}
	a := 1
	for used&(1<<uint(a)) != 0 {
		a++
	}
	used |= 1 << uint(a)
	// fixed point
	g.word[pos] = a
	g.rec(used, pos+1, pairs)
	// 2-cycle (b a) with b > a
	for b := a + 1; b <= n; b++ {
		if used&(1<<uint(b)) != 0 {
			continue
		}
		g.word[pos] = b
		g.word[pos+1] = a
		g.rec(used|1<<uint(b), pos+2, pairs+1)
	}
}

func (g *gen) leaf(pairs int) {
	n := g.n
	// length of the orbit of 1 under i -> word[i]
	l := 1
	for x := g.word[1]; x != 1; x = g.word[x] {
		l++
	}
	st := g.st
	st.invs++
	st.pairHist[pairs]++
	st.cycOf1[l-1]++
	if l == n {
		st.single++
		st.byPairs[pairs]++
	}
}

func methodA(n int) *stats {
	g := &gen{n: n, st: blankStats(n)}
	g.rec(0, 1, 0)
	return g.st
}

// ---------------------------------------------------------------------
// Method B (naive, small n only): run through all n! permutations in
// lexicographic order, keep those with p(p(i)) = i, build the cycle list
// explicitly, sort it by smallest element, print it, strip parentheses,
// and analyse the word with a full cycle decomposition.
// ---------------------------------------------------------------------

func nextPerm(p []int) bool {
	i := len(p) - 2
	for i >= 0 && p[i] >= p[i+1] {
		i--
	}
	if i < 0 {
		return false
	}
	j := len(p) - 1
	for p[j] <= p[i] {
		j--
	}
	p[i], p[j] = p[j], p[i]
	for l, r := i+1, len(p)-1; l < r; l, r = l+1, r-1 {
		p[l], p[r] = p[r], p[l]
	}
	return true
}

// cycleText returns the cycle notation of the involution p (0-based slice
// holding 1-based values) in the prescribed format, plus the number of
// 2-cycles.
func cycleText(p []int) (string, int) {
	type cyc struct{ lo, hi int }
	var cs []cyc
	n := len(p)
	for i := n; i >= 1; i-- { // deliberately collected out of order
		v := p[i-1]
		if v == i {
			cs = append(cs, cyc{i, i})
		} else if v < i {
			cs = append(cs, cyc{v, i})
		}
	}
	sort.Slice(cs, func(x, y int) bool { return cs[x].lo < cs[y].lo })
	var sb strings.Builder
	pairs := 0
	for _, c := range cs {
		if c.lo == c.hi {
			fmt.Fprintf(&sb, "(%d)", c.lo)
		} else {
			fmt.Fprintf(&sb, "(%d %d)", c.hi, c.lo)
			pairs++
		}
	}
	return sb.String(), pairs
}

// wordFromText erases parentheses and reads the integers left to right.
func wordFromText(s string) []int {
	s = strings.NewReplacer("(", " ", ")", " ").Replace(s)
	var w []int
	for _, f := range strings.Fields(s) {
		v := 0
		for _, ch := range f {
			v = v*10 + int(ch-'0')
		}
		w = append(w, v)
	}
	return w
}

// cycleLengths gives the lengths of all cycles of i -> w[i-1], and the
// length of the one through 1.
func cycleLengths(w []int) (all []int, through1 int) {
	n := len(w)
	seen := make([]bool, n+1)
	for s := 1; s <= n; s++ {
		if seen[s] {
			continue
		}
		l := 0
		for x := s; !seen[x]; x = w[x-1] {
			seen[x] = true
			l++
		}
		all = append(all, l)
		if s == 1 {
			through1 = l
		}
	}
	return
}

type example struct {
	Word        string `json:"word"`
	Cycles      string `json:"cycles"`
	SingleCycle bool   `json:"single_cycle"`
}

func methodB(n int) (*stats, []example) {
	st := blankStats(n)
	var exs []example
	p := make([]int, n)
	for i := range p {
		p[i] = i + 1
	}
	for {
		inv := true
		for i := 1; i <= n; i++ {
			if p[p[i-1]-1] != i {
				inv = false
				break
			}
		}
		if inv {
			txt, pairs := cycleText(p)
			w := wordFromText(txt)
			if len(w) != n {
				fail("method B: word of wrong length for %v", p)
			}
			all, l1 := cycleLengths(w)
			st.invs++
			st.pairHist[pairs]++
			st.cycOf1[l1-1]++
			one := len(all) == 1
			if one {
				st.single++
				st.byPairs[pairs]++
			}
			if n <= 9 {
				var sb strings.Builder
				for _, v := range w {
					sb.WriteByte(byte('0' + v))
				}
				exs = append(exs, example{sb.String(), txt, one})
			}
		}
		if !nextPerm(p) {
			break
		}
	}
	return st, exs
}

// ---------------------------------------------------------------------

func fail(format string, a ...interface{}) {
	fmt.Fprintf(os.Stderr, "SELF-CHECK FAILED: "+format+"\n", a...)
	os.Exit(1)
}

func sameSlice(a, b []int64) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

func sum(a []int64) int64 {
	var s int64
	for _, v := range a {
		s += v
	}
	return s
}

func main() {
	const smallMax = 9 // method B range: 9! = 362880 permutations

	// I(m) by the recurrence in the statement.
	I := make([]int64, N+1)
	I[0], I[1] = 1, 1
	for m := 2; m <= N; m++ {
		I[m] = I[m-1] + int64(m-1)*I[m-2]
	}

	// Pascal triangle and factorial-free formula for the number of
	// involutions with k 2-cycles: C(n,2k) * (2k-1)!!.
	var binom [N + 1][N + 1]int64
	for i := 0; i <= N; i++ {
		binom[i][0] = 1
		for j := 1; j <= i; j++ {
			binom[i][j] = binom[i-1][j-1]
			if j <= i-1 {
				binom[i][j] += binom[i-1][j]
			}
		}
	}

	all := make([]*stats, N+1)
	for n := 1; n <= N; n++ {
		fmt.Fprintf(os.Stderr, "n=%d ...\n", n)
		st := methodA(n)
		all[n] = st

		// internal consistency
		if sum(st.byPairs) != st.single {
			fail("n=%d: by_pairs does not sum to single_cycles", n)
		}
		if sum(st.cycOf1) != st.invs {
			fail("n=%d: cycle_of_1 does not sum to involutions", n)
		}
		if st.cycOf1[n-1] != st.single {
			fail("n=%d: cycle_of_1[n] differs from single_cycles", n)
		}
		for k := 0; k <= n/2; k++ {
			df := int64(1) // (2k-1)!!
			for j := 1; j <= 2*k-1; j += 2 {
				df *= int64(j)
			}
			if st.pairHist[k] != binom[n][2*k]*df {
				fail("n=%d k=%d: count of involutions with k 2-cycles is %d, formula gives %d",
					n, k, st.pairHist[k], binom[n][2*k]*df)
			}
		}
	}

	// naive cross-check on small sizes
	var examples []example
	for n := 1; n <= smallMax; n++ {
		b, exs := methodB(n)
		a := all[n]
		if a.invs != b.invs || a.single != b.single ||
			!sameSlice(a.byPairs, b.byPairs) || !sameSlice(a.cycOf1, b.cycOf1) ||
			!sameSlice(a.pairHist, b.pairHist) {
			fail("n=%d: generation and naive enumeration disagree", n)
		}
		if n == 4 {
			examples = exs
		}
	}
	sort.Slice(examples, func(i, j int) bool { return examples[i].Word < examples[j].Word })
	if len(examples) != 10 {
		fail("n=4: expected 10 words, got %d", len(examples))
	}
	// the worked example of the statement
	found := false
	for _, e := range examples {
		if e.Cycles == "(3 1)(4 2)" {
			found = true
			if e.Word != "3142" {
				fail("statement example: (3 1)(4 2) gave word %s", e.Word)
			}
		}
	}
	if !found {
		fail("statement example (3 1)(4 2) not produced")
	}

	// the claim (NOT a self-check: a disagreement is reported, not fatal)
	mismatches := 0
	for n := 2; n <= N; n++ {
		if all[n].single != I[n-2] {
			mismatches++
			fmt.Fprintf(os.Stderr, "CONTRADICTION n=%d: single_cycles=%d, I(n-2)=%d\n",
				n, all[n].single, I[n-2])
		}
	}
	for n := 1; n <= N; n++ {
		if all[n].invs != I[n] {
			mismatches++
			fmt.Fprintf(os.Stderr, "CONTRADICTION n=%d: involutions=%d, I(n)=%d\n",
				n, all[n].invs, I[n])
		}
	}

	invs := make([]int64, 0, N)
	single := make([]int64, 0, N)
	byPairs := make([][]int64, 0, N)
	cycOf1 := make([][]int64, 0, N)
	for n := 1; n <= N; n++ {
		invs = append(invs, all[n].invs)
		single = append(single, all[n].single)
		byPairs = append(byPairs, all[n].byPairs)
		cycOf1 = append(cycOf1, all[n].cycOf1)
	}

	type data struct {
		N            int       `json:"N"`
		Involutions  []int64   `json:"involutions"`
		SingleCycles []int64   `json:"single_cycles"`
		ByPairs      [][]int64 `json:"by_pairs"`
		CycleOf1     [][]int64 `json:"cycle_of_1"`
		Mismatches   int       `json:"mismatches"`
		ExamplesN4   []example `json:"examples_n4"`
	}
	out := struct {
		Claim int  `json:"claim"`
		Data  data `json:"data"`
	}{4, data{N, invs, single, byPairs, cycOf1, mismatches, examples}}

	enc, err := json.Marshal(out)
	if err != nil {
		fail("json: %v", err)
	}
	fmt.Println(string(enc))
}
