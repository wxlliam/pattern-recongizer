# Claim 7: independent recomputation (Go, standard library only)

## What is computed

For rational b, c let T_n(b,c) = [t^n] (t^2 + b t + c)^n, S_p(b,c) = T_0 + ... + T_{p-1},
D = (b-1)^2 - 4c. For each of the 107 primes 5 <= p < 600 and each of the twelve
claimed pairs plus the five control pairs the program computes

- r_p = S_p(b,c) mod p^2, as an integer in 0..p^2-1,
- the Legendre symbol (D | p), taken as the symbol of x*y for D = x/y in lowest terms,

and counts the primes at which r_p is not congruent to the Legendre symbol modulo p^2.

## Method

Four routes to r_p are computed for every pair and every prime. Any disagreement
stops the program with exit status 1.

- A (the reported value). The definition modulo p^2: start from the polynomial 1 and
  multiply p-1 times by t^2 + b t + c, keeping only coefficients of degree <= p-1
  (higher ones never feed back into degree <= p-1). After n multiplications the
  coefficient of t^n is T_n mod p^2. b and c are reduced modulo p^2 by inverting
  their denominators (only 2 and 3 occur).
- B. The definition in exact integer arithmetic (math/big): with L the least common
  denominator of b and c, the integer polynomial L t^2 + (bL) t + (cL) is raised to
  the powers 0..599 once per pair (truncated at degree 599), giving
  T_n = [t^n](...)^n / L^n exactly. Reduction modulo p^2 happens only at the end.
- C. The closed sum T_n = sum_k C(n,2k) C(2k,k) b^(n-2k) c^k, with the binomial
  coefficients taken from Pascal's triangle modulo p^2.
- D. The three-term recurrence (n+1) T_{n+1} = (2n+1) b T_n - n (b^2 - 4c) T_{n-1}
  modulo p^2 (n+1 < p, so n+1 is invertible).

Further internal checks: exact T_1 = b and T_2 = b^2 + 2c; the prime list by sieve
against trial division, with the count 107 asserted; the Legendre symbol by Euler's
criterion against a table of squares modulo p, and the symbol of x*y against the
symbol of x*y^(-1).

## Result

- All four routes agree for all 17 pairs and all 107 primes.
- Twelve claimed pairs: 0 failures in total. The statement is confirmed on this range.
- Control pairs: (3,4) 107 failures, (1,1) 106 failures (the congruence happens to hold
  at p = 103 only), (1,1/2) 105 failures (holds at p = 13 and p = 31 only),
  (5,6) 107 failures, (3,1) 107 failures. First failure is p = 5 for each control.
- Several claimed pairs have identical residue lists (hence identical checksums), which
  is what the claim predicts whenever their D differ by a rational square factor:
  D in {-3, -1/3, -12, -4/3, -3/4} share one list, D in {-1, -4, -1/4} another.

## Running time

About 3 seconds for `go run .` on the 4-core machine (including compilation); the
pairs are processed by up to four goroutines.

## Ambiguities and how they were resolved

1. Control pair (3, 1) has D = (3-1)^2 - 4 = 0. The Legendre symbol (0 | p) is 0 for
   every p, so there is no +1/-1 value. Resolution: "D" is printed as "0",
   "legendre_first" is [0,0,0,0,0,0], "plus" = 0 and "minus" = 0, and a prime counts
   as a failure when r_p is not congruent to 0 modulo p^2. With that convention all
   107 primes fail. (In fact r_p is divisible by p but not by p^2 in the first six
   cases: 5, 21, 11, 117, 221, 19.) The remark in the statement that D is never
   divisible by p refers to the twelve claimed pairs, for which it does hold.
2. "D" formatting: reduced fraction, sign in front of the numerator, "x" when the
   denominator is 1 (e.g. "-3", "-1/3", "0").
3. The Legendre symbol -1 is compared with r_p as the residue p^2 - 1.
4. "failures" at the top level counts the twelve claimed pairs only, as specified;
   the controls carry their own per-pair "failures".
5. Integers are printed as JSON numbers. No floating point is used anywhere.
