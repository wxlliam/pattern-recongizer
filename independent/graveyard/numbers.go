package main

import (
	"fmt"
	"math/big"
)

// ---------------------------------------------------------------- item 5

func isPrime(n int) bool {
	if n < 2 {
		return false
	}
	for d := 2; d*d <= n; d++ {
		if n%d == 0 {
			return false
		}
	}
	return true
}

func bigPow(p, k int) *big.Int {
	return new(big.Int).Exp(big.NewInt(int64(p)), big.NewInt(int64(k)), nil)
}

// goebelPrime follows x(1) = start, n*x(n) = (n-1)*x(n-1) + x(n-1)^power in the
// p-adic integers, keeping x modulo p^k. Each division by n costs v_p(n)
// digits. Returns the first n <= limit at which the right-hand side is not
// divisible by p^{v_p(n)} (x(n) is then not p-integral), or notFound.
// record, if not nil, is called with x(n) mod p^k and the current k after
// every step, for the exact cross-check on small n.
func goebelPrime(p, start, power, limit int, record func(n int, x *big.Int, k int)) int {
	// total precision loss up to limit is v_p(limit!)
	loss := 0
	for q := p; q <= limit; q *= p {
		loss += limit / q
	}
	k := loss + 2
	mod := bigPow(p, k)
	x := new(big.Int).Mod(big.NewInt(int64(start)), mod)
	bp := big.NewInt(int64(p))
	e := big.NewInt(int64(power))
	for n := 2; n <= limit; n++ {
		// num = (n-1)*x + x^power  (mod p^k)
		num := new(big.Int).Exp(x, e, mod)
		t := new(big.Int).Mul(big.NewInt(int64(n-1)), x)
		num.Add(num, t)
		num.Mod(num, mod)
		// split n = p^v * m
		v, m := 0, n
		for m%p == 0 {
			m /= p
			v++
		}
		for i := 0; i < v; i++ {
			q, r := new(big.Int).QuoRem(num, bp, new(big.Int))
			if r.Sign() != 0 {
				return n
			}
			num = q
		}
		if v > 0 {
			k -= v
			mod = bigPow(p, k)
			num.Mod(num, mod)
		}
		inv := new(big.Int).ModInverse(big.NewInt(int64(m)), mod)
		if inv == nil {
			panic("no inverse")
		}
		x = num.Mul(num, inv)
		x.Mod(x, mod)
		if record != nil {
			record(n, x, k)
		}
	}
	return notFound
}

// goebelExact computes x(1..upTo) with exact big integers (only feasible for
// small upTo) and panics if a division is inexact.
func goebelExact(start, power, upTo int) []*big.Int {
	xs := make([]*big.Int, upTo+1)
	xs[1] = big.NewInt(int64(start))
	e := big.NewInt(int64(power))
	for n := 2; n <= upTo; n++ {
		num := new(big.Int).Exp(xs[n-1], e, nil)
		num.Add(num, new(big.Int).Mul(big.NewInt(int64(n-1)), xs[n-1]))
		q, r := new(big.Int).QuoRem(num, big.NewInt(int64(n)), new(big.Int))
		if r.Sign() != 0 {
			panic(fmt.Sprintf("exact Goebel check: x(%d) not an integer", n))
		}
		xs[n] = q
	}
	return xs
}

// goebelFirstNonInteger = the smallest n <= limit at which x(n) fails to be
// p-integral for some prime p <= limit. (x(n) is an integer iff it is
// p-integral for every prime; denominators only arise from dividing by
// 2..n, so only primes <= n can fail.)
func goebelFirstNonInteger(start, power, limit, exactUpTo int) int {
	exact := goebelExact(start, power, exactUpTo)
	best := notFound
	for p := 2; p <= limit; p++ {
		if !isPrime(p) {
			continue
		}
		at := goebelPrime(p, start, power, limit, func(n int, x *big.Int, k int) {
			if n <= exactUpTo {
				want := new(big.Int).Mod(exact[n], bigPow(p, k))
				if want.Cmp(x) != 0 {
					panic(fmt.Sprintf("p-adic track disagrees with exact x(%d) at p=%d", n, p))
				}
			}
		})
		if at != notFound {
			debugf("goebel start=%d power=%d: prime %d fails first at n=%d\n", start, power, p, at)
			if best == notFound || at < best {
				best = at
			}
		}
	}
	return best
}

func itemGoebel() obj {
	return obj{
		{"squares_start_2", found(goebelFirstNonInteger(2, 2, 60, 22))},
		{"cubes_start_11", found(goebelFirstNonInteger(11, 3, 700, 11))},
		{"ledger", "S4-0029, S4-0030"},
	}
}

// ---------------------------------------------------------------- item 6

func itemDivisionRecurrence() obj {
	const limit = 80
	x := []*big.Int{big.NewInt(1), big.NewInt(1), big.NewInt(3), big.NewInt(3)}
	first := notFound
	for n := 4; n <= limit; n++ {
		num := new(big.Int).Add(x[n-1], x[n-3])
		num.Mul(num, x[n-2])
		q, r := new(big.Int).QuoRem(num, x[n-4], new(big.Int))
		if r.Sign() != 0 {
			first = n
			break
		}
		x = append(x, q)
	}
	var digits any
	if first != notFound {
		digits = s(len(x[first-1].String()))
	}
	if len(x) > 8 {
		debugf("division recurrence x(0..8) = %v\n", x[:9])
	}
	return obj{
		{"first_noninteger_index", found(first)},
		{"digits_of_last_integer", digits},
		{"ledger", "S4-0038"},
	}
}

// ---------------------------------------------------------------- items 8, 9

// sigma = sum of divisors, by trial division up to sqrt(n).
func sigma(n int) int {
	sum := 0
	for d := 1; d*d <= n; d++ {
		if n%d == 0 {
			sum += d
			if e := n / d; e != d {
				sum += e
			}
		}
	}
	return sum
}

// tau = number of divisors, by trial division up to sqrt(n).
func tau(n int) int {
	cnt := 0
	for d := 1; d*d <= n; d++ {
		if n%d == 0 {
			cnt++
			if n/d != d {
				cnt++
			}
		}
	}
	return cnt
}

func itemSigmaMod12() obj {
	const limit = 10000000
	first := notFound
	var sig any
	for n := 1; n <= limit; n++ {
		if v := sigma(n); v%12 == 10 {
			first = n
			sig = s(v)
			break
		}
	}
	return obj{
		{"first_n", found(first)},
		{"sigma", sig},
		{"ledger", "S5-0036"},
	}
}

func itemSigmaOfTau() obj {
	const checkedTo = 300000
	violations := 0
	for n := 1; n <= checkedTo; n++ {
		switch sigma(tau(n)) % 12 {
		case 5, 10, 11:
			violations++
			debugf("sigma(tau(n)) violation below limit at n=%d\n", n)
		}
	}
	n := 1
	for i := 0; i < 6; i++ {
		n *= 210
	}
	t := tau(n)
	st := sigma(t)
	return obj{
		{"checked_to", s(checkedTo)},
		{"violations_below", s(violations)},
		{"n", s(n)},
		{"tau", s(t)},
		{"sigma_of_tau", s(st)},
		{"residue", s(st % 12)},
		{"ledger", "S5-0044"},
	}
}

// ---------------------------------------------------------------- item 10

func itemNestedDeath() obj {
	const limit = 20000000
	a := make([]int, 5, 1<<20) // a[0] unused
	a[1], a[2], a[3], a[4] = 1, 1, 2, 2
	dead := notFound
	for n := 5; n <= limit; n++ {
		i := n - a[n-2]
		j := n - 2 - a[n-3]
		if i < 1 || i > n-1 || j < 1 || j > n-1 {
			dead = n
			debugf("nested: n=%d a(n-2)=%d a(n-3)=%d indices %d, %d\n", n, a[n-2], a[n-3], i, j)
			break
		}
		a = append(a, a[i]+a[j])
	}
	var prev any
	if dead != notFound {
		prev = s(a[dead-2])
	}
	debugf("nested a(1..12) = %v\n", a[1:13])
	return obj{
		{"undefined_at", found(dead)},
		{"a_n_minus_2", prev},
		{"ledger", "S4-0019"},
	}
}

// ---------------------------------------------------------------- item 11

func gcd(a, b int) int {
	for b != 0 {
		a, b = b, a%b
	}
	return a
}

func itemGcdSteps() obj {
	const limit = 2000000 // n*n stays far below 2^63
	a := 9
	primeSteps := 0
	first := notFound
	var step any
	for n := 2; n <= limit; n++ {
		g := gcd(n*n, a)
		if g != 1 {
			if isPrime(g) {
				primeSteps++
			} else {
				first = n
				step = s(g)
				break
			}
		}
		a += g
	}
	return obj{
		{"first_composite_n", found(first)},
		{"step", step},
		{"prime_steps_before", s(primeSteps)},
		{"ledger", "S4-0026"},
	}
}
