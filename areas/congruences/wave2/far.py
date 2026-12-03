"""Kill stage: selected sequences to n = 20000 (residues mod 2^64 / 3^39, 5^27, 7^22 via seqgen).

    .venv/bin/python areas/congruences/wave2/far.py run      # about 6 CPU-minutes
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import zoo2

NFAR = 20000
SEL2 = ["B[2,0,0,0,2;1]", "B[2,0,0,0,2;-3]", "B[1,0,0,0,2;-1]", "B[1,0,0,0,2;3]", "B[0,2,0,0,2;1]", "B[0,2,0,0,2;-3]",
        "B[0,0,0,0,2;1]", "B[0,0,0,0,4;1]", "B[0,0,0,0,4;-3]", "B[2,0,0,0,0;-3]", "B[4,0,0,0,0;-3]", "B[1,0,0,1,2;1]",
        "B[0,0,1,1,2;-1]", "B[2,0,2,0,0;1]", "B[2,0,2,0,0;-3]", "B[0,0,1,2,1;-1]", "B[2,2,0,0,0;1]", "B[1,1,0,0,0;1]",
        "T1^2", "T1^4", "T1^6", "T1^8", "T7^2", "T7^4", "T7^6", "T7^8", "T6^2", "T6^4", "T4^1", "T4^2", "T4^3", "T0^6"]
SEL357 = ["B[3,0,0,0,0;1]", "B[2,1,0,0,0;1]", "B[2,1,0,0,0;-1]", "B[2,0,1,0,0;1]", "B[2,0,0,1,0;1]", "B[1,0,1,1,0;1]",
          "B[0,0,1,1,1;1]", "B[1,2,0,0,0;1]", "B[1,1,0,0,1;-1]", "B[0,0,2,0,1;-3]", "B[1,1,1,0,1;-1]", "B[1,0,2,0,1;-1]",
          "CLF", "zagierB", "T0^6", "T0^5", "T0^7", "B[1,0,2,0,0;1]", "B[3,0,1,0,0;1]"]


def sel_specs(names):
    d = {n: (n, de, s) for n, de, s in zoo2.specs()}
    return [d[n] for n in names]


def load2():
    return zoo2.load(NFAR, "far2", len(SEL2), mask=1)[2]


def load357():
    return zoo2.load(NFAR, "far357", len(SEL357), mask=14)


if __name__ == "__main__":
    from hunter import budget
    with budget("S5-congruences", f"wave2 kill stage: seqgen to n={NFAR}, {len(SEL2)} sequences mod 2^64"):
        zoo2.run(NFAR, "far2", sel_specs(SEL2), mask=1)
    with budget("S5-congruences", f"wave2 kill stage: seqgen to n={NFAR}, {len(SEL357)} sequences mod 3^39, 5^27, 7^22"):
        zoo2.run(NFAR, "far357", sel_specs(SEL357), mask=14)
