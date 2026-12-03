// Claim 1: totalistic 3-colour cellular automaton, T(n) = 2*G(n)+1 ?
//
// Two simulators, written from the rule in two unrelated ways, run side by
// side and must agree on every T(n) and on rows 0..32:
//
//   A (primary)  two bit-planes packed 64 cells per machine word; the rule is
//                expressed as boolean algebra on the planes (no table, no sums).
//   B (referee)  one byte per cell, a sliding window sum, and the table
//                f = 0,1,2,1,0,1,2 exactly as given in the statement.
//
// Output: exactly one JSON object on stdout. Any internal disagreement is
// reported on stderr with exit status 1 and nothing on stdout.
package main

import (
	"encoding/json"
	"fmt"
	"math/big"
	"math/bits"
	"os"
	"strconv"
)

const listLen = 256 // T(0..255) and formula(0..255) are printed
const rowsLen = 33  // rows 0..32 are printed

// ---------------------------------------------------------------------------
// Simulator A: bit-planes.
//
// Plane a has a 1 where the cell is 1, plane b has a 1 where the cell is 2
// (never both). For a cell with neighbourhood (l, c, r):
//     s = (a_l + a_c + a_r) + 2*(b_l + b_c + b_r)
//     bit 0 of s = a_l ^ a_c ^ a_r
//     bit 1 of s = majority(a_l, a_c, a_r) ^ b_l ^ b_c ^ b_r
// The table 0,1,2,1,0,1,2 only depends on s mod 4:  0->0, 1->1, 2->2, 3->1,
// so   new a = bit0,   new b = bit1 AND NOT bit0.
// ---------------------------------------------------------------------------
func simulatePlanes(m int) (totals []uint64, rows []string) {
	off := 128 + m // bit index of position 0
	words := (off+m+1)/64 + 2
	a := make([]uint64, words)
	b := make([]uint64, words)
	na := make([]uint64, words)
	nb := make([]uint64, words)
	a[off/64] = 1 << uint(off%64)

	totals = make([]uint64, m+1)
	rows = make([]string, 0, rowsLen)

	for n := 0; ; n++ {
		// measure row n
		lo, hi := (off-n)/64, (off+n)/64
		var ones, twos int
		for w := lo; w <= hi; w++ {
			ones += bits.OnesCount64(a[w])
			twos += bits.OnesCount64(b[w])
		}
		totals[n] = uint64(ones) + 2*uint64(twos)
		if n < rowsLen {
			buf := make([]byte, 0, 2*n+1)
			for p := -n; p <= n; p++ {
				i := off + p
				v := (a[i/64]>>uint(i%64))&1 + 2*((b[i/64]>>uint(i%64))&1)
				buf = append(buf, byte('0'+v))
			}
			rows = append(rows, string(buf))
		}
		if n == m {
			break
		}
		// step n -> n+1
		lo, hi = (off-n-1)/64, (off+n+1)/64
		for w := lo; w <= hi; w++ {
			ac := a[w]
			al := ac<<1 | a[w-1]>>63 // bit i = old cell i-1 (left neighbour)
			ar := ac>>1 | a[w+1]<<63 // bit i = old cell i+1 (right neighbour)
			bc := b[w]
			bl := bc<<1 | b[w-1]>>63
			br := bc>>1 | b[w+1]<<63
			bit0 := al ^ ac ^ ar
			carry := (al & ac) | (al & ar) | (ac & ar)
			bit1 := carry ^ bl ^ bc ^ br
			na[w] = bit0
			nb[w] = bit1 &^ bit0
		}
		a, na = na, a
		b, nb = nb, b
	}
	return totals, rows
}

// ---------------------------------------------------------------------------
// Simulator B: bytes, sliding window sum, literal rule table.
// ---------------------------------------------------------------------------
func simulateWindow(m int) (totals []uint64, rows []string) {
	rule := [7]uint8{0, 1, 2, 1, 0, 1, 2}
	c0 := m + 2 // index of position 0; two cells of padding on each side
	cur := make([]uint8, 2*m+5)
	nxt := make([]uint8, 2*m+5)
	cur[c0] = 1

	totals = make([]uint64, m+1)
	rows = make([]string, 0, rowsLen)
	totals[0] = 1
	rows = append(rows, "1")

	for n := 1; n <= m; n++ {
		// cur holds row n-1, nonzero only on positions -(n-1)..(n-1)
		first := c0 - n
		last := c0 + n
		s := int(cur[first-1]) + int(cur[first]) + int(cur[first+1])
		var t uint64
		for i := first; i <= last; i++ {
			v := rule[s]
			nxt[i] = v
			t += uint64(v)
			s += int(cur[i+2]) - int(cur[i-1])
		}
		totals[n] = t
		if n < rowsLen {
			buf := make([]byte, 0, 2*n+1)
			for i := first; i <= last; i++ {
				buf = append(buf, '0'+nxt[i])
			}
			rows = append(rows, string(buf))
		}
		cur, nxt = nxt, cur
	}
	return totals, rows
}

// inverseGray builds G(n) straight from the definition:
// bit i of G(n) = XOR of all bits of n at positions >= i.
func inverseGray(n uint64) uint64 {
	var g uint64
	for i := uint(0); i < 64; i++ {
		var x uint64
		for j := i; j < 64; j++ {
			x ^= (n >> j) & 1
		}
		g |= x << i
	}
	return g
}

func fail(format string, args ...interface{}) {
	fmt.Fprintf(os.Stderr, "claim01: "+format+"\n", args...)
	os.Exit(1)
}

type payload struct {
	N          int      `json:"N"`
	T          []uint64 `json:"T"`
	Formula    []uint64 `json:"formula"`
	Mismatches int      `json:"mismatches"`
	Checksum   string   `json:"checksum"`
	Rows       []string `json:"rows"`
}

type output struct {
	Claim int     `json:"claim"`
	Data  payload `json:"data"`
}

func main() {
	N := 32768
	if len(os.Args) > 1 {
		v, err := strconv.Atoi(os.Args[1])
		if err != nil || v < 0 {
			fail("bad N %q", os.Args[1])
		}
		N = v
	}
	// Always simulate far enough to fill the fixed-length listings.
	m := N
	if m < listLen-1 {
		m = listLen - 1
	}

	type result struct {
		totals []uint64
		rows   []string
	}
	ch := make(chan result, 1)
	go func() {
		t, r := simulateWindow(m)
		ch <- result{t, r}
	}()
	tA, rowsA := simulatePlanes(m)
	refB := <-ch

	// Rows 0..3 derived by hand from the rule (see NOTES.md).
	hand := []string{"1", "111", "12121", "1101011"}
	for i, h := range hand {
		if rowsA[i] != h {
			fail("row %d: simulator gives %q, hand computation gives %q", i, rowsA[i], h)
		}
	}
	// The two simulators must agree everywhere.
	for n := 0; n <= m; n++ {
		if tA[n] != refB.totals[n] {
			fail("simulators disagree at n=%d: planes %d, window %d", n, tA[n], refB.totals[n])
		}
	}
	if len(rowsA) != rowsLen || len(refB.rows) != rowsLen {
		fail("row count %d / %d, want %d", len(rowsA), len(refB.rows), rowsLen)
	}
	for n := 0; n < rowsLen; n++ {
		if rowsA[n] != refB.rows[n] {
			fail("simulators disagree on row %d", n)
		}
		if len(rowsA[n]) != 2*n+1 {
			fail("row %d has length %d", n, len(rowsA[n]))
		}
	}

	out := output{Claim: 1}
	d := &out.Data
	d.N = N
	d.T = append([]uint64(nil), tA[:listLen]...)
	d.Formula = make([]uint64, listLen)
	for n := 0; n < listLen; n++ {
		d.Formula[n] = 2*inverseGray(uint64(n)) + 1
	}
	sum := new(big.Int)
	term := new(big.Int)
	for n := 0; n <= N; n++ {
		if tA[n] != 2*inverseGray(uint64(n))+1 {
			d.Mismatches++
		}
		term.SetUint64(uint64(n) + 1)
		term.Mul(term, new(big.Int).SetUint64(tA[n]))
		sum.Add(sum, term)
	}
	d.Checksum = sum.String()
	d.Rows = rowsA

	enc, err := json.Marshal(out)
	if err != nil {
		fail("json: %v", err)
	}
	os.Stdout.Write(enc)
	os.Stdout.Write([]byte("\n"))
}
