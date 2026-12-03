package main

import "strconv"

// ---------------------------------------------------------------- item 2

// originTopplings puts n grains on the origin of Z^2 and topples until stable.
func originTopplings(n int) int {
	const half = 24
	const size = 2*half + 1
	var g [size][size]int
	g[half][half] = n
	count := 0
	for {
		changed := false
		for x := 0; x < size; x++ {
			for y := 0; y < size; y++ {
				if g[x][y] >= 4 {
					if x == 0 || y == 0 || x == size-1 || y == size-1 {
						panic("sandpile reached the edge of the work grid")
					}
					g[x][y] -= 4
					g[x+1][y]++
					g[x-1][y]++
					g[x][y+1]++
					g[x][y-1]++
					if x == half && y == half {
						count++
					}
					changed = true
				}
			}
		}
		if !changed {
			return count
		}
	}
}

func sandpileFormula(n int) int {
	sum := 0
	for q := 4; q <= n; q *= 4 {
		sum += n / q
	}
	return sum
}

func itemSandpile() obj {
	const maxN = 40
	top := make([]int, maxN)
	form := make([]int, maxN)
	for n := 1; n <= maxN; n++ {
		top[n-1] = originTopplings(n)
		form[n-1] = sandpileFormula(n)
	}
	return obj{
		{"topplings", ss(top)},
		{"formula", ss(form)},
		{"first_diff_n", found(firstDiff(top, form, 1))},
		{"ledger", "S6-0024"},
	}
}

// ---------------------------------------------------------------- item 4

// rule154Table[l<<2|c<<1|r]: neighbourhoods 111, 100, 011, 001 give 1.
var rule154Table = func() [8]uint64 {
	var t [8]uint64
	t[0b111] = 1
	t[0b100] = 1
	t[0b011] = 1
	t[0b001] = 1
	code := 0
	for i := 0; i < 8; i++ {
		code |= int(t[i]) << uint(i)
	}
	if code != 154 {
		panic("rule table is not rule 154")
	}
	return t
}()

// step154 applies rule 154 once on a ring of n cells; bit i of state is cell i,
// the left neighbour of cell i is cell i-1 and the right neighbour is cell i+1.
func step154(state uint64, n int) uint64 {
	var out uint64
	for i := 0; i < n; i++ {
		l := (state >> uint((i+n-1)%n)) & 1
		c := (state >> uint(i)) & 1
		r := (state >> uint((i+1)%n)) & 1
		out |= rule154Table[l<<2|c<<1|r] << uint(i)
	}
	return out
}

// longestCycle154 finds the longest cycle of the map on all 2^n states.
func longestCycle154(n int) int {
	total := 1 << uint(n)
	stamp := make([]int32, total) // 0 = unseen, else id of the walk that first saw it
	index := make([]int32, total) // position within that walk
	best := 0
	for start := 0; start < total; start++ {
		if stamp[start] != 0 {
			continue
		}
		id := int32(start + 1)
		cur := uint64(start)
		var pos int32
		for stamp[cur] == 0 {
			stamp[cur] = id
			index[cur] = pos
			pos++
			cur = step154(cur, n)
		}
		if stamp[cur] == id {
			// closed a new cycle within this walk
			if l := int(pos - index[cur]); l > best {
				best = l
			}
		}
	}
	return best
}

func predicted154(n int) int {
	u := n
	for u%2 == 0 {
		u /= 2
	}
	pow := 1 // 2^floor(log2 u)
	for pow*2 <= u {
		pow *= 2
	}
	return n * pow
}

// recurrence154 counts steps until the start state first recurs (notFound if
// it has not come back within limit steps).
func recurrence154(start uint64, n, limit int) int {
	cur := start
	for t := 1; t <= limit; t++ {
		cur = step154(cur, n)
		if cur == start {
			return t
		}
	}
	return notFound
}

func itemRule154() obj {
	var longest, pred omap
	for n := 3; n <= 18; n++ {
		k := strconv.Itoa(n)
		longest.keys = append(longest.keys, k)
		longest.vals = append(longest.vals, s(longestCycle154(n)))
		pred.keys = append(pred.keys, k)
		pred.vals = append(pred.vals, s(predicted154(n)))
	}
	const big = 38
	start := uint64(1)<<1 | uint64(1)<<5
	return obj{
		{"longest_cycle", longest},
		{"predicted", pred},
		{"n", s(big)},
		{"predicted_38", s(predicted154(big))},
		{"period_of_state_1_5", found(recurrence154(start, big, 1<<24))},
		{"ledger", "S6-0005"},
	}
}

// ---------------------------------------------------------------- item 7

// moorePops runs the automaton from one live cell and returns the population
// at steps 0..steps. Births on exactly 1, 6 or 8 live neighbours; a live cell
// survives iff survive is true and it has exactly 1, 6 or 8 live neighbours.
func moorePops(steps int, survive bool) []int {
	half := steps + 3
	size := 2*half + 1
	cur := make([][]bool, size)
	next := make([][]bool, size)
	for i := range cur {
		cur[i] = make([]bool, size)
		next[i] = make([]bool, size)
	}
	cur[half][half] = true
	pops := []int{1}
	for t := 1; t <= steps; t++ {
		pop := 0
		for x := 1; x < size-1; x++ {
			for y := 1; y < size-1; y++ {
				nb := 0
				for dx := -1; dx <= 1; dx++ {
					for dy := -1; dy <= 1; dy++ {
						if (dx != 0 || dy != 0) && cur[x+dx][y+dy] {
							nb++
						}
					}
				}
				hit := nb == 1 || nb == 6 || nb == 8
				alive := false
				if cur[x][y] {
					alive = survive && hit
				} else {
					alive = hit
				}
				next[x][y] = alive
				if alive {
					pop++
				}
			}
		}
		// the pattern can grow by one cell per step, so it never reaches the
		// outermost ring of the work grid (half = steps + 3)
		cur, next = next, cur
		pops = append(pops, pop)
	}
	return pops
}

func itemMoore() obj {
	const steps = 52
	x := moorePops(steps, false)
	y := moorePops(steps, true)
	d := firstDiff(x, y, 0)
	var px, py any
	if d != notFound {
		px, py = s(x[d]), s(y[d])
	}
	return obj{
		{"pops_no_survival", ss(x)},
		{"pops_survival", ss(y)},
		{"first_diff_step", found(d)},
		{"pop_no_survival", px},
		{"pop_survival", py},
		{"ledger", "S6-0022"},
	}
}
