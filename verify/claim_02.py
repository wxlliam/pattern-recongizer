"""Claim 2 (lemma): erase the parentheses of an involution; the word is a single n-cycle
for exactly I(n-2) of the I(n) involutions.        .venv/bin/python verify/claim_02.py [N]

Every involution of {1..n} is written in cycle notation, each 2-cycle with its larger
element first, cycles ordered by their smallest element.  Erasing the parentheses gives a
word w_1 ... w_n, read as the permutation i -> w_i.  The script enumerates all involutions
for n = 1..N and counts the words that are one cycle of length n.  It also records the
length of the cycle through 1 (a refinement that is tested, not proved).
Writes evidence/claim_02.json.
"""
import json
import sys
from pathlib import Path


def words(n: int):
    """All erased words, built by taking the smallest unused value m and either
    writing m alone or writing 'x m' for some other unused x."""
    out = []
    used = [False] * (n + 2)
    w = []

    def rec():
        m = 1
        while m <= n and used[m]:
            m += 1
        if m > n:
            out.append(tuple(w))
            return
        used[m] = True
        w.append(m)
        rec()
        w.pop()
        for x in range(m + 1, n + 1):
            if not used[x]:
                used[x] = True
                w.append(x)
                w.append(m)
                rec()
                w.pop()
                w.pop()
                used[x] = False
        used[m] = False

    rec()
    return out


def cycle_len_of_1(w) -> int:
    k, i = 1, w[0]
    while i != 1:
        i = w[i - 1]
        k += 1
    return k


def notation(w) -> str:
    """Rebuild the cycle notation the word came from."""
    s, i, seen = "", 0, set()
    while i < len(w):
        m = min(x for x in range(1, len(w) + 1) if x not in seen)
        if w[i] == m:
            s += f"({m})"
            seen.add(m)
            i += 1
        else:
            s += f"({w[i]} {w[i + 1]})"
            seen.update(w[i:i + 2])
            i += 2
    return s


def main(N: int = 14) -> None:
    inv, cyc, by_pairs, len1 = [], [], [], []
    examples = []
    for n in range(1, N + 1):
        ws = words(n)
        hist = [0] * (n + 1)
        pairs = [0] * (n // 2 + 1)
        for w in ws:
            l = cycle_len_of_1(w)
            hist[l] += 1
            if l == n:
                fixed_blocks = sum(1 for i, x in enumerate(w) if x == min(w[i:]) and (i == 0 or w[i - 1] < x or True)) if False else 0
                k = sum(1 for i in range(n - 1) if w[i] > w[i + 1])       # descents = number of 2-blocks
                pairs[k] += 1
        inv.append(len(ws))
        cyc.append(hist[n])
        by_pairs.append(pairs)
        len1.append(hist[1:])
        if n == 4:
            examples = [{"word": "".join(map(str, w)), "cycles": notation(w), "single_cycle": cycle_len_of_1(w) == n}
                        for w in sorted(ws)]
    I = [1, 1]
    for m in range(2, N + 1):
        I.append(I[-1] + (m - 1) * I[-2])
    target = [None] + [I[n - 2] for n in range(2, N + 1)]
    mism = sum(1 for n in range(2, N + 1) if cyc[n - 1] != target[n - 1]) + sum(1 for n in range(1, N + 1) if inv[n - 1] != I[n])
    data = {"N": N, "involutions": inv, "single_cycles": cyc, "by_pairs": by_pairs, "cycle_of_1": len1,
            "mismatches": mism, "examples_n4": examples}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_02.json"
    out.write_text(json.dumps({"claim": 2, "data": data}, sort_keys=True) + "\n")
    print(f"claim 2: n = 1..{N}: single cycles {cyc}; {mism} mismatches with I(n-2)")
    if mism:
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
