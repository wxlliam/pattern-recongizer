// Claim 2: determinants of four families of matrices built from central
// Delannoy numbers, compared with the claimed closed forms.
//
// Exact method: fraction-free (Bareiss) elimination with row pivoting.
// Self-checks (exit status 1 on any disagreement):
//   - Delannoy numbers: binomial sum vs three-term recurrence vs lattice table
//   - determinants, n <= 12: Bareiss vs memoised first-row Laplace expansion
//   - determinants, all n: Bareiss residues vs Gaussian elimination over F_p
//     for four primes (the two output moduli and two 61/62-bit primes)
package main

import (
	"encoding/json"
	"fmt"
	"math/big"
	"math/bits"
	"os"
	"time"
)

const (
	bigN     = 40
	factorN  = 24
	smallN   = 8
	laplaceN = 12
	modP1    = 1000000007
	modP2    = 998244353
	primeCap = 400
)

var famNames = []string{"a", "b", "c", "d"}

func fail(format string, args ...interface{}) {
	fmt.Fprintf(os.Stderr, "SELF-CHECK FAILED: "+format+"\n", args...)
	os.Exit(1)
}

// ---------------------------------------------------------------- Delannoy

// delannoySum returns D(k) = sum_{j=0..k} C(k,j) C(k+j,j), straight from the statement.
func delannoySum(k int) *big.Int {
	s := new(big.Int)
	t := new(big.Int)
	u := new(big.Int)
	for j := 0; j <= k; j++ {
		t.Binomial(int64(k), int64(j))
		u.Binomial(int64(k+j), int64(j))
		t.Mul(t, u)
		s.Add(s, t)
	}
	return s
}

func buildDelannoy(maxK int) []*big.Int {
	d := make([]*big.Int, maxK+1)
	for k := 0; k <= maxK; k++ {
		d[k] = delannoySum(k)
	}
	// check 1: k D(k) = 3(2k-1) D(k-1) - (k-1) D(k-2)
	for k := 2; k <= maxK; k++ {
		lhs := new(big.Int).Mul(big.NewInt(int64(k)), d[k])
		r1 := new(big.Int).Mul(big.NewInt(int64(3*(2*k-1))), d[k-1])
		r2 := new(big.Int).Mul(big.NewInt(int64(k-1)), d[k-2])
		r1.Sub(r1, r2)
		if lhs.Cmp(r1) != 0 {
			fail("Delannoy three-term recurrence at k=%d", k)
		}
	}
	// check 2: lattice table T(i,j) = T(i-1,j) + T(i,j-1) + T(i-1,j-1), diagonal
	prev := make([]*big.Int, maxK+1)
	for j := range prev {
		prev[j] = big.NewInt(1)
	}
	if d[0].Cmp(big.NewInt(1)) != 0 {
		fail("Delannoy D(0)")
	}
	for i := 1; i <= maxK; i++ {
		cur := make([]*big.Int, maxK+1)
		cur[0] = big.NewInt(1)
		for j := 1; j <= maxK; j++ {
			v := new(big.Int).Add(prev[j], cur[j-1])
			v.Add(v, prev[j-1])
			cur[j] = v
		}
		if cur[i].Cmp(d[i]) != 0 {
			fail("Delannoy lattice table at k=%d", i)
		}
		prev = cur
	}
	first := []int64{1, 3, 13, 63, 321}
	for i, v := range first {
		if d[i].Cmp(big.NewInt(v)) != 0 {
			fail("Delannoy initial value D(%d)", i)
		}
	}
	return d
}

// ---------------------------------------------------------------- matrices

func abs(x int) int {
	if x < 0 {
		return -x
	}
	return x
}

func entry(fam int, d []*big.Int, i, j int) *big.Int {
	r := new(big.Int)
	base := d[abs(i-j)]
	switch fam {
	case 0:
		r.Sub(base, d[i+j+1])
	case 1:
		r.Add(base, d[i+j])
	case 2:
		r.Add(base, d[i+j+1])
	case 3:
		r.Sub(base, d[i+j+2])
	}
	return r
}

func buildMatrix(fam int, d []*big.Int, n int) [][]*big.Int {
	m := make([][]*big.Int, n)
	for i := 0; i < n; i++ {
		m[i] = make([]*big.Int, n)
		for j := 0; j < n; j++ {
			m[i][j] = entry(fam, d, i, j)
		}
	}
	return m
}

// ---------------------------------------------------------------- determinants

// detBareiss: fraction-free elimination; every division is checked to be exact.
func detBareiss(src [][]*big.Int) *big.Int {
	n := len(src)
	a := make([][]*big.Int, n)
	for i := range a {
		a[i] = make([]*big.Int, n)
		for j := range a[i] {
			a[i][j] = new(big.Int).Set(src[i][j])
		}
	}
	neg := false
	prev := big.NewInt(1)
	t := new(big.Int)
	u := new(big.Int)
	rem := new(big.Int)
	for k := 0; k < n-1; k++ {
		if a[k][k].Sign() == 0 {
			p := -1
			for r := k + 1; r < n; r++ {
				if a[r][k].Sign() != 0 {
					p = r
					break
				}
			}
			if p < 0 {
				return new(big.Int)
			}
			a[k], a[p] = a[p], a[k]
			neg = !neg
		}
		for i := k + 1; i < n; i++ {
			for j := k + 1; j < n; j++ {
				t.Mul(a[i][j], a[k][k])
				u.Mul(a[i][k], a[k][j])
				t.Sub(t, u)
				q := new(big.Int)
				q.QuoRem(t, prev, rem)
				if rem.Sign() != 0 {
					fail("Bareiss division not exact (n=%d, k=%d)", n, k)
				}
				a[i][j] = q
			}
		}
		prev = a[k][k]
	}
	det := new(big.Int).Set(a[n-1][n-1])
	if neg {
		det.Neg(det)
	}
	return det
}

// detLaplace: expansion along successive rows, memoised on the set of unused columns.
func detLaplace(m [][]*big.Int) *big.Int {
	n := len(m)
	full := (1 << uint(n)) - 1
	memo := make([]*big.Int, 1<<uint(n))
	var rec func(mask int) *big.Int
	rec = func(mask int) *big.Int {
		if mask == 0 {
			return big.NewInt(1)
		}
		if memo[mask] != nil {
			return memo[mask]
		}
		row := n - bits.OnesCount(uint(mask))
		s := new(big.Int)
		t := new(big.Int)
		pos := 0
		for j := 0; j < n; j++ {
			if mask&(1<<uint(j)) == 0 {
				continue
			}
			t.Mul(m[row][j], rec(mask&^(1<<uint(j))))
			if pos%2 == 0 {
				s.Add(s, t)
			} else {
				s.Sub(s, t)
			}
			pos++
		}
		memo[mask] = s
		return s
	}
	return rec(full)
}

func mulmod(a, b, p uint64) uint64 {
	hi, lo := bits.Mul64(a, b)
	_, r := bits.Div64(hi, lo, p)
	return r
}

func powmod(a, e, p uint64) uint64 {
	r := uint64(1)
	a %= p
	for e > 0 {
		if e&1 == 1 {
			r = mulmod(r, a, p)
		}
		a = mulmod(a, a, p)
		e >>= 1
	}
	return r
}

// detModP: ordinary Gaussian elimination over the field of p elements.
func detModP(m [][]*big.Int, p uint64) uint64 {
	n := len(m)
	bp := new(big.Int).SetUint64(p)
	a := make([][]uint64, n)
	t := new(big.Int)
	for i := range a {
		a[i] = make([]uint64, n)
		for j := range a[i] {
			t.Mod(m[i][j], bp)
			a[i][j] = t.Uint64()
		}
	}
	det := uint64(1)
	for k := 0; k < n; k++ {
		pr := -1
		for r := k; r < n; r++ {
			if a[r][k] != 0 {
				pr = r
				break
			}
		}
		if pr < 0 {
			return 0
		}
		if pr != k {
			a[k], a[pr] = a[pr], a[k]
			det = (p - det) % p
		}
		det = mulmod(det, a[k][k], p)
		inv := powmod(a[k][k], p-2, p)
		for i := k + 1; i < n; i++ {
			if a[i][k] == 0 {
				continue
			}
			f := mulmod(a[i][k], inv, p)
			for j := k; j < n; j++ {
				s := mulmod(f, a[k][j], p)
				if a[i][j] >= s {
					a[i][j] -= s
				} else {
					a[i][j] += p - s
				}
			}
		}
	}
	return det
}

func residue(x *big.Int, p uint64) uint64 {
	return new(big.Int).Mod(x, new(big.Int).SetUint64(p)).Uint64()
}

// ---------------------------------------------------------------- closed forms

func ratInt(v int64) *big.Rat { return new(big.Rat).SetInt64(v) }

// oddDoubleFactorial returns k!! for odd k >= -1, with (-1)!! = 1!! = 1.
func oddDoubleFactorial(k int) *big.Int {
	r := big.NewInt(1)
	for x := 3; x <= k; x += 2 {
		r.Mul(r, big.NewInt(int64(x)))
	}
	return r
}

// closedForms returns, per family, the claimed value for n = 1..bigN (index n-1)
// as exact rationals.  A nil entry means the recurrence could not be evaluated
// (division by zero).
func closedForms() [4][]*big.Rat {
	var out [4][]*big.Rat

	// a: (-1)^n 2^(2n-1) prod_{k=1..n-1} C(4k,2k)/C(2k,k)
	{
		prod := ratInt(1)
		for n := 1; n <= bigN; n++ {
			if n >= 2 {
				k := int64(n - 1)
				num := new(big.Int).Binomial(4*k, 2*k)
				den := new(big.Int).Binomial(2*k, k)
				prod = new(big.Rat).Mul(prod, new(big.Rat).SetFrac(num, den))
			}
			v := new(big.Rat).SetInt(new(big.Int).Lsh(big.NewInt(1), uint(2*n-1)))
			v.Mul(v, prod)
			if n%2 == 1 {
				v.Neg(v)
			}
			out[0] = append(out[0], v)
		}
	}

	// b: (-1)^floor(n/2) * 2 * prod_{m=1..n-1} 4 (4m-3)!! / ((2m-3)!! (2m-1)!!)
	{
		prod := ratInt(1)
		for n := 1; n <= bigN; n++ {
			if n >= 2 {
				m := n - 1
				num := new(big.Int).Mul(big.NewInt(4), oddDoubleFactorial(4*m-3))
				den := new(big.Int).Mul(oddDoubleFactorial(2*m-3), oddDoubleFactorial(2*m-1))
				prod = new(big.Rat).Mul(prod, new(big.Rat).SetFrac(num, den))
			}
			v := new(big.Rat).Mul(ratInt(2), prod)
			if (n/2)%2 == 1 {
				v.Neg(v)
			}
			out[1] = append(out[1], v)
		}
	}

	// c: 0 for even n; n = 2m+1 gives (-1)^m S_m^2
	{
		maxM := (bigN - 1) / 2
		s := make([]*big.Rat, maxM+1)
		s[0] = ratInt(2)
		if maxM >= 1 {
			s[1] = ratInt(40)
		}
		for m := 0; m+2 <= maxM; m++ {
			if s[m] == nil || s[m+1] == nil || s[m].Sign() == 0 {
				continue
			}
			mm := int64(m)
			num := big.NewInt(1)
			for _, f := range []int64{8*mm + 7, 8*mm + 9, 8*mm + 11, 8*mm + 13} {
				num.Mul(num, big.NewInt(f))
			}
			den := big.NewInt(1)
			for _, f := range []int64{4*mm + 3, 4*mm + 5, 4*mm + 5, 4*mm + 7} {
				den.Mul(den, big.NewInt(f))
			}
			v := new(big.Rat).Mul(s[m+1], s[m+1])
			v.Quo(v, s[m])
			v.Mul(v, new(big.Rat).SetFrac(num, den))
			s[m+2] = v
		}
		for n := 1; n <= bigN; n++ {
			if n%2 == 0 {
				out[2] = append(out[2], ratInt(0))
				continue
			}
			m := (n - 1) / 2
			if s[m] == nil {
				out[2] = append(out[2], nil)
				continue
			}
			v := new(big.Rat).Mul(s[m], s[m])
			if m%2 == 1 {
				v.Neg(v)
			}
			out[2] = append(out[2], v)
		}
	}

	// d: X_1 = -12, X_2 = 240,
	//    X_{n+2} = X_{n+1}^2 / X_n * (4n+e)(4n+e+4) / ((2n+1)(2n+3)), e = 3 (n odd) or 1 (n even)
	{
		x := make([]*big.Rat, bigN+1)
		x[1] = ratInt(-12)
		x[2] = ratInt(240)
		for n := 1; n+2 <= bigN; n++ {
			if x[n] == nil || x[n+1] == nil || x[n].Sign() == 0 {
				continue
			}
			e := int64(1)
			if n%2 == 1 {
				e = 3
			}
			nn := int64(n)
			num := new(big.Int).Mul(big.NewInt(4*nn+e), big.NewInt(4*nn+e+4))
			den := new(big.Int).Mul(big.NewInt(2*nn+1), big.NewInt(2*nn+3))
			v := new(big.Rat).Mul(x[n+1], x[n+1])
			v.Quo(v, x[n])
			v.Mul(v, new(big.Rat).SetFrac(num, den))
			x[n+2] = v
		}
		for n := 1; n <= bigN; n++ {
			out[3] = append(out[3], x[n])
		}
	}
	return out
}

// ---------------------------------------------------------------- factoring

func primesBelow(limit int) []int64 {
	comp := make([]bool, limit)
	var ps []int64
	for i := 2; i < limit; i++ {
		if comp[i] {
			continue
		}
		ps = append(ps, int64(i))
		for j := i * i; j < limit; j += i {
			comp[j] = true
		}
	}
	return ps
}

// trialFactor returns the [prime, exponent] pairs for primes below primeCap and
// whether the remaining cofactor is 1.
func trialFactor(x *big.Int, primes []int64) ([][2]int64, bool) {
	res := make([][2]int64, 0)
	if x.Sign() == 0 {
		return res, true
	}
	r := new(big.Int).Abs(x)
	q := new(big.Int)
	m := new(big.Int)
	for _, p := range primes {
		bp := big.NewInt(p)
		e := int64(0)
		for {
			q.QuoRem(r, bp, m)
			if m.Sign() != 0 {
				break
			}
			r.Set(q)
			e++
		}
		if e > 0 {
			res = append(res, [2]int64{p, e})
		}
	}
	return res, r.Cmp(big.NewInt(1)) == 0
}

// ---------------------------------------------------------------- output

type familyOut struct {
	Small      []string     `json:"small"`
	Digits     []int        `json:"digits"`
	Mod1       []uint64     `json:"mod1"`
	Mod2       []uint64     `json:"mod2"`
	Mismatches int          `json:"mismatches"`
	Factors    [][][2]int64 `json:"factors"`
	Smooth     bool         `json:"smooth"`
}

type familiesOut struct {
	A familyOut `json:"a"`
	B familyOut `json:"b"`
	C familyOut `json:"c"`
	D familyOut `json:"d"`
}

type dataOut struct {
	N        int         `json:"N"`
	FactorN  int         `json:"factor_N"`
	Families familiesOut `json:"families"`
}

type topOut struct {
	Claim int     `json:"claim"`
	Data  dataOut `json:"data"`
}

func previousPrime(start uint64) uint64 {
	for v := start; ; v-- {
		if new(big.Int).SetUint64(v).ProbablyPrime(40) {
			return v
		}
	}
}

func main() {
	t0 := time.Now()

	d := buildDelannoy(2*bigN + 2)
	primes := primesBelow(primeCap)
	if len(primes) != 78 || primes[len(primes)-1] != 397 {
		fail("prime table below %d", primeCap)
	}
	checkPrimes := []uint64{modP1, modP2, previousPrime(1<<61 - 1), previousPrime(1<<62 - 1)}
	for _, p := range checkPrimes[:2] {
		if !new(big.Int).SetUint64(p).ProbablyPrime(40) {
			fail("modulus %d is not prime", p)
		}
	}
	closed := closedForms()

	var fams [4]familyOut
	for f := 0; f < 4; f++ {
		fo := familyOut{Smooth: true, Factors: make([][][2]int64, 0, factorN)}
		for n := 1; n <= bigN; n++ {
			m := buildMatrix(f, d, n)
			det := detBareiss(m)

			if n <= laplaceN {
				if alt := detLaplace(m); alt.Cmp(det) != 0 {
					fail("family %s n=%d: Bareiss %s vs Laplace %s", famNames[f], n, det, alt)
				}
			}
			for _, p := range checkPrimes {
				if got, want := detModP(m, p), residue(det, p); got != want {
					fail("family %s n=%d: modular elimination mod %d gives %d, exact value gives %d",
						famNames[f], n, p, got, want)
				}
			}

			if n <= smallN {
				fo.Small = append(fo.Small, det.String())
			}
			fo.Digits = append(fo.Digits, len(new(big.Int).Abs(det).String()))
			fo.Mod1 = append(fo.Mod1, residue(det, modP1))
			fo.Mod2 = append(fo.Mod2, residue(det, modP2))

			cf := closed[f][n-1]
			switch {
			case cf == nil:
				fo.Mismatches++
				fmt.Fprintf(os.Stderr, "family %s n=%d: closed form undefined (division by zero in recurrence)\n", famNames[f], n)
			case !cf.IsInt():
				fo.Mismatches++
				fmt.Fprintf(os.Stderr, "family %s n=%d: closed form is not an integer\n", famNames[f], n)
			case cf.Num().Cmp(det) != 0:
				fo.Mismatches++
				fmt.Fprintf(os.Stderr, "family %s n=%d: det differs from closed form\n", famNames[f], n)
			}

			if n <= factorN {
				fl, complete := trialFactor(det, primes)
				fo.Factors = append(fo.Factors, fl)
				if !complete {
					fo.Smooth = false
					fmt.Fprintf(os.Stderr, "family %s n=%d: not fully factored by primes below %d\n", famNames[f], n, primeCap)
				}
				// re-multiply the factor list as a check on the factoring
				if complete && det.Sign() != 0 {
					back := big.NewInt(1)
					for _, pe := range fl {
						back.Mul(back, new(big.Int).Exp(big.NewInt(pe[0]), big.NewInt(pe[1]), nil))
					}
					if back.Cmp(new(big.Int).Abs(det)) != 0 {
						fail("family %s n=%d: factor list does not multiply back", famNames[f], n)
					}
				}
			}
		}
		fmt.Fprintf(os.Stderr, "family %s done: mismatches=%d smooth=%v (elapsed %v)\n",
			famNames[f], fo.Mismatches, fo.Smooth, time.Since(t0))
		fams[f] = fo
	}

	out := topOut{Claim: 2, Data: dataOut{N: bigN, FactorN: factorN,
		Families: familiesOut{A: fams[0], B: fams[1], C: fams[2], D: fams[3]}}}
	enc, err := json.Marshal(out)
	if err != nil {
		fail("json: %v", err)
	}
	fmt.Println(string(enc))
	fmt.Fprintf(os.Stderr, "total %v\n", time.Since(t0))
}
