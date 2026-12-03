"""Aztec diamond AD(n) with a few unit cells removed near the centre: ratio M(AD(n) - S) / M(AD(n)) as exact fractions.
Usage: .venv/bin/python areas/round/aztec_holes.py [NMAX=14]"""
import sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tilings import matchings, aztec
SETS = {"centre horizontal domino {(-1,-1),(0,-1)}": [(-1, -1), (0, -1)],
        "centre-left domino {(-1,0),(-2,0)}": [(-1, 0), (-2, 0)],
        "knight pair {(-1,-1),(0,1)}": [(-1, -1), (0, 1)],
        "pair {(-2,0),(0,1)}": [(-2, 0), (0, 1)],
        "pair {(-1,0),(1,1)}": [(-1, 0), (1, 1)],
        "pair {(0,1),(1,1)}": [(0, 1), (1, 1)],
        "central 2x2 block": [(-1, -1), (0, -1), (-1, 0), (0, 0)]}
if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    for name, S in SETS.items():
        out = []
        for n in range(3, NMAX + 1):
            out.append(Fraction(matchings(aztec(n) - set(S)), 2 ** (n * (n + 1) // 2)))
        print(name, "n=3..: ", ", ".join(map(str, out)))
