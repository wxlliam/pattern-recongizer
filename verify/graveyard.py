"""Recompute, from scratch, the kills shown in the paper's graveyard.

    .venv/bin/python verify/graveyard.py        -> evidence/graveyard.json

Each block restates one guess that held on the range that suggested it and then failed,
and recomputes both the agreement and the failure.  Nothing is imported from hunter/ or
areas/: the definitions are restated here so the file can be read on its own.
Ledger ids are given so the original hunt can be found.
"""
import json
import sys
from math import gcd
from pathlib import Path

sys.set_int_max_str_digits(0)
OUT = Path(__file__).resolve().parent.parent / "evidence" / "graveyard.json"


# -- S3-0033: ascent sequences avoiding 02-1 and 10-2 "are" the Catalan numbers ---------
def ascent_counts(N):
    """w_1 = 0, w_i <= 1 + (number of ascents before i).  Forbidden:
    02-1: adjacent w_i < w_{i+1} and a later w_k strictly between them;
    10-2: adjacent w_i > w_{i+1} and a later w_k > w_i."""
    counts = [0] * (N + 1)

    def ok_new(w, x):
        # does appending x complete a forbidden pattern with an earlier adjacent pair?
        for i in range(len(w) - 1):
            a, b = w[i], w[i + 1]
            if a < x < b:          # 02-1
                return False
            if b < a < x:          # 10-2
                return False
        return True

    def rec(w, asc):
        counts[len(w)] += 1
        if len(w) == N:
            return
        for x in range(asc + 2):
            if ok_new(w, x):
                w.append(x)
                rec(w, asc + (1 if x > w[-2] else 0))
                w.pop()

    rec([0], 0)
    return counts[1:]


def catalan(n):
    c = 1
    for k in range(n):
        c = c * 2 * (2 * k + 1) // (k + 2)
    return c


# -- S6-0024: sandpile at the origin "topples n/4 + n/16 + ... times" -------------------
def origin_topplings(n):
    chips = {(0, 0): n}
    top0 = 0
    stack = [(0, 0)] if n >= 4 else []
    while stack:
        v = stack.pop()
        c = chips.get(v, 0)
        if c < 4:
            continue
        k = c // 4
        chips[v] = c - 4 * k
        if v == (0, 0):
            top0 += k
        x, y = v
        for u in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            chips[u] = chips.get(u, 0) + k
            if chips[u] >= 4:
                stack.append(u)
    return top0


# -- S1-0009: a positional gap rule "is" the first Rogers-Ramanujan product -------------
def gap_rule_counts(N):
    """Partitions l_1 <= l_2 <= ... with l_{j+1} - l_j >= 2, except that after the
    5th, 10th, 15th, ... part the next part only has to be >= the current one."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def ways(rem, last, j):
        # parts placed so far: j of them (j >= 1), the last equal to `last`; rem still to place
        if rem == 0:
            return 1
        gap = 0 if j % 5 == 0 else 2
        return sum(ways(rem - x, x, j + 1) for x in range(last + gap, rem + 1))

    return [1] + [sum(ways(n - x, x, 1) for x in range(1, n + 1)) for n in range(1, N + 1)]


def rr_product(N):
    """Partitions into parts congruent to 1 or 4 mod 5."""
    c = [1] + [0] * N
    for part in range(1, N + 1):
        if part % 5 in (1, 4):
            for n in range(part, N + 1):
                c[n] += c[n - part]
    return c


# -- S6-0005: longest cycle of rule 154 on a ring "is n * 2^floor(log2(odd part of n))" --
RULE154 = {(1, 1, 1): 1, (1, 0, 0): 1, (0, 1, 1): 1, (0, 0, 1): 1}


def step154(s, n):
    return tuple(RULE154.get((s[i - 1], s[i], s[(i + 1) % n]), 0) for i in range(n))


def longest_cycle_154(n):
    mask = (1 << n) - 1

    def f(x):  # new_i = right XOR (left AND NOT centre), bit i = cell i, right neighbour = i+1
        left = ((x << 1) | (x >> (n - 1))) & mask
        right = ((x >> 1) | (x << (n - 1))) & mask
        return right ^ (left & ~x & mask)

    state = bytearray(1 << n)          # 0 unseen, 1 on current path, 2 done
    best = 0
    for s in range(1 << n):
        if state[s]:
            continue
        path, x = [], s
        while state[x] == 0:
            state[x] = 1
            path.append(x)
            x = f(x)
        if state[x] == 1:
            best = max(best, len(path) - path.index(x))
        for y in path:
            state[y] = 2
    return best


def predicted_154(n):
    u = n
    while u % 2 == 0:
        u //= 2
    return n * 2 ** (u.bit_length() - 1)


def period_154(n, live):
    s0 = tuple(1 if i in live else 0 for i in range(n))
    s, t = step154(s0, n), 1
    while s != s0:
        s, t = step154(s, n), t + 1
        if t > 10 ** 6:
            raise RuntimeError("state is not periodic within 10^6 steps")
    return t


# -- S4-0029 / S4-0030: Goebel-type sequences "stay integers" ---------------------------
def first_nonintegral(m, a, shifted, limit):
    """x(1) = a.  shifted=False: n x(n) = x(n-1) (x(n-1)^(m-1) + n - 1)   [Goebel, a = 2]
                 shifted=True : n x(n) = (n-1) x(n-1) + x(n-1)^m
    (the same rule written two ways).  Returns the first n with x(n) not an integer.
    The terms grow doubly exponentially, so each prime is tracked p-adically."""
    def vp(n, p):
        v = 0
        while n % p == 0:
            n //= p
            v += 1
        return v

    primes = [p for p in range(2, limit + 1) if all(p % q for q in range(2, int(p ** 0.5) + 1))]
    first = None
    for p in primes:
        k = sum(vp(n, p) for n in range(2, limit + 1)) + 1
        x = a % p ** k
        for n in range(2, limit + 1):
            mod = p ** k
            y = ((n - 1) * x + pow(x, m, mod)) % mod
            v = vp(n, p)
            if v:
                if y % p ** v:
                    first = n if first is None else min(first, n)
                    break
                k -= v
                y //= p ** v
            x = y * pow(n // p ** v, -1, p ** k) % p ** k
    return first


# -- S4-0038: x(n) x(n-4) = x(n-2) (x(n-1) + x(n-3)), start 1,1,3,3 "stays integral" ----
def laurent_like():
    x = [1, 1, 3, 3]
    n = 4
    while True:
        num = x[n - 2] * (x[n - 1] + x[n - 3])
        q, r = divmod(num, x[n - 4])
        if r:
            return n, len(str(x[-1]))
        x.append(q)
        n += 1


# -- S6-0022: two life-like rules "have the same population forever" --------------------
def moore_populations(steps, survive):
    live = {(0, 0)}
    pops = [1]
    for _ in range(steps):
        cnt = {}
        for (x, y) in live:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        cnt[(x + dx, y + dy)] = cnt.get((x + dx, y + dy), 0) + 1
        new = {c for c, k in cnt.items() if c not in live and k in (1, 6, 8)}
        new |= {c for c in live if cnt.get(c, 0) in survive}
        live = new
        pops.append(len(live))
    return pops


# -- S5-0036 / S5-0044: residues of sigma that "never occur" ----------------------------
def sigma_sieve(N):
    s = [0] * (N + 1)
    for d in range(1, N + 1):
        for k in range(d, N + 1, d):
            s[k] += d
    return s


def tau_sieve(N):
    t = [0] * (N + 1)
    for d in range(1, N + 1):
        for k in range(d, N + 1, d):
            t[k] += 1
    return t


# -- S4-0019: a nested recurrence that "never dies" --------------------------------------
def nested_death(limit):
    a = [0, 1, 1, 2, 2]
    n = 5
    while n <= limit:
        i, j = n - a[n - 2], n - 2 - a[n - 3]
        if not (1 <= i < n and 1 <= j < n):
            return n, a[n - 2], a[n - 3]
        a.append(a[i] + a[j])
        n += 1
    return None


# -- S4-0026: a gcd recurrence whose steps "are all 1 or prime" --------------------------
def gcd_steps(limit):
    a, primes_seen = 9, 0
    for n in range(2, limit + 1):
        g = gcd(n * n, a)
        a += g
        if g > 1:
            if all(g % q for q in range(2, int(g ** 0.5) + 1)):
                primes_seen += 1
            else:
                return n, g, primes_seen
    return None


def first_diff(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)


def main():
    d = {}
    asc = ascent_counts(11)
    cat = [catalan(n) for n in range(1, 12)]
    d["ascent_catalan"] = {"ledger": "S3-0033", "ascent": asc, "catalan": cat, "first_diff_n": first_diff(asc, cat) + 1}

    top = [origin_topplings(n) for n in range(1, 41)]
    formula = [sum(n // 4 ** j for j in range(1, 6)) for n in range(1, 41)]
    d["sandpile"] = {"ledger": "S6-0024", "topplings": top, "formula": formula, "first_diff_n": first_diff(top, formula) + 1}

    gr, rr = gap_rule_counts(40), rr_product(40)
    d["rogers_ramanujan_mimic"] = {"ledger": "S1-0009", "rule": gr, "product": rr, "first_diff_n": first_diff(gr, rr)}

    small = {str(n): longest_cycle_154(n) for n in range(3, 19)}
    pred = {str(n): predicted_154(n) for n in range(3, 19)}
    assert small == pred, (small, pred)
    d["rule154"] = {"ledger": "S6-0005", "longest_cycle": small, "predicted": pred,
                    "n": 38, "predicted_38": predicted_154(38), "period_of_state_1_5": period_154(38, {1, 5})}

    d["goebel"] = {"ledger": "S4-0029, S4-0030",
                   "squares_start_2": first_nonintegral(2, 2, False, 60),
                   "cubes_start_11": first_nonintegral(3, 11, True, 700)}

    n, digits = laurent_like()
    d["division_recurrence"] = {"ledger": "S4-0038", "first_noninteger_index": n, "digits_of_last_integer": digits}

    pa, pb = moore_populations(52, set()), moore_populations(52, {1, 6, 8})
    k = first_diff(pa, pb)
    d["moore"] = {"ledger": "S6-0022", "first_diff_step": k, "pop_no_survival": pa[k], "pop_survival": pb[k],
                  "pops_no_survival": pa, "pops_survival": pb}

    sg = sigma_sieve(31213)
    n0 = next(n for n in range(1, 31214) if sg[n] % 12 == 10)
    d["sigma_mod_12"] = {"ledger": "S5-0036", "first_n": n0, "sigma": sg[n0]}

    N = 300000
    tau = tau_sieve(N)
    sg2 = sigma_sieve(max(tau))
    viol = sum(1 for n in range(1, N + 1) if sg2[tau[n]] % 12 in (5, 10, 11))
    big = 210 ** 6
    dbig = 7 ** 4                         # 210^6 = 2^6 3^6 5^6 7^6 has (6+1)^4 divisors
    sbig = sum(7 ** i for i in range(5))  # sigma(7^4)
    d["sigma_of_tau"] = {"ledger": "S5-0044", "checked_to": N, "violations_below": viol, "n": str(big), "tau": dbig,
                         "sigma_of_tau": sbig, "residue": sbig % 12}

    n, a2, a3 = nested_death(10 ** 6)
    d["nested_death"] = {"ledger": "S4-0019", "undefined_at": n, "a_n_minus_2": a2}

    n, g, ps = gcd_steps(30000)
    d["gcd_steps"] = {"ledger": "S4-0026", "first_composite_n": n, "step": g, "prime_steps_before": ps}

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"claim": "graveyard", "data": d}, indent=1, sort_keys=True) + "\n")
    for k, v in d.items():
        print(k, {a: b for a, b in v.items() if not isinstance(b, (list, dict))})


if __name__ == "__main__":
    main()
