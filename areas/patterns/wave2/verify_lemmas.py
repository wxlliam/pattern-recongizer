"""Brute-force checks (pure Python, no shared code with cyc2.c) of the descent-set lemmas used to explain wave-2 hits.
Des(s) = {i : s(i) > s(i+1)}.  Run: .venv/bin/python areas/patterns/wave2/verify_lemmas.py [nmax=9]"""
import sys, itertools
from collections import defaultdict
nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 9
def cyc_lengths(w):
    n = len(w); seen = [False] * n; out = []
    for i in range(n):
        if not seen[i]:
            l, j = 0, i
            while not seen[j]: seen[j] = True; j = w[j]; l += 1
            out.append(l)
    return out
ok_all = True
for n in range(2, nmax + 1):
    full = (1 << (n - 1)) - 1
    T = defaultdict(lambda: defaultdict(int))
    for w in itertools.permutations(range(n)):
        D = 0
        for i in range(n - 1):
            if w[i] > w[i + 1]: D |= 1 << i
        cl = cyc_lengths(w)
        f = cl.count(1)
        if f == 0: T["der"][D] += 1
        if f == 1: T["fix1"][D] += 1
        if len(cl) == 1: T["cyc"][D] += 1
        s = set(cl)
        if s <= {1, 2}: T["ord2"][D] += 1
        if s <= {1, 2, 4}: T["ord4"][D] += 1
        if s <= {1, 2, 4, 8}: T["ord8"][D] += 1
        if s <= {1, 2, 8}: T["12_8"][D] += 1
        if all(l % 4 == 0 for l in cl): T["mult4"][D] += 1
        if s <= {1, 3}: T["ord3"][D] += 1
        if s <= {1, 2, 3}: T["123"][D] += 1
        if s <= {1, 2, 6}: T["126"][D] += 1
    # Lemma A: der_D - fix1_D = (-1)^n if D = {1..n-1}, else 0
    a = all(T["der"][D] - T["fix1"][D] == ((-1) ** n if D == full else 0) for D in range(full + 1))
    sym = lambda key: all(T[key][D] == T[key][full ^ D] for D in range(full + 1))
    res = {k: sym(k) for k in ("ord2", "ord4", "ord8", "12_8", "mult4", "cyc", "ord3", "123", "126")}
    print(f"n={n}: LemmaA(der-fix1) {a};  complement symmetry: " + ", ".join(f"{k}:{v}" for k, v in res.items()))
    ok_all &= a and res["ord2"] and res["ord4"] and res["ord8"] and res["12_8"] and res["mult4"] and (res["cyc"] == (n % 4 != 2))
print("PASS" if ok_all else "FAIL", "- expected: LemmaA True; ord2, ord4, ord8, 12_8, mult4 symmetric for every n; cyc symmetric iff n mod 4 != 2")
