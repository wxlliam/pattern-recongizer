"""Calibration suite.

Each detector must rediscover a planted, well-known theorem, and the kill stage
must kill well-known small-case lies.  If these fail, nothing the engine reports
can be trusted.
"""
from fractions import Fraction
from math import comb

import pytest

from hunter import kill, explain, constants
from hunter.detect import recur, series, congr, match


# ----------------------------------------------------------------- generators (brute force)

def dyck_count(n):
    """Dyck paths of semilength n, counted by a height DP (not by the Catalan formula)."""
    row = {0: 1}
    for _ in range(2 * n):
        nxt = {}
        for h, c in row.items():
            nxt[h + 1] = nxt.get(h + 1, 0) + c
            if h > 0:
                nxt[h - 1] = nxt.get(h - 1, 0) + c
        row = nxt
    return row.get(0, 0)


def partitions_diff2(N):
    """Number of partitions of n into parts that differ by at least 2, n = 0..N."""
    # f[n][m] = partitions of n with all parts >= m and gaps >= 2
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def f(n, m):
        if n == 0:
            return 1
        return sum(f(n - k, k + 2) for k in range(m, n + 1))
    return [f(n, 1) for n in range(N + 1)]


def aztec_matchings(n):
    """Domino tilings of the Aztec diamond of order n by a row-by-row transfer DP (broken profile)."""
    cells = set()
    for x in range(-n, n):
        for y in range(-n, n):
            if abs(x + 0.5) + abs(y + 0.5) <= n:
                cells.add((x, y))
    order = sorted(cells)
    idx = {c: i for i, c in enumerate(order)}
    from functools import lru_cache
    import sys
    sys.setrecursionlimit(100000)

    @lru_cache(maxsize=None)
    def go(i, used):
        while i < len(order) and (used >> i) & 1:
            i += 1
        if i == len(order):
            return 1
        x, y = order[i]
        tot = 0
        for nb in ((x, y + 1), (x + 1, y)):
            j = idx.get(nb)
            if j is not None and not (used >> j) & 1:
                tot += go(i + 1, (used | (1 << j)) >> 0)
        return tot
    return go(0, 0)


# ----------------------------------------------------------------- rediscovery

def test_rediscover_catalan_recurrence():
    seq = [dyck_count(n) for n in range(30)]
    assert seq[:8] == [1, 1, 2, 5, 14, 42, 132, 429]
    hg = recur.hypergeometric(seq)
    assert hg and hg["order"] == 1 and hg["degree"] == 1
    # (n+2) a(n+1) - (4n+2) a(n) = 0, up to sign
    p0, p1 = hg["polys"]
    assert {tuple(p0), tuple(p1)} in ({(-2, -4), (2, 1)}, {(2, 4), (-2, -1)})
    assert recur.cfinite(seq) is None


def test_rediscover_fibonacci_cfinite():
    seq = [0, 1]
    while len(seq) < 40:
        seq.append(seq[-1] + seq[-2])
    rec = recur.cfinite(seq)
    assert rec["order"] == 2 and rec["coeffs"] == [Fraction(1), Fraction(1)]
    assert recur.cfinite([n * n * n + 2 for n in range(30)])["order"] == 4
    assert recur.polynomial([n * n * n + 2 for n in range(30)])["degree"] == 3


def test_rediscover_rogers_ramanujan():
    c = partitions_diff2(60)
    hit = series.periodic_product(c)
    assert hit is not None
    assert hit["modulus"] == 5
    assert hit["residues"] == {1: 1, 4: 1}       # parts congruent to +-1 mod 5
    assert hit["check_terms"] >= 50


def test_euler_product_roundtrip():
    a = [1, 0, 2, -1, 0, 3] * 5
    c = series.product_from_exponents(a, 30)
    assert series.euler_exponents(c) == a


def test_rediscover_aztec_diamond_roundness():
    vals = [aztec_matchings(n) for n in range(1, 6)]
    assert vals == [2 ** (n * (n + 1) // 2) for n in range(1, 6)]
    r = series.roundness(vals[-1])
    assert r["round"] and r["largest_prime"] == 2
    assert not series.roundness(2 ** 61 - 1)["round"]


def test_rediscover_wolstenholme_congruence():
    # C(2p-1, p-1) == 1 mod p^3 for primes p >= 5
    ps = [p for p in congr.primes_upto(200)]
    hit = congr.prime_congruence(lambda p: comb(2 * p - 1, p - 1), ps)
    assert hit["target"] == "1" and hit["k"] == 3 and set(hit["exceptions"]) <= {2, 3}


def test_gauss_congruence_tag():
    lucas = [2, 1]
    while len(lucas) < 40:
        lucas.append(lucas[-1] + lucas[-2])
    assert explain.satisfies_gauss(lucas)           # trace of powers of [[1,1],[1,0]]
    assert not explain.satisfies_gauss([n * n + 1 for n in range(40)])
    assert any(t.startswith("cfinite") for t in explain.auto_explain(lucas))


def test_cross_match_binomial_transform():
    cat = [comb(2 * n, n) // (n + 1) for n in range(25)]
    motz = [1, 1]
    for n in range(2, 25):
        motz.append(((2 * n + 1) * motz[n - 1] + (3 * n - 3) * motz[n - 2]) // (n + 2))
    # Catalan(n+1) = sum_k C(n,k) Motzkin(k)
    hits = match.cross_match({"catalan": cat, "motzkin": motz, "squares": [n * n for n in range(25)]})
    assert any(h["a"] == "catalan" and h["a_offset"] == 1 and h["b"] == "motzkin"
               and h["transform"] == "binomial" for h in hits)


# ----------------------------------------------------------------- small-case lies must die

def goebel_first_nonintegral(n_max):
    """Goebel: x(0) = 1, x(n) = (1 + x(0)^2 + ... + x(n-1)^2)/n.  First n <= n_max with x(n) not an integer.

    The numbers are doubly exponential, so integrality is tested one prime at a time, p-adically:
    n*x(n) = x(n-1)*(x(n-1) + n - 1) for n >= 2; track x modulo p^e and give up one power of p
    for each factor p divided out.  Exact.
    """
    worst = None
    for p in congr.primes_upto(n_max):
        e = sum(congr.vp(n, p) for n in range(1, n_max + 1)) + 1
        x = 2 % p ** e                       # x(1) = 2
        for n in range(2, n_max + 1):
            num = x * (x + n - 1) % p ** e
            v = congr.vp(n, p)
            if num % p ** v:
                worst = n if worst is None else min(worst, n)
                break
            e -= v
            x = (num // p ** v) * pow(n // p ** v, -1, p ** e) % p ** e
    return worst


def test_kill_goebel_integrality():
    """x(n) is an integer for every n <= 42 and fails at n = 43: the classic small-case lie."""
    assert goebel_first_nonintegral(42) is None
    res = kill.extend(lambda N: goebel_first_nonintegral(N) is None or f"x({goebel_first_nonintegral(N)}) is not an integer",
                      [20, 42, 43, 60])
    assert not res.survived and res.counterexample == 43 and "x(43)" in res.detail


def test_kill_circle_division():
    """Regions cut by chords between n points on a circle: 1,2,4,8,16 then 31, not 32."""
    regions = lambda n: comb(n, 4) + comb(n, 2) + 1
    res = kill.compare_sequences(regions, lambda n: 2 ** (n - 1), range(1, 12))
    assert not res.survived and res.counterexample == 6 and res.truth == "Refuted"


def test_kill_prime_polynomial():
    """n^2 + n + 41 is prime for n = 0..39 and composite at n = 40."""
    import flint
    res = kill.extend(lambda n: bool(flint.fmpz(n * n + n + 41).is_prime()), range(0, 100))
    assert not res.survived and res.counterexample == 40


def test_surplus_bits_penalises_search_size():
    terms = [5, 14, 42, 132, 429, 1430]
    assert match.surplus_bits(terms, hypotheses_tried=1) > match.surplus_bits(terms, hypotheses_tried=10**6) + 19
    assert match.surplus_bits(terms, fitted_params=3) < match.surplus_bits(terms)


# ----------------------------------------------------------------- constants

def test_certified_cf_of_e():
    # e bracketed by exact partial sums of sum 1/k!
    s, f = Fraction(0), 1
    for k in range(0, 40):
        if k:
            f *= k
        s += Fraction(1, f)
    lo, hi = s, s + Fraction(2, f * 40)
    cf = constants.certified_cf(lo, hi)
    assert cf[:11] == [2, 1, 2, 1, 1, 4, 1, 1, 6, 1, 1] and len(cf) > 30


def test_pcf_golden():
    lo, hi = constants.pcf_convergents(lambda k: 1, lambda k: 1, 50)
    assert abs(float(hi) - 1.618033988749895) < 1e-12


# ----------------------------------------------------------------- ledger rules

def test_candidate_label_rules(tmp_path, monkeypatch):
    from hunter import ledger as L
    monkeypatch.setattr(L, "LEDGER_DIR", tmp_path)
    led = L.Ledger("T0-test")
    good = dict(area="test", kind="equality", statement="s", formal="f", source="src",
                discovery_range="n<10", truth="Tested to N", truth_detail="N = 40",
                novelty="Not found by us", novelty_detail="searches: q1", status="survivor")
    c = led.add(**good)
    assert c.id == "T0-0001"
    with pytest.raises(ValueError):
        led.add(**{**good, "truth": "True"})
    with pytest.raises(ValueError):
        led.add(**{**good, "novelty": "New"})
    with pytest.raises(ValueError):
        led.add(**{**good, "status": "known"})                 # dropped without reason / label mismatch
    with pytest.raises(ValueError):
        led.add(**{**good, "truth": "Tested to N", "truth_detail": "lots"})
    led.update(c.id, status="killed", truth="Refuted", truth_detail="fails at n = 41", drop_reason="counterexample")
    assert led.get(c.id).status == "killed" and len(led.all()) == 1
