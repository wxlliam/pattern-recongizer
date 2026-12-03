# Claim 2 - independent recomputation (Go, standard library only)

## What is computed

For n = 1..40 and each of the four families

- a: entry D(|i-j|) - D(i+j+1)
- b: entry D(|i-j|) + D(i+j)
- c: entry D(|i-j|) + D(i+j+1)
- d: entry D(|i-j|) - D(i+j+2)

(rows and columns 0..n-1, D = central Delannoy numbers) the exact integer
determinant, and its comparison with the closed form given in the statement.
Output is one JSON object on stdout: `{"claim": 2, "data": {...}}` with the
keys `N`, `factor_N`, `families.{a,b,c,d}.{small,digits,mod1,mod2,mismatches,factors,smooth}`.

## Method

- D(k) for k = 0..82 from the defining sum `sum_j C(k,j) C(k+j,j)` (math/big).
- Determinant: fraction-free Bareiss elimination on big integers, with a row
  swap when a pivot is zero (needed for family c, whose even-order
  determinants vanish). Each n is eliminated from scratch. Every Bareiss
  division is tested for a zero remainder.
- Closed forms: evaluated with exact rationals (`big.Rat`), the recurrences for
  c and d exactly as written, then tested for being integers and compared with
  the determinant. A non-integer or undefined closed-form value would be
  counted as a mismatch (it did not happen).
- Factorisation: trial division of |det| by the 78 primes below 400, n = 1..24.

## Self-checks inside the program (exit status 1 on disagreement)

1. Delannoy numbers: the binomial sum is compared with the three-term
   recurrence `k D(k) = 3(2k-1) D(k-1) - (k-1) D(k-2)` and with the diagonal of
   the lattice table `T(i,j) = T(i-1,j) + T(i,j-1) + T(i-1,j-1)`.
2. For n <= 12 the Bareiss value is compared with a memoised Laplace
   expansion (subset dynamic programming over columns), which uses no division.
3. For every n and family, the determinant is recomputed by ordinary Gaussian
   elimination over F_p for four primes (1000000007, 998244353, and the largest
   primes below 2^61 and 2^62) and compared with the residue of the exact value.
4. Each complete factor list is multiplied back and compared with |det|.

All checks pass.

## Result

- mismatches: a = 0, b = 0, c = 0, d = 0 (all 160 determinants equal the closed forms).
- smooth: true for all four families (largest prime that occurs for n <= 24 is 89 for a, b, d and 83 for c).
- First values:
  - a: -2, 24, -1120, 206976, -152216064, 446394144768, ...
  - b: 2, -8, -160, 13440, 4612608, -6407571456, ...
  - c: 4, 0, -1600, 0, 188457984, 0, -5907228407382016, 0, ...
  - d: -12, 240, -24640, 8456448, -13129239552, 73506235838464, ...
- Digit counts at n = 40: a 488, b 476, c 1 (zero), d 501.

## Running time

`go run .` takes about 1 second wall clock including compilation (about 0.7 s
of computation) on the 4-core machine used; single-threaded.

## Ambiguities and how they were resolved

- Closed form b, the product index m and the double factorials: for m = 1 the
  factor is `4 * 1!! / ((-1)!! * 1!!) = 4`, using (-1)!! = 1 as stated.
- Closed form d, "e = 3 if n is odd and e = 1 if n is even": n is taken to be
  the index n in `X_{n+2} = ... X_{n+1}^2 / X_n ...` (the smallest index in the
  recurrence step), not the index of the term being produced.
- Closed form c: m in the ratio is likewise the smallest index of the step
  (S_{m+2} from S_{m+1}, S_m).
- "digits": number of decimal digits of |det|, with 0 counted as 1 digit.
- "mod1"/"mod2": the non-negative residue of the signed determinant.
- "factors" when the cofactor after trial division is larger than 1: the list
  would hold only the primes below 400 that divide, and "smooth" would be
  false. This case never occurred, so the choice has no effect on the output.
- "factors" for |det| = 1 would be the empty list, the same as for 0; this
  case does not occur either.
- JSON integers (`digits`, `mod1`, `mod2`) are printed as JSON numbers,
  `small` as decimal strings.
