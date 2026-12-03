# Short lemmas used as filters (S1-0024 .. S1-0029)

1. **Order 1.** If a rule restricts each multiplicity f_i separately (f_i in a set F_i), the generating function is
   prod_i sum_{f in F_i} q^{if}. Odd parts distinct: prod (1+q^{2i-1})/(1-q^{2i}) = prod over i odd or i = 0 mod 4 of 1/(1-q^i),
   since (-q;q^2) = (q^2;q^4)/(q;q^2). Multiplicities <= 2: prod (1-q^{3i})/(1-q^i) (Glaisher).
2. **Decoupling.** If the sizes (or colours) split into two classes and no condition relates parts of different classes, the
   generating function is the product of the two generating functions. S1-0024: multiples of 3 form 3 x (a Rogers-Ramanujan
   partition), giving 1/((q^3;q^15)(q^12;q^15)); the remaining parts are distinct parts prime to 3, giving
   (-q;q)/(-q^3;q^3) = prod over odd n prime to 3 of 1/(1-q^n). S1-0027: a-coloured parts are Rogers-Ramanujan partitions,
   b-coloured parts are arbitrary distinct parts.
3. **Binary digits.** For multiplicities f_i in {0..3} write f_i = e_i + 2 g_i. The rule 'f_i and f_{i+1} are not both odd'
   restricts only e (e_i + e_{i+1} <= 1: a partition into distinct parts with differences >= 2) and leaves g_i in {0,1} free:
   generating function RR_1(q) * prod (1 + q^{2i}).
4. **Rescaling.** A rule supported on multiples of d, or using only multiplicities divisible by d, is a classical rule with q -> q^d.
5. **Gap matrices in general.** For any rule 'consecutive parts x <= y satisfy y - x >= D[x mod m][y mod m]' with
   D[a][b] = b - a (mod m), conjugation gives  gf = 1/(q^m;q^m)_inf * sum over eventually-zero (rho_j) of q^{sum_j j D[rho_{j+1}][rho_j]}
   (see S1-0001.md, S1-0002.md). The sum is a product whenever D[a][b] = u(a) + v(b) (independent rho_j, linear family) or
   D[a][b] = (r_b - r_a) mod M (MacMahon's major index, cyclic family). Other entries of the census (S1-0032) were not analysed.
