// Claim 5: fixed points in the class of permutations with no decreasing
// subsequence of length 3 and no three consecutive entries in the relative
// order low, high, middle.
//
// Three enumerations that share no code path for the membership test:
//
//	A (primary)  structural generation: every entry is either a left-to-right
//	             maximum or the smallest value not yet used.
//	B (check)    plain prefix backtracking over all values, testing the
//	             definition of condition (i) on each prefix by a scan.
//	C (check)    all n! permutations for small n, conditions tested literally.
//
// Standard library only, integers only.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"time"
)

const (
	nMax      = 14 // sizes for the class itself
	nSiblings = 12 // sizes for the comparison classes
	nNaive    = 10 // sizes covered by the n! check
)

// consecutive orders that can be forbidden; "" means condition (i) alone.
var orders = []string{"123", "132", "213", "231", "312"}

type tally struct {
	count int64
	fixed int64
	hist  []int64 // hist[k]  = members with exactly k fixed points, k = 0..n
	bypos []int64 // bypos[i] = members with s(i+1) = i+1
}

func emptyTally(n int) *tally {
	return &tally{hist: make([]int64, n+1), bypos: make([]int64, n)}
}

func (t *tally) add(p []int) {
	k := 0
	for i, v := range p {
		if v == i+1 {
			k++
			t.bypos[i]++
		}
	}
	t.count++
	t.fixed += int64(k)
	t.hist[k]++
}

func sameTally(a, b *tally) bool {
	if a.count != b.count || a.fixed != b.fixed || len(a.hist) != len(b.hist) || len(a.bypos) != len(b.bypos) {
		return false
	}
	for i := range a.hist {
		if a.hist[i] != b.hist[i] {
			return false
		}
	}
	for i := range a.bypos {
		if a.bypos[i] != b.bypos[i] {
			return false
		}
	}
	return true
}

// ---------------------------------------------------------------- method A

// rankCode returns the relative order of three distinct values as a number
// such as 132 (first is lowest, second is highest, third is in the middle).
func rankCode(a, b, c int) int {
	ra, rb, rc := 1, 1, 1
	if a > b {
		ra++
	} else {
		rb++
	}
	if a > c {
		ra++
	} else {
		rc++
	}
	if b > c {
		rb++
	} else {
		rc++
	}
	return ra*100 + rb*10 + rc
}

func orderCode(s string) int {
	if s == "" {
		return 0
	}
	return int(s[0]-'0')*100 + int(s[1]-'0')*10 + int(s[2]-'0')
}

type genA struct {
	n      int
	forbid int
	p      []int
	used   []bool
	t      *tally
}

func (g *genA) place(pos, curmax, v int) {
	if g.forbid != 0 && pos >= 2 && rankCode(g.p[pos-2], g.p[pos-1], v) == g.forbid {
		return
	}
	g.p[pos] = v
	g.used[v] = true
	nm := curmax
	if v > nm {
		nm = v
	}
	g.rec(pos+1, nm)
	g.used[v] = false
}

func (g *genA) rec(pos, curmax int) {
	if pos == g.n {
		g.t.add(g.p)
		return
	}
	m := 1
	for g.used[m] {
		m++
	}
	// the smallest unused value (a record if it exceeds curmax, otherwise
	// the only admissible non-record)
	g.place(pos, curmax, m)
	// every other admissible value is a record
	lo := curmax
	if m > lo {
		lo = m
	}
	for v := lo + 1; v <= g.n; v++ {
		if !g.used[v] {
			g.place(pos, curmax, v)
		}
	}
}

func methodA(n int, order string) *tally {
	g := &genA{n: n, forbid: orderCode(order), p: make([]int, n), used: make([]bool, n+2), t: emptyTally(n)}
	g.rec(0, 0)
	return g.t
}

// ---------------------------------------------------------------- literal tests

// hasOrder tests the relative order of three consecutive entries x, y, z
// with the inequalities written exactly as in the statement.
func hasOrder(order string, x, y, z int) bool {
	switch order {
	case "123":
		return x < y && y < z
	case "132":
		return x < z && z < y
	case "213":
		return y < x && x < z
	case "231":
		return z < x && x < y
	case "312":
		return y < z && z < x
	}
	return false
}

// ---------------------------------------------------------------- method B

type genB struct {
	n     int
	order string
	p     []int
	used  []bool
	t     *tally
}

func (g *genB) rec(pos int) {
	if pos == g.n {
		g.t.add(g.p)
		return
	}
	for v := 1; v <= g.n; v++ {
		if g.used[v] {
			continue
		}
		// would v be the last entry of a decreasing triple?
		bad := false
		hi := 0 // largest entry strictly before position j
		for j := 0; j < pos; j++ {
			w := g.p[j]
			if w > v && hi > w {
				bad = true
				break
			}
			if w > hi {
				hi = w
			}
		}
		if bad {
			continue
		}
		if g.order != "" && pos >= 2 && hasOrder(g.order, g.p[pos-2], g.p[pos-1], v) {
			continue
		}
		g.p[pos] = v
		g.used[v] = true
		g.rec(pos + 1)
		g.used[v] = false
	}
}

func methodB(n int, order string) *tally {
	g := &genB{n: n, order: order, p: make([]int, n), used: make([]bool, n+2), t: emptyTally(n)}
	g.rec(0)
	return g.t
}

// ---------------------------------------------------------------- method C

// methodC walks all n! permutations and returns tallies keyed by order
// ("" for condition (i) alone).
func methodC(n int) map[string]*tally {
	res := map[string]*tally{"": emptyTally(n)}
	for _, o := range orders {
		res[o] = emptyTally(n)
	}
	p := make([]int, n)
	for i := range p {
		p[i] = i + 1
	}
	var walk func(k int)
	walk = func(k int) {
		if k == n {
			for i := 0; i < n; i++ {
				for j := i + 1; j < n; j++ {
					if p[i] <= p[j] {
						continue
					}
					for l := j + 1; l < n; l++ {
						if p[j] > p[l] {
							return
						}
					}
				}
			}
			res[""].add(p)
			for _, o := range orders {
				ok := true
				for i := 0; i+2 < n; i++ {
					if hasOrder(o, p[i], p[i+1], p[i+2]) {
						ok = false
						break
					}
				}
				if ok {
					res[o].add(p)
				}
			}
			return
		}
		for i := k; i < n; i++ {
			p[k], p[i] = p[i], p[k]
			walk(k + 1)
			p[k], p[i] = p[i], p[k]
		}
	}
	walk(0)
	return res
}

// ---------------------------------------------------------------- output

type pair struct {
	Count []int64 `json:"count"`
	Fixed []int64 `json:"fixed"`
}

type classOut struct {
	Count      []int64   `json:"count"`
	Fixed      []int64   `json:"fixed"`
	Hist       [][]int64 `json:"hist"`
	ByPosition [][]int64 `json:"by_position"`
}

type dataOut struct {
	N          int             `json:"N"`
	NSiblings  int             `json:"N_siblings"`
	Class      classOut        `json:"class"`
	Siblings   map[string]pair `json:"siblings"`
	OnlyI      pair            `json:"no_decreasing_triple_only"`
	Mismatches int             `json:"mismatches"`
}

type out struct {
	Claim int     `json:"claim"`
	Data  dataOut `json:"data"`
}

func fail(format string, args ...interface{}) {
	fmt.Fprintf(os.Stderr, "SELF-CHECK FAILED: "+format+"\n", args...)
	os.Exit(1)
}

func main() {
	start := time.Now()
	logf := func(format string, args ...interface{}) {
		fmt.Fprintf(os.Stderr, "[%7.2fs] "+format+"\n", append([]interface{}{time.Since(start).Seconds()}, args...)...)
	}

	// ---- primary computation (method A)
	primary := map[string][]*tally{} // order -> tallies for n = 1..limit
	limit := func(o string) int {
		if o == "132" {
			return nMax
		}
		return nSiblings
	}
	keys := append([]string{""}, orders...)
	for _, o := range keys {
		for n := 1; n <= limit(o); n++ {
			primary[o] = append(primary[o], methodA(n, o))
		}
	}
	logf("method A done")

	// ---- internal consistency of each tally
	for _, o := range keys {
		for i, t := range primary[o] {
			n := i + 1
			var s, w, b int64
			for k, h := range t.hist {
				s += h
				w += int64(k) * h
			}
			for _, x := range t.bypos {
				b += x
			}
			if s != t.count || w != t.fixed || b != t.fixed {
				fail("inconsistent tally, order %q n=%d", o, n)
			}
		}
	}
	// condition (i) alone must give the Catalan numbers
	cat := int64(1)
	for n := 1; n <= nSiblings; n++ {
		cat = cat * int64(2*(2*n-1)) / int64(n+1)
		if primary[""][n-1].count != cat {
			fail("condition (i) alone, n=%d: %d members, Catalan number is %d", n, primary[""][n-1].count, cat)
		}
	}
	logf("internal consistency and Catalan check passed")

	// ---- method C: all n! permutations
	for n := 1; n <= nNaive; n++ {
		c := methodC(n)
		for _, o := range keys {
			if !sameTally(c[o], primary[o][n-1]) {
				fail("method C disagrees with method A: order %q n=%d (C: count %d fixed %d; A: count %d fixed %d)",
					o, n, c[o].count, c[o].fixed, primary[o][n-1].count, primary[o][n-1].fixed)
			}
		}
	}
	logf("method C (all n! permutations, n <= %d) agrees", nNaive)

	// ---- method B: prefix backtracking with the definitional scan
	for _, o := range keys {
		for n := 1; n <= limit(o); n++ {
			b := methodB(n, o)
			if !sameTally(b, primary[o][n-1]) {
				fail("method B disagrees with method A: order %q n=%d (B: count %d fixed %d; A: count %d fixed %d)",
					o, n, b.count, b.fixed, primary[o][n-1].count, primary[o][n-1].fixed)
			}
		}
		logf("method B agrees for order %q (n <= %d)", o, limit(o))
	}

	// ---- assemble output
	var d dataOut
	d.N = nMax
	d.NSiblings = nSiblings
	d.Siblings = map[string]pair{}
	for _, t := range primary["132"] {
		d.Class.Count = append(d.Class.Count, t.count)
		d.Class.Fixed = append(d.Class.Fixed, t.fixed)
		d.Class.Hist = append(d.Class.Hist, t.hist)
		d.Class.ByPosition = append(d.Class.ByPosition, t.bypos)
		if t.count != t.fixed {
			d.Mismatches++
		}
	}
	toPair := func(ts []*tally) pair {
		var p pair
		for _, t := range ts[:nSiblings] {
			p.Count = append(p.Count, t.count)
			p.Fixed = append(p.Fixed, t.fixed)
		}
		return p
	}
	for _, o := range orders {
		d.Siblings[o] = toPair(primary[o])
	}
	d.OnlyI = toPair(primary[""])

	enc, err := json.Marshal(out{Claim: 5, Data: d})
	if err != nil {
		fail("json: %v", err)
	}
	fmt.Println(string(enc))
	logf("done, mismatches = %d", d.Mismatches)
}
