// Claim 3: statistics of the functional graphs of the maps G_B on binary
// rings, grouped by the overlap set of the word B.
//
// Three separate computations are made and compared:
//
//	A  bit-parallel map table + leaf peeling (all graphs)
//	B  cell-by-cell map table + path walking with marks (all graphs)
//	C  literal definitions, iterating the map (rings with n <= 10)
//
// Any difference between them stops the program with a non-zero exit code.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"sort"
	"sync"
	"time"
)

const (
	rMin    = 2
	rMax    = 7
	nMax    = 16
	nDefMax = 10 // largest ring on which method C runs
)

type stats struct {
	Leaves    int
	Recurrent int
	RunIn     int
	Cycles    [][2]int
}

func (s stats) key() string {
	return fmt.Sprintf("%d|%d|%d|%v", s.Leaves, s.Recurrent, s.RunIn, s.Cycles)
}

func cyclePairs(m map[int]int) [][2]int {
	ls := make([]int, 0, len(m))
	for l := range m {
		ls = append(ls, l)
	}
	sort.Ints(ls)
	out := make([][2]int, 0, len(ls))
	for _, l := range ls {
		out = append(out, [2]int{l, m[l]})
	}
	return out
}

// ---------------------------------------------------------------- map tables

// tableBits builds the map with whole-word operations. word[j-1] = b_j.
func tableBits(word []byte, n int) []uint32 {
	r := len(word)
	size := 1 << uint(n)
	full := uint32(size - 1)
	f := make([]uint32, size)
	for x := 0; x < size; x++ {
		ux := uint32(x)
		flip := full
		for j := 1; j <= r; j++ {
			// bit i of rot is bit (i+j mod n) of x
			rot := ((ux >> uint(j)) | (ux << uint(n-j))) & full
			if word[j-1] == 1 {
				flip &= rot
			} else {
				flip &= ^rot & full
			}
		}
		f[x] = ux ^ flip
	}
	return f
}

// tableCells builds the map one cell at a time, straight from the statement.
func tableCells(word []byte, n int) []uint32 {
	r := len(word)
	size := 1 << uint(n)
	f := make([]uint32, size)
	cells := make([]byte, n)
	for x := 0; x < size; x++ {
		for i := 0; i < n; i++ {
			cells[i] = byte((x >> uint(i)) & 1)
		}
		y := 0
		for i := 0; i < n; i++ {
			match := true
			for j := 1; j <= r; j++ {
				if cells[(i+j)%n] != word[j-1] {
					match = false
					break
				}
			}
			v := cells[i]
			if match {
				v = 1 - v
			}
			y |= int(v) << uint(i)
		}
		f[x] = uint32(y)
	}
	return f
}

// ------------------------------------------------------------------ method A

func indegrees(f []uint32) []int32 {
	deg := make([]int32, len(f))
	for _, y := range f {
		deg[y]++
	}
	return deg
}

func statsPeel(f []uint32) stats {
	size := len(f)
	deg := indegrees(f)
	var s stats
	order := make([]uint32, 0, size)
	for x := 0; x < size; x++ {
		if deg[x] == 0 {
			s.Leaves++
			order = append(order, uint32(x))
		}
	}
	removed := make([]bool, size)
	for head := 0; head < len(order); head++ {
		x := order[head]
		removed[x] = true
		y := f[x]
		deg[y]--
		if deg[y] == 0 {
			order = append(order, y)
		}
	}
	s.Recurrent = size - len(order)
	dist := make([]int32, size)
	for k := len(order) - 1; k >= 0; k-- {
		x := order[k]
		d := dist[f[x]] + 1
		dist[x] = d
		if int(d) > s.RunIn {
			s.RunIn = int(d)
		}
	}
	seen := make([]bool, size)
	cyc := map[int]int{}
	for x := 0; x < size; x++ {
		if removed[x] || seen[x] {
			continue
		}
		l := 0
		y := uint32(x)
		for !seen[y] {
			seen[y] = true
			l++
			y = f[y]
		}
		cyc[l]++
	}
	s.Cycles = cyclePairs(cyc)
	return s
}

// ------------------------------------------------------------------ method B

func statsWalk(f []uint32) stats {
	size := len(f)
	var s stats
	hit := make([]bool, size)
	for _, y := range f {
		hit[y] = true
	}
	for x := 0; x < size; x++ {
		if !hit[x] {
			s.Leaves++
		}
	}
	dist := make([]int32, size) // -1 unknown
	pos := make([]int32, size)  // index on the current path, -1 otherwise
	for i := range dist {
		dist[i] = -1
		pos[i] = -1
	}
	cyc := map[int]int{}
	path := make([]uint32, 0, 1024)
	for x := 0; x < size; x++ {
		if dist[x] >= 0 {
			continue
		}
		path = path[:0]
		y := uint32(x)
		for dist[y] < 0 && pos[y] < 0 {
			pos[y] = int32(len(path))
			path = append(path, y)
			y = f[y]
		}
		if dist[y] >= 0 {
			base := dist[y]
			for i, p := range path {
				dist[p] = base + int32(len(path)-i)
			}
		} else {
			k := int(pos[y])
			cyc[len(path)-k]++
			for i, p := range path {
				if i >= k {
					dist[p] = 0
				} else {
					dist[p] = int32(k - i)
				}
			}
		}
		for _, p := range path {
			pos[p] = -1
		}
	}
	for x := 0; x < size; x++ {
		if dist[x] == 0 {
			s.Recurrent++
		}
		if int(dist[x]) > s.RunIn {
			s.RunIn = int(dist[x])
		}
	}
	s.Cycles = cyclePairs(cyc)
	return s
}

// ------------------------------------------------------------------ method C

// statsDefinition follows the wording of the statement literally.
func statsDefinition(f []uint32) (stats, error) {
	size := len(f)
	var s stats
	for y := 0; y < size; y++ {
		found := false
		for x := 0; x < size; x++ {
			if int(f[x]) == y {
				found = true
				break
			}
		}
		if !found {
			s.Leaves++
		}
	}
	period := make([]int, size) // 0 = not recurrent
	for x := 0; x < size; x++ {
		y := f[x]
		for t := 1; t <= size; t++ {
			if int(y) == x {
				period[x] = t
				break
			}
			y = f[y]
		}
	}
	perCount := map[int]int{}
	for x := 0; x < size; x++ {
		if period[x] > 0 {
			s.Recurrent++
			perCount[period[x]]++
		}
	}
	cyc := map[int]int{}
	for l, c := range perCount {
		if c%l != 0 {
			return s, fmt.Errorf("states of period %d: %d, not a multiple", l, c)
		}
		cyc[l] = c / l
	}
	s.Cycles = cyclePairs(cyc)
	for x := 0; x < size; x++ {
		t := 0
		y := uint32(x)
		for period[y] == 0 {
			y = f[y]
			t++
		}
		if t > s.RunIn {
			s.RunIn = t
		}
	}
	return s, nil
}

// -------------------------------------------------------------- overlap sets

func wordBits(r, w int) []byte {
	// b_1 is the most significant binary digit of w
	b := make([]byte, r)
	for j := 1; j <= r; j++ {
		b[j-1] = byte((w >> uint(r-j)) & 1)
	}
	return b
}

func wordString(b []byte) string {
	s := make([]byte, len(b))
	for i, v := range b {
		s[i] = '0' + v
	}
	return string(s)
}

func overlapSet(b []byte) []int {
	r := len(b)
	out := make([]int, 0)
	for k := 1; k <= r-1; k++ {
		ok := true
		for i := 0; i < r-k; i++ { // b_{k+1+i} against b_{1+i}
			if b[k+i] != b[i] {
				ok = false
				break
			}
		}
		if ok {
			out = append(out, k)
		}
	}
	return out
}

// second, string-based formulation used as a self-check
func overlapSetStr(s string) []int {
	r := len(s)
	out := make([]int, 0)
	for k := 1; k <= r-1; k++ {
		if s[k:] == s[:r-k] {
			out = append(out, k)
		}
	}
	return out
}

func lessList(a, b []int) bool {
	for i := 0; i < len(a) && i < len(b); i++ {
		if a[i] != b[i] {
			return a[i] < b[i]
		}
	}
	return len(a) < len(b)
}

// -------------------------------------------------------------------- output

type ringOut struct {
	N         int      `json:"n"`
	Leaves    int      `json:"leaves"`
	Recurrent int      `json:"recurrent"`
	RunIn     int      `json:"run_in"`
	Cycles    [][2]int `json:"cycles"`
}

type classOut struct {
	R        int       `json:"r"`
	Overlaps []int     `json:"overlaps"`
	Words    []string  `json:"words"`
	Rings    []ringOut `json:"rings"`
}

type exampleOut struct {
	Map       []int    `json:"map"`
	Leaves    int      `json:"leaves"`
	Recurrent int      `json:"recurrent"`
	RunIn     int      `json:"run_in"`
	Cycles    [][2]int `json:"cycles"`
	Indegree  [][2]int `json:"indegree"`
}

type dataOut struct {
	RMAX          int                   `json:"RMAX"`
	NMAX          int                   `json:"NMAX"`
	Graphs        int                   `json:"graphs"`
	Disagreements int                   `json:"disagreements"`
	Classes       []classOut            `json:"classes"`
	ExampleN6     map[string]exampleOut `json:"example_n6"`
}

type topOut struct {
	Claim int     `json:"claim"`
	Data  dataOut `json:"data"`
}

func fail(format string, a ...interface{}) {
	fmt.Fprintf(os.Stderr, "SELF-CHECK FAILED: "+format+"\n", a...)
	os.Exit(1)
}

type job struct{ r, w, n int }

func main() {
	start := time.Now()

	// results[r][w][n]
	results := make([][][]stats, rMax+1)
	var jobs []job
	for r := rMin; r <= rMax; r++ {
		results[r] = make([][]stats, 1<<uint(r))
		for w := 0; w < 1<<uint(r); w++ {
			results[r][w] = make([]stats, nMax+1)
			for n := r + 1; n <= nMax; n++ {
				jobs = append(jobs, job{r, w, n})
			}
		}
	}
	// big rings first so the workers balance
	sort.SliceStable(jobs, func(i, j int) bool { return jobs[i].n > jobs[j].n })

	ch := make(chan job)
	var wg sync.WaitGroup
	var mu sync.Mutex
	var errs []string
	defChecked := 0
	for k := 0; k < 4; k++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for jb := range ch {
				b := wordBits(jb.r, jb.w)
				fa := tableBits(b, jb.n)
				fb := tableCells(b, jb.n)
				var msgs []string
				tag := fmt.Sprintf("B=%s n=%d", wordString(b), jb.n)
				for x := range fa {
					if fa[x] != fb[x] {
						msgs = append(msgs, fmt.Sprintf("%s: map tables differ at state %d", tag, x))
						break
					}
				}
				sa := statsPeel(fa)
				sb := statsWalk(fb)
				if sa.key() != sb.key() {
					msgs = append(msgs, fmt.Sprintf("%s: A %s vs B %s", tag, sa.key(), sb.key()))
				}
				did := 0
				if jb.n <= nDefMax {
					sc, err := statsDefinition(fb)
					if err != nil {
						msgs = append(msgs, tag+": "+err.Error())
					} else if sc.key() != sa.key() {
						msgs = append(msgs, fmt.Sprintf("%s: A %s vs C %s", tag, sa.key(), sc.key()))
					}
					did = 1
				}
				// every state is on a cycle or not; cycle lengths add up
				tot := 0
				for _, c := range sa.Cycles {
					tot += c[0] * c[1]
				}
				if tot != sa.Recurrent {
					msgs = append(msgs, tag+": cycle lengths do not add up to the recurrent count")
				}
				mu.Lock()
				results[jb.r][jb.w][jb.n] = sa
				errs = append(errs, msgs...)
				defChecked += did
				mu.Unlock()
			}
		}()
	}
	for _, jb := range jobs {
		ch <- jb
	}
	close(ch)
	wg.Wait()
	if len(errs) > 0 {
		sort.Strings(errs)
		for i, e := range errs {
			if i >= 20 {
				break
			}
			fmt.Fprintln(os.Stderr, e)
		}
		fail("%d internal disagreements between methods", len(errs))
	}
	fmt.Fprintf(os.Stderr, "graphs: %d (methods A,B on all; method C on %d), %.1fs\n",
		len(jobs), defChecked, time.Since(start).Seconds())

	// group the words of each length by overlap set
	var classes []classOut
	disagreements := 0
	var report []string
	for r := rMin; r <= rMax; r++ {
		type cls struct {
			ov    []int
			words []int
		}
		byKey := map[string]*cls{}
		var list []*cls
		for w := 0; w < 1<<uint(r); w++ { // increasing, so each class is sorted
			b := wordBits(r, w)
			ov := overlapSet(b)
			ov2 := overlapSetStr(wordString(b))
			if fmt.Sprint(ov) != fmt.Sprint(ov2) {
				fail("overlap set of %s: %v vs %v", wordString(b), ov, ov2)
			}
			k := fmt.Sprint(ov)
			c, ok := byKey[k]
			if !ok {
				c = &cls{ov: ov}
				byKey[k] = c
				list = append(list, c)
			}
			c.words = append(c.words, w)
		}
		sort.Slice(list, func(i, j int) bool { return lessList(list[i].ov, list[j].ov) })
		for _, c := range list {
			co := classOut{R: r, Overlaps: c.ov, Words: []string{}, Rings: []ringOut{}}
			for _, w := range c.words {
				co.Words = append(co.Words, wordString(wordBits(r, w)))
			}
			first := c.words[0]
			for n := r + 1; n <= nMax; n++ {
				s := results[r][first][n]
				co.Rings = append(co.Rings, ringOut{N: n, Leaves: s.Leaves, Recurrent: s.Recurrent, RunIn: s.RunIn, Cycles: s.Cycles})
				differ := false
				for _, w := range c.words[1:] {
					if results[r][w][n].key() != s.key() {
						differ = true
						if len(report) < 40 {
							report = append(report, fmt.Sprintf("r=%d overlaps=%v n=%d: %s gives %s, %s gives %s",
								r, c.ov, n, co.Words[0], s.key(), wordString(wordBits(r, w)), results[r][w][n].key()))
						}
					}
				}
				if differ {
					disagreements++
				}
			}
			classes = append(classes, co)
		}
	}
	for _, line := range report {
		fmt.Fprintln(os.Stderr, "CLAIM VIOLATION: "+line)
	}

	// the two worked examples on the ring of 6 cells
	example := map[string]exampleOut{}
	for _, ws := range []string{"100", "110"} {
		b := make([]byte, len(ws))
		w := 0
		for i := range ws {
			b[i] = ws[i] - '0'
			w = w*2 + int(b[i])
		}
		f := tableCells(b, 6)
		f2 := tableBits(b, 6)
		s := statsWalk(f)
		if s.key() != results[3][w][6].key() {
			fail("example %s differs from the main table", ws)
		}
		m := make([]int, len(f))
		for x := range f {
			if f[x] != f2[x] {
				fail("example %s: map tables differ", ws)
			}
			m[x] = int(f[x])
		}
		deg := indegrees(f)
		hist := map[int]int{}
		for _, d := range deg {
			hist[int(d)]++
		}
		if hist[0] != s.Leaves {
			fail("example %s: indegree-0 count differs from leaves", ws)
		}
		example[ws] = exampleOut{Map: m, Leaves: s.Leaves, Recurrent: s.Recurrent, RunIn: s.RunIn, Cycles: s.Cycles, Indegree: cyclePairs(hist)}
	}

	out := topOut{Claim: 3, Data: dataOut{
		RMAX: rMax, NMAX: nMax, Graphs: len(jobs), Disagreements: disagreements,
		Classes: classes, ExampleN6: example,
	}}
	enc, err := json.Marshal(out)
	if err != nil {
		fail("json: %v", err)
	}
	fmt.Println(string(enc))
	fmt.Fprintf(os.Stderr, "classes: %d, disagreements: %d, total %.1fs\n", len(classes), disagreements, time.Since(start).Seconds())
}
