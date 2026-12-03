"""Attack 1b: exact big-integer stepping of the order-3 recurrence (found by fit in a1_exact.py)

  (n+3)^2 (4n+5) a(n+3) = -(20n^3+125n^2+254n+165) a(n+2)
                          -(76n^3+399n^2+678n+375) a(n+1)
                          +(100n^3+425n^2+550n+225) a(n)

All arithmetic is exact (gmpy2), every division is checked to be exact, so no 2-adic
precision is lost.  Residues a(n) mod 64 are written to a file for cross-checks.
The recurrence is a fitted one: it is cross-checked against the definition for n<=2000
(a1_exact.py), against the direct modular sum (a1_direct.c) and, for all n, superseded by
the automaton proof (a2_automaton.py).
"""
import sys, time
from gmpy2 import mpz, f_divmod

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1_100_000
out = sys.argv[2] if len(sys.argv) > 2 else "a_mod64.bin"

a0, a1, a2 = mpz(1), mpz(-1), mpz(-1)
res = bytearray(N + 1)
res[0], res[1], res[2] = 1, 63, 63
bad16 = []
n17 = 0  # count of a(n)*tm(n) == 17 mod 32
t0 = time.time()
for n in range(0, N - 2):
    p0 = -225 - 550 * n - 425 * n * n - 100 * n ** 3
    p1 = 375 + 678 * n + 399 * n * n + 76 * n ** 3
    p2 = 165 + 254 * n + 125 * n * n + 20 * n ** 3
    p3 = (n + 3) ** 2 * (4 * n + 5)
    num = -(p2 * a2 + p1 * a1 + p0 * a0)
    q, r = f_divmod(num, p3)
    if r != 0:
        print("INEXACT DIVISION at n+3 =", n + 3)
        sys.exit(1)
    a0, a1, a2 = a1, a2, q
    m = n + 3
    v = int(q & 63)
    res[m] = v
    tm = 15 if bin(m).count("1") & 1 else 1
    if v & 15 != tm:
        bad16.append(m)
        print("VIOLATION mod 16 at n =", m, "a(n) mod 64 =", v, flush=True)
    if m % 50000 == 0:
        print(f"n={m} bits={q.bit_length()} elapsed={time.time()-t0:.0f}s violations={len(bad16)}", flush=True)
open(out, "wb").write(res)
print(f"DONE N={N}: mod-16 Thue-Morse violations: {len(bad16)} {bad16[:10]}")
