package main

// ---------------------------------------------------------------- item 1

// hasPatternA: positions i, i+1 and a later k > i+1 with w_i < w_k < w_{i+1}.
func hasPatternA(w []int) bool {
	for i := 0; i+1 < len(w); i++ {
		for k := i + 2; k < len(w); k++ {
			if w[i] < w[k] && w[k] < w[i+1] {
				return true
			}
		}
	}
	return false
}

// hasPatternB: positions i, i+1 and a later k > i+1 with w_{i+1} < w_i < w_k.
func hasPatternB(w []int) bool {
	for i := 0; i+1 < len(w); i++ {
		for k := i + 2; k < len(w); k++ {
			if w[i+1] < w[i] && w[i] < w[k] {
				return true
			}
		}
	}
	return false
}

// ascentCount enumerates every ascent sequence of length n and counts those
// containing neither pattern. Also returns the total number enumerated.
func ascentCount(n int) (avoiding, total int) {
	w := make([]int, n)
	var rec func(pos, asc int)
	rec = func(pos, asc int) {
		// asc = number of ascents in w[0..pos-1]
		if pos == n {
			total++
			if !hasPatternA(w) && !hasPatternB(w) {
				avoiding++
			}
			return
		}
		for v := 0; v <= 1+asc; v++ {
			w[pos] = v
			a := asc
			if v > w[pos-1] {
				a++
			}
			rec(pos+1, a)
		}
	}
	w[0] = 0
	rec(1, 0)
	return
}

// catalanList returns C_1..C_m from C_0 = 1, C_{k+1} = sum_i C_i C_{k-i}.
func catalanList(m int) []int {
	c := make([]int, m+1)
	c[0] = 1
	for k := 0; k < m; k++ {
		for i := 0; i <= k; i++ {
			c[k+1] += c[i] * c[k-i]
		}
	}
	return c[1:]
}

func itemAscent() obj {
	const maxN = 11
	asc := make([]int, maxN)
	for n := 1; n <= maxN; n++ {
		var total int
		asc[n-1], total = ascentCount(n)
		debugf("ascent n=%d total=%d avoiding=%d\n", n, total, asc[n-1])
	}
	cat := catalanList(maxN)
	return obj{
		{"ascent", ss(asc)},
		{"catalan", ss(cat)},
		{"first_diff_n", found(firstDiff(asc, cat, 1))},
		{"ledger", "S3-0033"},
	}
}

// ---------------------------------------------------------------- item 3

// forEachPartition calls f with every partition of n written in
// non-decreasing order (the slice is reused between calls).
func forEachPartition(n int, f func(parts []int)) {
	parts := make([]int, 0, n)
	var rec func(remaining, minPart int)
	rec = func(remaining, minPart int) {
		if remaining == 0 {
			f(parts)
			return
		}
		for p := minPart; p <= remaining; p++ {
			parts = append(parts, p)
			rec(remaining-p, p)
			parts = parts[:len(parts)-1]
		}
	}
	rec(n, 1)
}

// obeysGapRule: l_{j+1} - l_j >= 2 unless j (1-based index of the smaller
// part) is a multiple of 5, in which case l_{j+1} >= l_j is enough (and that
// holds automatically because the parts are listed in non-decreasing order).
func obeysGapRule(parts []int) bool {
	for j := 1; j < len(parts); j++ { // j is 1-based: parts[j-1] = l_j, parts[j] = l_{j+1}
		if j%5 == 0 {
			if parts[j] < parts[j-1] {
				return false
			}
			continue
		}
		if parts[j]-parts[j-1] < 2 {
			return false
		}
	}
	return true
}

func partsAre1or4mod5(parts []int) bool {
	for _, p := range parts {
		if p%5 != 1 && p%5 != 4 {
			return false
		}
	}
	return true
}

func itemRogersRamanujan() obj {
	const maxN = 40
	rule := make([]int, maxN+1)
	prod := make([]int, maxN+1)
	for n := 0; n <= maxN; n++ {
		total := 0
		forEachPartition(n, func(parts []int) {
			total++
			if obeysGapRule(parts) {
				rule[n]++
			}
			if partsAre1or4mod5(parts) {
				prod[n]++
			}
		})
		debugf("partitions n=%d total=%d rule=%d product=%d\n", n, total, rule[n], prod[n])
	}
	return obj{
		{"rule", ss(rule)},
		{"product", ss(prod)},
		{"first_diff_n", found(firstDiff(rule, prod, 0))},
		{"ledger", "S1-0009"},
	}
}
