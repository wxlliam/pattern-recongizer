# Wave-2 lemmas (strategy S5-congruences), with the short arguments

Notation: v_p = p-adic valuation, s_p(n) = sum of base-p digits of n, e_11(n) = number of (overlapping) occurrences of 11 in binary n.
Kummer: v_p(C(a+b,a)) = (s_p(a)+s_p(b)-s_p(a+b))/(p-1) = number of carries in a+b. Lucas: C(n,k) == prod C(n_i,k_i) (mod p).

## S5-0055. v_3 of Zagier's sequence B equals s_3(n)
a(n) = sum_k (-1)^k 3^(n-3k) C(n,3k) (3k)!/k!^3. By Legendre v_3((3k)!/k!^3) = (3 s_3(k) - s_3(3k))/2 = s_3(k).
Term k has valuation t(k) = n - 3k + s_3(k) + v_3(C(n,3k)).
For k0 = floor(n/3), n = 3 k0 + n_0: C(n,3k0) = C(n,n_0) == C(n_0,n_0) = 1 (mod 3) by Lucas, so t(k0) = n_0 + s_3(k0) = s_3(n).
For k = k0 - j, j >= 1: t(k) >= n_0 + 3j + s_3(k0 - j) >= n_0 + 3j + s_3(k0) - s_3(j) >= s_3(n) + 2j > s_3(n)
(subadditivity s_3(a+b) <= s_3(a)+s_3(b) and s_3(j) <= j). One term has strictly smallest valuation, so v_3(a(n)) = s_3(n).

## S5-0056. Lucas congruence modulo p^2 for sum_k C(n,k)^p (and modulo p^(r+1) for exponent m p^r)
If x == y (mod p) then x^p == y^p (mod p^2) (and x^(p^r) == y^(p^r) mod p^(r+1)). By Lucas C(n,k) == prod_i C(n_i,k_i) (mod p), hence
C(n,k)^p == prod_i C(n_i,k_i)^p (mod p^2). The k in 0..n with all k_i <= n_i are exactly the digit tuples with k_i <= n_i; for every other
k both sides are == 0 (mod p^p). Summing: sum_k C(n,k)^p == prod_i sum_{j=0}^{n_i} C(n_i,j)^p = prod_i a(n_i) (mod p^2).
Seen for p = 3 (Franel, known), p = 5, p = 7, and for exponent 6 with p = 3.

## S5-0057. sum_k C(n,k)^8 == 2^(s_2(n)) (mod 64) for n >= 1
Row n of Pascal's triangle has 2^(s_2(n)) odd entries (Lucas). For n >= 1 they come in pairs k, n-k with k != n-k (the middle entry
of an even row is even). For odd u, u^8 == 1 (mod 32), so each pair contributes 2u^8 == 2 (mod 64): the odd entries give 2^(s_2(n)) (mod 64).
Even entries contribute multiples of 2^8. In general, for exponent 2^j m (j >= 1): sum_k C(n,k)^(2^j m) == 2^(s_2(n)) (mod 2^min(j+3, 2^j m)).
Consequence for S5-0003 (not ours to settle): its statement v_2 = s_2(n) is immediate whenever s_2(n) <= min(j+2, 2^j m - 1).

## S5-0058. A Rudin-Shapiro residue: sum_k x^k C(n,k) C(2k,k)^2 C(n,2k) == 1 + 4 e_11(n) (mod 8), x odd
v_2(C(2k,k)) = s_2(k) (Kummer). So C(2k,k)^2 == 0 (mod 16) when s_2(k) >= 2, and C(2k,k)^2 = 4u^2 == 4 (mod 32) when k = 2^j.
The k = 0 term is 1. The term k = 2^j is == 4 (mod 8) exactly when C(n,2^j) and C(n,2^(j+1)) are both odd, i.e. bits j and j+1
of n are both 1 (Lucas), and == 0 (mod 8) otherwise. Hence a(n) == 1 + 4 e_11(n) (mod 8): a(n) mod 8 is 1 or 5 according to the
Rudin-Shapiro sign (-1)^(e_11(n)).

## S5-0059. sum_k x^k C(n,k)^2 C(2k,k)^2 == 1 + 4 s_2(n) == 5^(s_2(n)) (mod 16) for x == 1 (mod 4)
Terms with s_2(k) >= 2 vanish mod 16. For k = 2^j: C(2k,k)^2 == 4 (mod 32); C(n,k)^2 == 1 (mod 8) if bit j of n is 1 and == 0 (mod 4)
otherwise; x^k == 1 (mod 4). So the term is == 4 [bit j of n] (mod 16), and a(n) == 1 + 4 s_2(n) (mod 16). Finally 5^s = (1+4)^s == 1 + 4s (mod 16).
Not true mod 32 (n = 2 for x = 1).

## S5-0060. v_2(sum_{k<=n} C(n+k,k)) = s_2(n+1) - 1
Hockey stick: sum_{k=0}^n C(n+k,k) = C(2n+1,n). Kummer: v_2 = s_2(n) + s_2(n+1) - s_2(2n+1) = s_2(n+1) - 1. For odd p the fitted law
(s_p(n) + s_p(n+1) - s_p(2n+1))/(p-1) is the same formula.

## S5-0061. Binomial transform of the Motzkin numbers
sum_k C(n,k) M_k = C_(n+1) (Catalan), and sum_k C(n,2k) C_k 2^(n-2k) = C_(n+1) (Touchard). So v_2 = s_2(n+2) - 1 and, for odd p,
v_p = (s_p(n+1) + s_p(n+2) - s_p(2n+2))/(p-1) by Kummer; the detector found equivalent combinations for p = 2, 3, 5, 7.

## S5-0062. Dominant-term valuations when p divides the weight
Example: a(n) = sum_k 4^k C(2n-2k,n-k). Term k has valuation 2k + s_2(n-k) >= 2k + s_2(n) - s_2(k) >= s_2(n) + k > s_2(n) for k >= 1,
so v_2(a(n)) = v_2(C(2n,n)) = s_2(n). The same one-line comparison gives the other laws of this class (weights 2, -2, 4 at p = 2 and
3, -3 at p = 3 against central binomial factors).

## S5-0063. Definition restated: inverse binomial transform of a binomial transform
For b(n) = sum_k C(n,k) x^k C(2k,k)^c the inverse binomial transform is x^n C(2n,n)^c, so its valuation is n v_p(x) + c v_p(C(2n,n)):
c s_2(n) at p = 2 and c (2 s_p(n) - s_p(2n))/(p-1) for odd p (classes "2*s2(n)", "3*s2(n)", "s3(n) - s3(2n)/2", ... of the detector).

## S5-0070. Alternating sums of Gaussian binomials at q = 3 modulo 27
Gauss: sum_k (-1)^k [n,k]_q = 0 for odd n and prod_{i=1}^{n/2} (1 - q^(2i-1)) for even n. At q = 3 and even n >= 4 this is
(1-3)(1-27)... == -2 (mod 27). Since s_3(n) == n (mod 2), the detector reported it as "a function of s_3(n)".
