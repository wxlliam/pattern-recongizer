// Claim 6: restricted ascent sequences versus standard Young tableaux with
// at most five rows. Standard library only, integer arithmetic only.
//
// Output: one JSON object on stdout. Progress and self-check messages go to
// stderr. The program exits non-zero only when two of its own methods for the
// SAME quantity disagree; a disagreement between the two sides of the claim
// is reported through the "mismatches" key and does not change the exit code.
package main

import (
	"encoding/json"
	"fmt"
	"math/big"
	"os"
	"sort"
	"time"
)

const N = 15

// bruteMax is the largest length for which every ascent sequence is generated
// and filtered by the literal conditions (i) and (ii).
const bruteMax = 11

// genMax is the largest size for which tableaux are generated one by one.
const genMax = 12

const maxRows = 5

func die(format string, args ...interface{}) {
	fmt.Fprintf(os.Stderr, "SELF-CHECK FAILED: "+format+"\n", args...)
	os.Exit(1)
}

// ---------------------------------------------------------------------------
// Side 1, main method: depth-first growth of the words, pruning as we go.
//
// The set A_n is closed under taking prefixes (both conditions only forbid
// configurations, and the ascent-sequence bound for position i only looks at
// the prefix), so one search to depth N visits every member of every A_n once.
//
// State carried down the search:
//   last    last letter
//   asc     number of ascents so far
//   up      whether the last step was an ascent
//   banned  bit v set  <=>  some earlier ascent (a,b) has a < v < b, and the
//           top of that ascent is already at least one position behind us,
//           so v may not be used any more
// ---------------------------------------------------------------------------

type wordSearch struct {
	count [N + 1][N + 1]uint64 // count[n][k]
	word  [N]int
	four  []string
}

func (s *wordSearch) grow(length, last, asc int, up bool, banned uint32) {
	s.count[length][asc]++
	if length == 4 {
		b := make([]byte, 4)
		for i := 0; i < 4; i++ {
			b[i] = byte('0' + s.word[i])
		}
		s.four = append(s.four, string(b))
	}
	if length == N {
		return
	}
	for v := 0; v <= asc+1; v++ {
		if banned&(1<<uint(v)) != 0 {
			continue
		}
		if v > last {
			if up {
				continue // would be two ascents in a row
			}
			// values strictly between last and v become unusable from the
			// position after v onwards
			var between uint32
			for x := last + 1; x < v; x++ {
				between |= 1 << uint(x)
			}
			s.word[length] = v
			s.grow(length+1, v, asc+1, true, banned|between)
		} else {
			s.word[length] = v
			s.grow(length+1, v, asc, false, banned)
		}
	}
}

// ---------------------------------------------------------------------------
// Side 1, second method: generate ALL ascent sequences of each length up to
// bruteMax from the definition, recomputing everything from scratch on the
// finished word, and test conditions (i) and (ii) by plain loops.
// ---------------------------------------------------------------------------

func ascentsOf(w []int) int {
	a := 0
	for j := 0; j+1 < len(w); j++ {
		if w[j] < w[j+1] {
			a++
		}
	}
	return a
}

func isAscentSequence(w []int) bool {
	if len(w) == 0 || w[0] != 0 {
		return false
	}
	for i := 1; i < len(w); i++ {
		if w[i] < 0 || w[i] > 1+ascentsOf(w[:i]) {
			return false
		}
	}
	return true
}

func condOne(w []int) bool {
	for i := 0; i+2 < len(w); i++ {
		if w[i] < w[i+1] && w[i+1] < w[i+2] {
			return false
		}
	}
	return true
}

func condTwo(w []int) bool {
	for i := 0; i+1 < len(w); i++ {
		for k := i + 2; k < len(w); k++ {
			if w[i] < w[k] && w[k] < w[i+1] {
				return false
			}
		}
	}
	return true
}

type bruteResult struct {
	count [bruteMax + 1][bruteMax + 1]uint64
	total [bruteMax + 1]uint64 // all ascent sequences, unrestricted
	four  []string
}

func bruteAll(n int, w []int, res *bruteResult) {
	if len(w) == n {
		if !isAscentSequence(w) {
			die("generator produced a non ascent sequence %v", w)
		}
		res.total[n]++
		if condOne(w) && condTwo(w) {
			res.count[n][ascentsOf(w)]++
			if n == 4 {
				b := make([]byte, 4)
				for i := range w {
					b[i] = byte('0' + w[i])
				}
				res.four = append(res.four, string(b))
			}
		}
		return
	}
	top := 1 + ascentsOf(w)
	for v := 0; v <= top; v++ {
		bruteAll(n, append(w, v), res)
	}
}

// ---------------------------------------------------------------------------
// Side 2, method A: grow shapes one cell at a time. ways[shape] = number of
// standard fillings of that shape = number of chains of shapes leading to it.
// ---------------------------------------------------------------------------

type shape [maxRows]int

func tableauxByGrowth() [N + 1]*big.Int {
	var out [N + 1]*big.Int
	cur := map[shape]*big.Int{{}: big.NewInt(1)}
	out[0] = big.NewInt(1)
	for n := 1; n <= N; n++ {
		next := make(map[shape]*big.Int)
		for sh, c := range cur {
			for r := 0; r < maxRows; r++ {
				if r == 0 || sh[r] < sh[r-1] {
					t := sh
					t[r]++
					if next[t] == nil {
						next[t] = big.NewInt(0)
					}
					next[t].Add(next[t], c)
				}
			}
		}
		sum := big.NewInt(0)
		for _, c := range next {
			sum.Add(sum, c)
		}
		out[n] = sum
		cur = next
	}
	return out
}

// ---------------------------------------------------------------------------
// Side 2, method B: hook length formula summed over partitions of n with at
// most five parts.
// ---------------------------------------------------------------------------

func hookCount(sh []int, n int) *big.Int {
	num := big.NewInt(1)
	for i := 2; i <= n; i++ {
		num.Mul(num, big.NewInt(int64(i)))
	}
	den := big.NewInt(1)
	for i := 0; i < len(sh); i++ {
		for j := 0; j < sh[i]; j++ {
			arm := sh[i] - j - 1
			leg := 0
			for r := i + 1; r < len(sh); r++ {
				if sh[r] > j {
					leg++
				}
			}
			den.Mul(den, big.NewInt(int64(arm+leg+1)))
		}
	}
	q, r := new(big.Int).QuoRem(num, den, new(big.Int))
	if r.Sign() != 0 {
		die("hook product does not divide n! for shape %v", sh)
	}
	return q
}

func partitions(n, maxPart, partsLeft int, prefix []int, visit func([]int)) {
	if n == 0 {
		visit(prefix)
		return
	}
	if partsLeft == 0 {
		return
	}
	for p := min(n, maxPart); p >= 1; p-- {
		partitions(n-p, p, partsLeft-1, append(prefix, p), visit)
	}
}

func tableauxByHooks() [N + 1]*big.Int {
	var out [N + 1]*big.Int
	for n := 0; n <= N; n++ {
		sum := big.NewInt(0)
		partitions(n, n, maxRows, nil, func(sh []int) {
			sum.Add(sum, hookCount(sh, n))
		})
		out[n] = sum
	}
	return out
}

// ---------------------------------------------------------------------------
// Side 2, method C: write the tableaux down one by one (entry m goes at the
// end of some row that stays no longer than the row above it).
// ---------------------------------------------------------------------------

func genTableaux(n, rowLimit int, visit func(rows [][]int)) {
	rows := make([][]int, 0, rowLimit)
	var place func(m int)
	place = func(m int) {
		if m > n {
			visit(rows)
			return
		}
		for r := 0; r < len(rows); r++ {
			if r == 0 || len(rows[r]) < len(rows[r-1]) {
				rows[r] = append(rows[r], m)
				place(m + 1)
				rows[r] = rows[r][:len(rows[r])-1]
			}
		}
		if len(rows) < rowLimit {
			rows = append(rows, []int{m})
			place(m + 1)
			rows = rows[:len(rows)-1]
		}
	}
	place(1)
}

// isStandard re-checks a generated filling against the definition.
func isStandard(rows [][]int, n int) bool {
	seen := make([]bool, n+1)
	cells := 0
	for r := range rows {
		if len(rows[r]) == 0 {
			return false
		}
		if r > 0 && len(rows[r]) > len(rows[r-1]) {
			return false
		}
		for c, x := range rows[r] {
			if x < 1 || x > n || seen[x] {
				return false
			}
			seen[x] = true
			cells++
			if c > 0 && rows[r][c-1] >= x {
				return false
			}
			if r > 0 && rows[r-1][c] >= x {
				return false
			}
		}
	}
	return cells == n
}

// ---------------------------------------------------------------------------
// Refinement formula: C(n,2k) * (Cat_k * Cat_{k+2} - Cat_{k+1}^2).
// ---------------------------------------------------------------------------

func binomTable(size int) [][]*big.Int {
	t := make([][]*big.Int, size+1)
	for i := 0; i <= size; i++ {
		t[i] = make([]*big.Int, i+1)
		for j := 0; j <= i; j++ {
			if j == 0 || j == i {
				t[i][j] = big.NewInt(1)
			} else {
				t[i][j] = new(big.Int).Add(t[i-1][j-1], t[i-1][j])
			}
		}
	}
	return t
}

func catalans(count int, binom [][]*big.Int) []*big.Int {
	// by the convolution recurrence
	cat := make([]*big.Int, count)
	cat[0] = big.NewInt(1)
	for m := 1; m < count; m++ {
		s := big.NewInt(0)
		for i := 0; i < m; i++ {
			s.Add(s, new(big.Int).Mul(cat[i], cat[m-1-i]))
		}
		cat[m] = s
	}
	// cross-check against C(2m,m)/(m+1)
	for m := 0; m < count; m++ {
		q, r := new(big.Int).QuoRem(binom[2*m][m], big.NewInt(int64(m+1)), new(big.Int))
		if r.Sign() != 0 || q.Cmp(cat[m]) != 0 {
			die("Catalan number %d: recurrence %s, closed form %s", m, cat[m], q)
		}
	}
	return cat
}

// ---------------------------------------------------------------------------

type output struct {
	Claim int  `json:"claim"`
	Data  data `json:"data"`
}

type data struct {
	N                int        `json:"N"`
	Sequences        []uint64   `json:"sequences"`
	Tableaux         []uint64   `json:"tableaux"`
	ByAscents        [][]uint64 `json:"by_ascents"`
	ByAscentsFormula [][]uint64 `json:"by_ascents_formula"`
	Mismatches       int        `json:"mismatches"`
	SequencesN4      []string   `json:"sequences_n4"`
	TableauxN4       []string   `json:"tableaux_n4"`
}

func toU64(x *big.Int) uint64 {
	if !x.IsUint64() {
		die("value %s does not fit in 64 bits", x)
	}
	return x.Uint64()
}

func equalStrings(a, b []string) bool {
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

func main() {
	start := time.Now()

	// ---- words, main search --------------------------------------------
	var ws wordSearch
	ws.word[0] = 0
	ws.grow(1, 0, 0, false, 0)
	fmt.Fprintf(os.Stderr, "word search done after %v\n", time.Since(start))

	for n := 1; n <= N; n++ {
		for k := n/2 + 1; k <= N; k++ {
			if ws.count[n][k] != 0 {
				die("length %d has a word with %d ascents, above floor(n/2)", n, k)
			}
		}
	}

	// ---- words, literal brute force on small lengths --------------------
	var br bruteResult
	for n := 1; n <= bruteMax; n++ {
		w := make([]int, 1, n) // w_1 = 0 is forced
		bruteAll(n, w, &br)
	}
	// unrestricted ascent sequences: 1, 2, 5, 15, 53, 217, ... (sanity anchor
	// for the generator; these are the Fishburn numbers)
	fishburn := []uint64{1, 1, 2, 5, 15, 53, 217, 1014, 5335, 31240, 201608, 1422074}
	for n := 1; n <= bruteMax; n++ {
		if br.total[n] != fishburn[n] {
			die("unrestricted ascent sequences of length %d: got %d, expected %d", n, br.total[n], fishburn[n])
		}
		for k := 0; k <= bruteMax; k++ {
			if br.count[n][k] != ws.count[n][k] {
				die("length %d, %d ascents: search %d, brute force %d", n, k, ws.count[n][k], br.count[n][k])
			}
		}
	}
	seq4 := append([]string(nil), ws.four...)
	sort.Strings(seq4)
	brute4 := append([]string(nil), br.four...)
	sort.Strings(brute4)
	if !equalStrings(seq4, brute4) {
		die("members of A_4 differ: search %v, brute force %v", seq4, brute4)
	}
	fmt.Fprintf(os.Stderr, "brute force up to length %d agrees, after %v\n", bruteMax, time.Since(start))

	// ---- tableaux --------------------------------------------------------
	growth := tableauxByGrowth()
	hooks := tableauxByHooks()
	for n := 0; n <= N; n++ {
		if growth[n].Cmp(hooks[n]) != 0 {
			die("tableaux with %d cells: growth %s, hook formula %s", n, growth[n], hooks[n])
		}
	}
	for n := 1; n <= genMax; n++ {
		var c uint64
		bad := false
		genTableaux(n, maxRows, func(rows [][]int) {
			c++
			if n <= 8 && !isStandard(rows, n) {
				bad = true
			}
		})
		if bad {
			die("generator produced a non standard filling at size %d", n)
		}
		if growth[n].Cmp(new(big.Int).SetUint64(c)) != 0 {
			die("tableaux with %d cells: growth %s, one-by-one generation %d", n, growth[n], c)
		}
	}
	var tab4 []string
	genTableaux(4, 4, func(rows [][]int) {
		if !isStandard(rows, 4) {
			die("non standard filling of size 4: %v", rows)
		}
		s := ""
		for r := range rows {
			if r > 0 {
				s += "/"
			}
			for _, x := range rows[r] {
				s += string(rune('0' + x))
			}
		}
		tab4 = append(tab4, s)
	})
	sort.Strings(tab4)
	for i := 1; i < len(tab4); i++ {
		if tab4[i] == tab4[i-1] {
			die("duplicate tableau %s", tab4[i])
		}
	}
	// with four cells no tableau has more than four rows, so the list must
	// have as many entries as the at-most-five-rows count
	if growth[4].Cmp(big.NewInt(int64(len(tab4)))) != 0 {
		die("size 4: listed %d tableaux, counted %s", len(tab4), growth[4])
	}
	fmt.Fprintf(os.Stderr, "tableaux done after %v\n", time.Since(start))

	// ---- formula ----------------------------------------------------------
	binom := binomTable(2*(N/2+2) + 2)
	cat := catalans(N/2+3, binom)

	d := data{N: N}
	mismatchTotals := 0
	mismatchRefined := 0
	for n := 1; n <= N; n++ {
		var total uint64
		row := make([]uint64, n/2+1)
		frow := make([]uint64, n/2+1)
		for k := 0; k <= n/2; k++ {
			row[k] = ws.count[n][k]
			total += row[k]
			f := new(big.Int).Mul(cat[k], cat[k+2])
			f.Sub(f, new(big.Int).Mul(cat[k+1], cat[k+1]))
			f.Mul(f, binom[n][2*k])
			if f.Sign() < 0 {
				die("formula value negative at n=%d k=%d", n, k)
			}
			frow[k] = toU64(f)
		}
		t := toU64(growth[n])
		d.Sequences = append(d.Sequences, total)
		d.Tableaux = append(d.Tableaux, t)
		d.ByAscents = append(d.ByAscents, row)
		d.ByAscentsFormula = append(d.ByAscentsFormula, frow)
		if total != t {
			mismatchTotals++
			fmt.Fprintf(os.Stderr, "MISMATCH n=%d: sequences %d, tableaux %d\n", n, total, t)
		}
		same := true
		for k := range row {
			if row[k] != frow[k] {
				same = false
			}
		}
		if !same {
			mismatchRefined++
			fmt.Fprintf(os.Stderr, "MISMATCH n=%d: by ascents %v, formula %v\n", n, row, frow)
		}
	}
	d.Mismatches = mismatchTotals + mismatchRefined
	d.SequencesN4 = seq4
	d.TableauxN4 = tab4

	enc, err := json.Marshal(output{Claim: 6, Data: d})
	if err != nil {
		die("json: %v", err)
	}
	fmt.Println(string(enc))
	fmt.Fprintf(os.Stderr, "total time %v, mismatches %d (totals %d, refined %d)\n",
		time.Since(start), d.Mismatches, mismatchTotals, mismatchRefined)
}
