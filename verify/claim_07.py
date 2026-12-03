"""Claim 7 (lemma): for twelve special pairs (b, c), the sum of the first p "trinomial
middle coefficients" is +1 or -1 modulo p^2, for every prime p >= 5.
                                                   .venv/bin/python verify/claim_07.py [P]

T_n(b,c) = coefficient of t^n in (t^2 + b t + c)^n,   S_p(b,c) = T_0 + T_1 + ... + T_{p-1}.
Claim: S_p(b,c) = ((b-1)^2 - 4c | p)  modulo p^2  (Legendre symbol), for the twelve pairs
below and every prime 5 <= p < P.  The pairs are b = u+v, c = uv for the triangles with
sides 1, sqrt(u), sqrt(v) whose angles are all rational multiples of pi.
Method: write b = B/m, c = C/m^2; then T_n(b,c) = T_n(B,C)/m^n with T_n(B,C) an exact integer,
computed from T_n = sum_k C(n,2k) C(2k,k) B^(n-2k) C^k.  Control pairs must fail.
Writes evidence/claim_07.json.
"""
import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

# (b, c, known reference or "")
PAIRS = [("2", "1"), ("1", "1/4"), ("2/3", "1/9"), ("3", "2"), ("4", "3"), ("7", "12"), ("5/3", "4/9"),
         ("2", "1/2"), ("4/3", "1/9"), ("1", "1/16"), ("1", "1/8"), ("1", "3/16")]
CONTROLS = [("3", "4"), ("1", "1"), ("1", "1/2"), ("5", "6"), ("3", "1")]


def legendre(a: int, p: int) -> int:
    r = pow(a % p, (p - 1) // 2, p)
    return -1 if r == p - 1 else r


def T_integer(B: int, C: int, N: int) -> list[int]:
    out = []
    for n in range(N):
        out.append(sum(comb(n, 2 * k) * comb(2 * k, k) * B ** (n - 2 * k) * C ** k for k in range(n // 2 + 1)))
    return out


def scaled(b: Fraction, c: Fraction):
    m = 1
    while (b * m).denominator != 1 or (c * m * m).denominator != 1:
        m += 1
    return int(b * m), int(c * m * m), m


def run(bs: str, cs: str, primes: list[int], P: int) -> dict:
    b, c = Fraction(bs), Fraction(cs)
    B, C, m = scaled(b, c)
    T = T_integer(B, C, P)
    D = (b - 1) ** 2 - 4 * c
    residues, symbols, bad = [], [], []
    for p in primes:
        q = p * p
        inv, s, pw = pow(m, -1, q), 0, 1
        for n in range(p):
            s = (s + T[n] * pw) % q
            pw = pw * inv % q
        leg = legendre(D.numerator * D.denominator, p)
        residues.append(s)
        symbols.append(leg)
        if (s - leg) % q:
            bad.append(p)
    return {"b": bs, "c": cs, "D": str(D), "residues_first": residues[:6], "legendre_first": symbols[:6],
            "checksum": sum(residues) % 1_000_000_007, "plus": symbols.count(1), "minus": symbols.count(-1),
            "failures": len(bad), "first_failure": bad[0] if bad else 0}


def main(P: int = 600) -> None:
    primes = [p for p in range(5, P) if all(p % q for q in range(2, int(p ** 0.5) + 1))]
    pairs = [run(b, c, primes, P) for b, c in PAIRS]
    controls = [run(b, c, primes, P) for b, c in CONTROLS]
    data = {"P": P, "primes": len(primes), "pairs": pairs, "controls": controls,
            "failures": sum(r["failures"] for r in pairs)}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_07.json"
    out.write_text(json.dumps({"claim": 7, "data": data}, sort_keys=True) + "\n")
    print(f"claim 7: {len(pairs)} pairs x {len(primes)} primes below {P}: {data['failures']} failures")
    for r in controls:
        print(f"         control ({r['b']}, {r['c']}): fails at {r['failures']} of {len(primes)} primes, first at p = {r['first_failure']}")
    if data["failures"] or any(r["failures"] == 0 for r in controls):
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 600)
