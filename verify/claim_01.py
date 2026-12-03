"""Claim 1: the three-colour automaton "code 1749" from one cell has total 2*G(n) + 1,
G = inverse Gray code.           .venv/bin/python verify/claim_01.py [N]

Primary evidence for the paper.  Simulates the automaton directly (numpy, exact small
integers) for n = 0..N and compares with the formula.  Writes evidence/claim_01.json,
from which the paper's figure is drawn.
"""
import json
import sys
from pathlib import Path

import numpy as np

F = np.array([0, 1, 2, 1, 0, 1, 2], dtype=np.int8)      # new value as a function of the three-cell sum


def inverse_gray(n: int) -> int:
    g = 0
    while n:
        g ^= n
        n >>= 1
    return g


def main(N: int = 32768) -> None:
    width = 2 * N + 3
    row = np.zeros(width, dtype=np.int8)
    c = N + 1                                             # index of cell 0
    row[c] = 1
    T, rows = [], []
    checksum = 0
    for n in range(N + 1):
        lo, hi = c - n, c + n + 1
        t = int(row[lo:hi].sum(dtype=np.int64))
        T.append(t)
        checksum += (n + 1) * t
        if n <= 32:
            rows.append("".join(map(str, row[lo:hi].tolist())))
        if n < N:
            a, b = lo - 1, hi + 1                         # cells that can change
            s = row[a - 1:b - 1] + row[a:b] + row[a + 1:b + 1]
            row[a:b] = F[s]
    formula = [2 * inverse_gray(n) + 1 for n in range(N + 1)]
    mism = sum(1 for x, y in zip(T, formula) if x != y)
    data = {"N": N, "T": T[:256], "formula": formula[:256], "mismatches": mism,
            "checksum": str(checksum), "rows": rows}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_01.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"claim": 1, "data": data}, sort_keys=True) + "\n")
    print(f"claim 1: n = 0..{N}: {mism} mismatches; T(0..15) = {T[:16]}; checksum {checksum}")
    if mism:
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 32768)
