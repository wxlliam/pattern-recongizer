// Claim 7: sums of trinomial coefficients modulo squares of primes.
//
// T_n(b,c) = [t^n] (t^2 + b t + c)^n,  S_p(b,c) = T_0 + ... + T_{p-1},
// D = (b-1)^2 - 4c.  For every prime 5 <= p < 600 and every listed pair we
// compute r_p = S_p mod p^2 and the Legendre symbol (D | p).
//
// Four independent routes to r_p are computed and must agree, otherwise the
// program exits with a non-zero status:
//
//	A. the definition, modulo p^2: repeated multiplication of a polynomial
//	   (truncated at degree p-1) by t^2 + b t + c;
//	B. the definition, exactly: integer polynomial powers of
//	   L t^2 + (bL) t + (cL) with math/big, T_n = coefficient / L^n,
//	   reduced modulo p^2 only at the very end;
//	C. the closed sum T_n = sum_k C(n,2k) C(2k,k) b^(n-2k) c^k with the
//	   binomials taken from Pascal's triangle modulo p^2;
//	D. the three-term recurrence
//	   (n+1) T_{n+1} = (2n+1) b T_n - n (b^2 - 4c) T_{n-1}  modulo p^2.
//
// The Legendre symbol is computed by Euler's criterion and checked against a
// table of the non-zero squares modulo p.
package main

import (
	"encoding/json"
	"fmt"
	"math/big"
	"os"
	"strconv"
	"strings"
	"sync"
)

const bound = 600
const checkMod = 1000000007

type spec struct{ b, c string }

var mainPairs = []spec{
	{"2", "1"}, {"1", "1/4"}, {"2/3", "1/9"}, {"3", "2"}, {"4", "3"}, {"7", "12"},
	{"5/3", "4/9"}, {"2", "1/2"}, {"4/3", "1/9"}, {"1", "1/16"}, {"1", "1/8"}, {"1", "3/16"},
}

var controlPairs = []spec{
	{"3", "4"}, {"1", "1"}, {"1", "1/2"}, {"5", "6"}, {"3", "1"},
}

type pairOut struct {
	B             string  `json:"b"`
	C             string  `json:"c"`
	D             string  `json:"D"`
	ResiduesFirst []int64 `json:"residues_first"`
	LegendreFirst []int   `json:"legendre_first"`
	Checksum      int64   `json:"checksum"`
	Plus          int     `json:"plus"`
	Minus         int     `json:"minus"`
	Failures      int     `json:"failures"`
	FirstFailure  int     `json:"first_failure"`
}

type dataOut struct {
	P        int       `json:"P"`
	Primes   int       `json:"primes"`
	Pairs    []pairOut `json:"pairs"`
	Controls []pairOut `json:"controls"`
	Failures int       `json:"failures"`
}

type result struct {
	Claim int     `json:"claim"`
	Data  dataOut `json:"data"`
}

func die(format string, args ...interface{}) {
	fmt.Fprintf(os.Stderr, "FATAL: "+format+"\n", args...)
	os.Exit(1)
}

// frac is a rational number num/den with den > 0, as written in the statement.
type frac struct{ num, den int64 }

func parseFrac(s string) frac {
	parts := strings.Split(s, "/")
	n, err := strconv.ParseInt(parts[0], 10, 64)
	if err != nil {
		die("cannot parse %q", s)
	}
	d := int64(1)
	if len(parts) == 2 {
		d, err = strconv.ParseInt(parts[1], 10, 64)
		if err != nil || d <= 0 {
			die("cannot parse %q", s)
		}
	} else if len(parts) != 1 {
		die("cannot parse %q", s)
	}
	return frac{n, d}
}

func gcd(a, b int64) int64 {
	if a < 0 {
		a = -a
	}
	if b < 0 {
		b = -b
	}
	for b != 0 {
		a, b = b, a%b
	}
	return a
}

// inverse of a modulo m by the extended Euclidean algorithm.
func invMod(a, m int64) int64 {
	a %= m
	if a < 0 {
		a += m
	}
	r0, r1 := m, a
	s0, s1 := int64(0), int64(1)
	for r1 != 0 {
		q := r0 / r1
		r0, r1 = r1, r0-q*r1
		s0, s1 = s1, s0-q*s1
	}
	if r0 != 1 {
		die("%d is not invertible modulo %d", a, m)
	}
	s0 %= m
	if s0 < 0 {
		s0 += m
	}
	return s0
}

func norm(a, m int64) int64 {
	a %= m
	if a < 0 {
		a += m
	}
	return a
}

func (f frac) mod(m int64) int64 {
	return norm(f.num, m) * invMod(f.den, m) % m
}

func powMod(a, e, m int64) int64 {
	a = norm(a, m)
	r := int64(1) % m
	for e > 0 {
		if e&1 == 1 {
			r = r * a % m
		}
		a = a * a % m
		e >>= 1
	}
	return r
}

func primeList() []int64 {
	sieve := make([]bool, bound)
	var ps []int64
	for i := 2; i < bound; i++ {
		if !sieve[i] {
			if i >= 5 {
				ps = append(ps, int64(i))
			}
			for j := i * i; j < bound; j += i {
				sieve[j] = true
			}
		}
	}
	// second opinion: trial division
	cnt := 0
	for n := 5; n < bound; n++ {
		isP := true
		for d := 2; d*d <= n; d++ {
			if n%d == 0 {
				isP = false
				break
			}
		}
		if isP {
			if ps[cnt] != int64(n) {
				die("prime list disagreement at %d", n)
			}
			cnt++
		}
	}
	if cnt != len(ps) {
		die("prime count disagreement")
	}
	return ps
}

// Legendre symbol of the integer a modulo the odd prime p (0 if p | a).
func legendre(a, p int64) int {
	a = norm(a, p)
	if a == 0 {
		return 0
	}
	e := powMod(a, (p-1)/2, p)
	var byEuler int
	switch e {
	case 1:
		byEuler = 1
	case p - 1:
		byEuler = -1
	default:
		die("Euler criterion gave %d modulo %d", e, p)
	}
	// brute force: is a among the squares x^2, 1 <= x <= (p-1)/2 ?
	byTable := -1
	for x := int64(1); x <= (p-1)/2; x++ {
		if x*x%p == a {
			byTable = 1
			break
		}
	}
	if byEuler != byTable {
		die("Legendre symbol disagreement for a=%d p=%d", a, p)
	}
	return byEuler
}

// Route A: definition modulo m = p^2 with truncated polynomial powers.
func sumByPowering(b, c, p, m int64) int64 {
	n := int(p)
	a := make([]int64, n)
	a[0] = 1 // (t^2+bt+c)^0
	s := int64(1)
	for step := 1; step < n; step++ {
		for j := n - 1; j >= 0; j-- {
			v := c * a[j]
			if j >= 1 {
				v += b * a[j-1]
			}
			if j >= 2 {
				v += a[j-2]
			}
			a[j] = v % m
		}
		s += a[step]
	}
	return s % m
}

// Route C: closed binomial sum with Pascal's triangle modulo m.
func sumByBinomials(b, c, p, m int64) int64 {
	n := int(p)
	row := make([]int64, n+1)
	row[0] = 1
	central := make([]int64, n/2+1)
	central[0] = 1
	bp := make([]int64, n)
	cp := make([]int64, n)
	bp[0], cp[0] = 1, 1
	for i := 1; i < n; i++ {
		bp[i] = bp[i-1] * b % m
		cp[i] = cp[i-1] * c % m
	}
	s := int64(1) // T_0
	for r := 1; r < n; r++ {
		for k := r; k >= 1; k-- {
			row[k] = (row[k] + row[k-1]) % m
		}
		if r%2 == 0 {
			central[r/2] = row[r/2]
		}
		var t int64
		for k := 0; 2*k <= r; k++ {
			term := row[2*k] * central[k] % m
			term = term * bp[r-2*k] % m
			term = term * cp[k] % m
			t += term
		}
		s = (s + t) % m
	}
	return s
}

// Route D: three-term recurrence modulo m (n+1 < p is invertible).
func sumByRecurrence(b, c, p, m int64) int64 {
	disc := norm(b*b%m-4*c%m, m)
	prev, cur := int64(1), b%m // T_0, T_1
	s := (prev + cur) % m
	for n := int64(1); n+1 < p; n++ {
		v := (2*n + 1) % m * b % m * cur % m
		v = norm(v-n*disc%m*prev%m, m)
		next := v * invMod(n+1, m) % m
		prev, cur = cur, next
		s = (s + cur) % m
	}
	return s
}

// Route B, part 1: exact diagonal coefficients diag[n] = [t^n](L t^2 + B t + C)^n
// for 0 <= n < bound, where B = bL and C = cL are integers.
func exactDiagonal(L, B, C int64) []*big.Int {
	N := bound
	a := make([]*big.Int, N)
	for i := range a {
		a[i] = new(big.Int)
	}
	a[0].SetInt64(1)
	bl, bb, bc := big.NewInt(L), big.NewInt(B), big.NewInt(C)
	diag := make([]*big.Int, N)
	diag[0] = big.NewInt(1)
	tmp := new(big.Int)
	for step := 1; step < N; step++ {
		top := 2 * step
		if top > N-1 {
			top = N - 1
		}
		for j := top; j >= 0; j-- {
			a[j].Mul(a[j], bc)
			if j >= 1 {
				tmp.Mul(a[j-1], bb)
				a[j].Add(a[j], tmp)
			}
			if j >= 2 {
				tmp.Mul(a[j-2], bl)
				a[j].Add(a[j], tmp)
			}
		}
		diag[step] = new(big.Int).Set(a[step])
	}
	return diag
}

// Route B, part 2: S_p = sum_{n<p} diag[n] / L^n reduced modulo m.
func sumFromExact(diag []*big.Int, L, p, m int64) int64 {
	bm := big.NewInt(m)
	invL := invMod(L, m)
	w := int64(1)
	s := int64(0)
	tmp := new(big.Int)
	for n := int64(0); n < p; n++ {
		tmp.Mod(diag[n], bm) // non-negative
		s = (s + tmp.Int64()*w) % m
		w = w * invL % m
	}
	return s
}

func compute(sp spec, primes []int64) pairOut {
	fb, fc := parseFrac(sp.b), parseFrac(sp.c)

	// D = (b-1)^2 - 4c exactly.
	rb := big.NewRat(fb.num, fb.den)
	rc := big.NewRat(fc.num, fc.den)
	bm1 := new(big.Rat).Sub(rb, big.NewRat(1, 1))
	D := new(big.Rat).Mul(bm1, bm1)
	D.Sub(D, new(big.Rat).Mul(big.NewRat(4, 1), rc))
	dx, dy := D.Num(), D.Denom() // reduced, dy > 0
	var dstr string
	if dy.Cmp(big.NewInt(1)) == 0 {
		dstr = dx.String()
	} else {
		dstr = dx.String() + "/" + dy.String()
	}
	if !dx.IsInt64() || !dy.IsInt64() {
		die("D out of range")
	}
	dxi, dyi := dx.Int64(), dy.Int64()

	// exact sanity checks on the first values: T_1 = b, T_2 = b^2 + 2c.
	L := fb.den / gcd(fb.den, fc.den) * fc.den
	BL := fb.num * (L / fb.den)
	CL := fc.num * (L / fc.den)
	diag := exactDiagonal(L, BL, CL)
	t1 := new(big.Rat).SetFrac(diag[1], big.NewInt(L))
	t2 := new(big.Rat).SetFrac(diag[2], big.NewInt(L*L))
	want2 := new(big.Rat).Mul(rb, rb)
	want2.Add(want2, new(big.Rat).Mul(big.NewRat(2, 1), rc))
	if t1.Cmp(rb) != 0 || t2.Cmp(want2) != 0 {
		die("exact T_1/T_2 check failed for (%s, %s)", sp.b, sp.c)
	}

	out := pairOut{B: sp.b, C: sp.c, D: dstr,
		ResiduesFirst: []int64{}, LegendreFirst: []int{}}
	var checksum int64
	var holds []int64 // primes at which the congruence holds (stderr only)
	for i, p := range primes {
		m := p * p
		b, c := fb.mod(m), fc.mod(m)
		rA := sumByPowering(b, c, p, m)
		rB := sumFromExact(diag, L, p, m)
		rC := sumByBinomials(b, c, p, m)
		rD := sumByRecurrence(b, c, p, m)
		if rA != rB || rA != rC || rA != rD {
			die("route disagreement for (%s, %s) at p=%d: A=%d B=%d C=%d D=%d",
				sp.b, sp.c, p, rA, rB, rC, rD)
		}
		// Legendre symbol of D = x/y is that of x*y.
		leg := legendre(norm(dxi, p)*norm(dyi, p)%p, p)
		// second form: x * y^{-1} modulo p must give the same symbol.
		if dyi%p != 0 {
			if leg2 := legendre(norm(dxi, p)*invMod(dyi, p)%p, p); leg2 != leg {
				die("Legendre x*y versus x/y disagreement at p=%d", p)
			}
		}
		if i < 6 {
			out.ResiduesFirst = append(out.ResiduesFirst, rA)
			out.LegendreFirst = append(out.LegendreFirst, leg)
		}
		checksum = (checksum + rA) % checkMod
		switch leg {
		case 1:
			out.Plus++
		case -1:
			out.Minus++
		}
		target := norm(int64(leg), m)
		if rA != target {
			out.Failures++
			if out.FirstFailure == 0 {
				out.FirstFailure = int(p)
			}
		} else {
			holds = append(holds, p)
		}
	}
	out.Checksum = checksum
	if len(holds) <= 5 {
		fmt.Fprintf(os.Stderr, "(%s, %s): congruence holds only at primes %v\n", sp.b, sp.c, holds)
	}
	return out
}

func main() {
	primes := primeList()
	if len(primes) != 107 || primes[0] != 5 || primes[5] != 19 {
		die("unexpected prime list: %d primes", len(primes))
	}

	all := append(append([]spec{}, mainPairs...), controlPairs...)
	outs := make([]pairOut, len(all))
	var wg sync.WaitGroup
	sem := make(chan struct{}, 4)
	for i := range all {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			sem <- struct{}{}
			outs[i] = compute(all[i], primes)
			<-sem
			fmt.Fprintf(os.Stderr, "done (%s, %s): D=%s failures=%d first_failure=%d\n",
				all[i].b, all[i].c, outs[i].D, outs[i].Failures, outs[i].FirstFailure)
		}(i)
	}
	wg.Wait()

	res := result{Claim: 7}
	res.Data.P = bound
	res.Data.Primes = len(primes)
	res.Data.Pairs = outs[:len(mainPairs)]
	res.Data.Controls = outs[len(mainPairs):]
	for _, o := range res.Data.Pairs {
		res.Data.Failures += o.Failures
	}
	enc, err := json.Marshal(res)
	if err != nil {
		die("json: %v", err)
	}
	fmt.Println(string(enc))
}
