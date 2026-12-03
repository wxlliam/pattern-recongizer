"""S5-0046: 2-adic valuation of Lucas-type binomial sums = log2(number of odd terms) = a block statistic of binary n.

    .venv/bin/python areas/congruences/wave2/check_S5-0046.py [NSMALL=300] [--far]

Exact integers for n <= NSMALL (independent code); --far reruns seqgen.c mod 2^64 to n = 20000 (about 1 CPU-minute).
"""
import sys
from math import comb
from checklib import vp, s2, blocks, report, far_check

N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 300
SH = [  # label, term(n,k), predicted valuation, parity test of the term
    ("sum_k C(n,k)^2 C(n,2k)^2", lambda n, k: comb(n, k) ** 2 * comb(n, 2 * k) ** 2, lambda n: blocks(n, "11"), "e11(n) = #'11' in binary n"),
    ("sum_k (-3)^k C(n,k)^2 C(n,2k)^2", lambda n, k: (-3) ** k * comb(n, k) ** 2 * comb(n, 2 * k) ** 2, lambda n: blocks(n, "11"), "e11(n)"),
    ("sum_k (-1)^k C(n,k) C(n,2k)^2", lambda n, k: (-1) ** k * comb(n, k) * comb(n, 2 * k) ** 2, lambda n: blocks(n, "11"), "e11(n)"),
    ("sum_k 3^k C(n,k) C(n,2k)^2", lambda n, k: 3 ** k * comb(n, k) * comb(n, 2 * k) ** 2, lambda n: blocks(n, "11"), "e11(n)"),
    ("sum_k C(n+k,k)^2 C(n,2k)^2", lambda n, k: comb(n + k, k) ** 2 * comb(n, 2 * k) ** 2, lambda n: blocks(n, "10"), "e10(n) = #'10' in binary n"),
    ("sum_k (-3)^k C(n+k,k)^2 C(n,2k)^2", lambda n, k: (-3) ** k * comb(n + k, k) ** 2 * comb(n, 2 * k) ** 2, lambda n: blocks(n, "10"), "e10(n)"),
    ("sum_k C(n,2k)^2", lambda n, k: comb(n, 2 * k) ** 2, lambda n: s2(n) - n % 2, "s2(n) - [n odd] = s2(floor(n/2))"),
    ("sum_k C(n,2k)^4", lambda n, k: comb(n, 2 * k) ** 4, lambda n: s2(n) - n % 2, "s2(n) - [n odd]"),
    ("sum_k (-3)^k C(n,2k)^4", lambda n, k: (-3) ** k * comb(n, 2 * k) ** 4, lambda n: s2(n) - n % 2, "s2(n) - [n odd]"),
    ("sum_k (-3)^k C(n,k)^2", lambda n, k: (-3) ** k * comb(n, k) ** 2, s2, "s2(n)"),
    ("sum_k (-3)^k C(n,k)^4", lambda n, k: (-3) ** k * comb(n, k) ** 4, s2, "s2(n)"),
]
ok = True
for label, term, pred, law in SH:
    vals, odd_ok = [], True
    for n in range(N + 1):
        ts = [term(n, k) for k in range(n + 1)]
        nodd = sum(1 for t in ts if t % 2)
        odd_ok &= nodd == 2 ** pred(n)
        vals.append(vp(sum(ts), 2))
    ok &= report(label, law, vals, [pred(n) for n in range(N + 1)], 1)
    print("   number of odd terms equals 2^law for every n:", odd_ok)
# controls: same recipe, law false
for label, term, pred in [("control sum_k C(n+k,k)^4 vs #zeros", lambda n, k: comb(n + k, k) ** 4, lambda n: bin(n)[2:].count("0")),
                          ("control sum_k C(n,k)^2 C(n,2k) vs e11", lambda n, k: comb(n, k) ** 2 * comb(n, 2 * k), lambda n: blocks(n, "11"))]:
    vals = [vp(sum(term(n, k) for k in range(n + 1)), 2) for n in range(64)]
    report(label, "log2(#odd terms)", vals, [pred(n) for n in range(64)], 1)
if "--far" in sys.argv:
    names = ["B[2,0,0,0,2;1]", "B[2,0,0,0,2;-3]", "B[1,0,0,0,2;-1]", "B[1,0,0,0,2;3]", "B[0,2,0,0,2;1]", "B[0,2,0,0,2;-3]",
             "B[0,0,0,0,2;1]", "B[0,0,0,0,4;1]", "B[0,0,0,0,4;-3]", "B[2,0,0,0,0;-3]", "B[4,0,0,0,0;-3]"]
    e11 = lambda n: blocks(n, "11"); e10 = lambda n: blocks(n, "10"); so = lambda n: s2(n) - n % 2
    fs = [e11, e11, e11, e11, e10, e10, so, so, so, s2, s2]
    ok &= far_check(names, {nm: (2, 0, f, "log2(#odd terms)") for nm, f in zip(names, fs)}, mask=1, tag="chk46")
print("ALL OK" if ok else "FAILURE")
