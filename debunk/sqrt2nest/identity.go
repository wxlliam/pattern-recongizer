// Attack 1b (different method, different language): no table at all.
//
// Let f(n) = 2*(n - floor(n/sqrt2)).  By strong induction, a(m) = f(m) for all m < n together with
//   (W)  1 <= f(n-3) <= n-1  and  1 <= n-1-f(n-2) <= n-1
//   (I)  f(n) = f(f(n-3)) + f(n-1-f(n-2))
// gives a(n) = f(n).  So "claim holds for all n <= N" is equivalent to "(W) and (I) hold for 4 <= n <= N"
// (plus the three seeds).  This program checks (W) and (I) with exact integer arithmetic and O(1) memory.
//
// floor(m/sqrt2) is tracked exactly by the invariant  r = m^2 - 2k^2,  0 <= r < 4k+2  (<=> 2k^2 <= m^2 < 2(k+1)^2),
// updated when m moves by +-1.  All quantities stay below 2^63 for N <= 1e15 (r < 4k+2+2m+1).
// The tracker is cross-checked against math/big integer square roots at sampled points.
//
// usage: go run identity.go N
package main

import (
	"fmt"
	"math/big"
	"os"
	"strconv"
)

type tr struct{ m, k, r int64 }

func (t *tr) fix() {
	for t.r >= 4*t.k+2 {
		t.r -= 4*t.k + 2
		t.k++
	}
	for t.r < 0 {
		t.k--
		t.r += 4*t.k + 2
	}
}
func (t *tr) to(m int64) {
	for t.m < m {
		t.r += 2*t.m + 1
		t.m++
		t.fix()
	}
	for t.m > m {
		t.m--
		t.r -= 2*t.m + 1
		t.fix()
	}
}

func bigFloor(m int64) int64 { // isqrt(floor(m^2/2))
	b := big.NewInt(m)
	b.Mul(b, b)
	b.Rsh(b, 1)
	b.Sqrt(b)
	return b.Int64()
}

func main() {
	N := int64(1000000)
	if len(os.Args) > 1 {
		v, err := strconv.ParseFloat(os.Args[1], 64)
		if err != nil {
			panic(err)
		}
		N = int64(v)
	}
	// seeds
	for n := int64(1); n <= 3; n++ {
		if 2*(n-bigFloor(n)) != 2 {
			fmt.Println("SEED MISMATCH", n)
			os.Exit(1)
		}
	}
	var tn, t1, t2 tr // trackers for n, m1=f(n-3), m2=n-1-f(n-2); all start at m=0,k=0,r=0
	kHist := [4]int64{0, bigFloor(1), bigFloor(2), bigFloor(3)} // kHist[j%4] = floor(j/sqrt2) for last 4 j
	tn.to(3)
	bad := int64(0)
	next := int64(10)
	sample := int64(1)
	for n := int64(4); n <= N; n++ {
		tn.to(n)
		kn3 := kHist[(n-3)&3]
		kn2 := kHist[(n-2)&3]
		kHist[n&3] = tn.k
		m1 := 2 * (n - 3 - kn3)
		m2 := n - 1 - 2*(n-2-kn2)
		if m1 < 1 || m1 > n-1 || m2 < 1 || m2 > n-1 {
			fmt.Printf("ILL-DEFINED n=%d m1=%d m2=%d\n", n, m1, m2)
			os.Exit(1)
		}
		t1.to(m1)
		t2.to(m2)
		lhs := n - tn.k
		rhs := (m1 - t1.k) + (m2 - t2.k)
		if lhs != rhs {
			bad++
			if bad <= 20 {
				fmt.Printf("IDENTITY FAILS n=%d: f(n)=%d f(m1)+f(m2)=%d (m1=%d m2=%d)\n", n, 2*lhs, 2*rhs, m1, m2)
			}
		}
		if n == sample { // exact cross-check of all three trackers against big-integer isqrt
			if tn.k != bigFloor(n) || t1.k != bigFloor(m1) || t2.k != bigFloor(m2) {
				fmt.Printf("TRACKER BUG at n=%d\n", n)
				os.Exit(2)
			}
			sample = sample*3/2 + 7
		}
		if n == next {
			fmt.Printf("ok to n=%d  f(n)=%d  failures=%d\n", n, 2*lhs, bad)
			next *= 10
		}
	}
	if tn.k != bigFloor(N) {
		fmt.Println("TRACKER BUG at end")
		os.Exit(2)
	}
	fmt.Printf("DONE N=%d failures=%d\n", N, bad)
	if bad != 0 {
		os.Exit(1)
	}
}
