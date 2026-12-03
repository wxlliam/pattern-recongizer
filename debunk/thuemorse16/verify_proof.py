"""Independent re-verification of the finite computation used in proof.md.

Shares no code with a2_automaton.py: Laurent polynomials are plain dicts
{(i, j): exact Python int}; nothing is reduced mod 16 until a comparison is made.

Checks, in the order they are used in proof.md:
  (L1) a(n) = CT[P^n] for n <= 40 against the definition (the identity itself is proved by hand);
  (L2) R(x,y)^2 - R(x^2,y^2) has all coefficients divisible by 16, R = P^8 (exact integers);
  (C)  the orbit of q_s = (-1)^{s_2(s)} P^s (s=0..7) under T_0 = L, T_1 = -L(R .) taken mod 16 is
       recomputed from scratch; it is finite, and every element has constant term 1 mod 16;
  (J)  the orbit agrees with the certificate automaton_mod16.json written by a2_automaton.py.
Exit code 0 iff everything passes.
"""
import json
import sys
from math import comb

M = 16


def mul(A, B):
    out = {}
    for (i, j), a in A.items():
        for (k, l), b in B.items():
            key = (i + k, j + l)
            out[key] = out.get(key, 0) + a * b
    return {k: v for k, v in out.items() if v}


def red(A):
    return {k: v % M for k, v in A.items() if v % M}


def Lam(A):
    return {(i // 2, j // 2): v for (i, j), v in A.items() if i % 2 == 0 and j % 2 == 0}


def neg(A):
    return {k: -v for k, v in A.items()}


def ct(A):
    return A.get((0, 0), 0)


def frozen(A):
    return tuple(sorted(red(A).items()))


P = mul({(0, 0): 1, (1, 0): 1, (0, 1): 1}, {(0, 0): 1, (-1, 0): -1, (0, -1): -1})
assert P == {(0, 0): -1, (1, 0): 1, (0, 1): 1, (-1, 0): -1, (0, -1): -1, (1, -1): -1, (-1, 1): -1}, P
ok = True

# (L1)
pw = {(0, 0): 1}
for n in range(0, 41):
    a_def = sum((-1) ** k * comb(n, k) ** 2 * comb(2 * k, k) for k in range(n + 1))
    if ct(pw) != a_def:
        ok = False
        print("L1 FAIL at n =", n)
    pw = mul(pw, P)
print("(L1) a(n) = CT[P^n] for n <= 40:", "ok" if ok else "FAIL")

# (L2)
Ppow = [{(0, 0): 1}]
for s in range(1, 9):
    Ppow.append(mul(Ppow[-1], P))
R = Ppow[8]
R2 = mul(R, R)
Rx2 = {(2 * i, 2 * j): v for (i, j), v in R.items()}
diff = dict(R2)
for k, v in Rx2.items():
    diff[k] = diff.get(k, 0) - v
l2 = all(v % 16 == 0 for v in diff.values())
# is 16 the exact power?  (for the record)
l2_32 = all(v % 32 == 0 for v in diff.values())
print("(L2) R^2 == R(x^2,y^2) mod 16 with exact integer coefficients:", "ok" if l2 else "FAIL", f"(mod 32 also: {l2_32})")
ok &= l2

Rm = red(R)


def T(r, Q):
    if r == 0:
        return red(Lam(Q))
    return red(neg(Lam(mul(Rm, Q))))


starts = [red(Ppow[s] if bin(s).count("1") % 2 == 0 else neg(Ppow[s])) for s in range(8)]
index = {}
states = []
for q in starts:
    f = frozen(q)
    if f not in index:
        index[f] = len(states); states.append(q)
trans = []
i = 0
while i < len(states):
    row = []
    for r in (0, 1):
        Qn = T(r, states[i])
        f = frozen(Qn)
        if f not in index:
            index[f] = len(states); states.append(Qn)
            if len(states) > 100000:
                print("orbit too large"); sys.exit(1)
        row.append(index[f])
    trans.append(row)
    i += 1
cts = [ct(Q) % M for Q in states]
c_ok = all(c == 1 for c in cts)
rad = max(max(abs(i), abs(j), abs(i + j)) for Q in states for (i, j) in Q)
print(f"(C)  orbit recomputed: {len(states)} states, max support radius {rad}, all constant terms == 1 mod 16:", "ok" if c_ok else "FAIL")
ok &= c_ok

# (J) compare with certificate
try:
    cert = json.load(open("automaton_mod16.json"))
    D = 7
    def from_arr(A):
        return {(i - D, j - D): A[i][j] for i in range(15) for j in range(15) if A[i][j] % M}
    cert_states = [frozen(from_arr(A)) for A in cert["states"]]
    same = (len(cert_states) == len(states) and set(cert_states) == set(index)
            and all(cert_states[cert["transitions"][k][r]] == frozen(T(r, from_arr(cert["states"][k])))
                    for k in range(len(cert_states)) for r in (0, 1))
            and [cert_states[k] for k in cert["start_states"]] == [frozen(q) for q in starts]
            and all(c == 1 for c in cert["constant_terms"]))
    print("(J)  certificate automaton_mod16.json agrees (states, transitions, starts, outputs):", "ok" if same else "FAIL")
    ok &= same
except FileNotFoundError:
    print("(J)  certificate file not found; skipped")

# final: evaluate through the automaton and compare with the definition for n <= 1500 (sanity only)
bad = 0
for n in range(1501):
    s, m = n % 8, n // 8
    st = index[frozen(starts[s])]
    while m:
        st = trans[st][m & 1]; m >>= 1
    pred = (cts[st] * (-1 if bin(n).count("1") % 2 else 1)) % M
    a = sum((-1) ** k * comb(n, k) ** 2 * comb(2 * k, k) for k in range(n + 1))
    if a % M != pred:
        bad += 1
print("sanity: automaton value vs definition mod 16 for n <= 1500: mismatches =", bad)
ok &= bad == 0
print("ALL CHECKS PASS" if ok else "SOME CHECK FAILED")
sys.exit(0 if ok else 1)
