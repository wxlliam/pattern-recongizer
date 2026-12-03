"""Write job files for census.c (S3-patterns).  One file per object type in data/jobs_<T>.txt"""
import itertools, sys
from pathlib import Path
D = Path(__file__).parent / "data"
def vinc(base):
    a, b, c = base
    return [f"{a}-{b}-{c}", f"{a}{b}-{c}", f"{a}-{b}{c}", f"{a}{b}{c}"]
WB = ["000","001","010","011","100","101","110","012","021","102","120","201","210"]
W3 = [v for b in WB for v in vinc(b)]
PB = ["".join(p) for p in itertools.permutations("123")]
P3 = [v for b in PB for v in vinc(b)]
P4 = ["-".join(p) for p in itertools.permutations("1234")]
def sets(pats):
    return [(p,) for p in pats] + list(itertools.combinations(pats, 2))
def write(T, N, ss, tag=None):
    with open(D / f"jobs_{tag or T}.txt", "w") as f:
        for s in ss:
            f.write(f"{T} {N} {' '.join(s)}\n")
    print(tag or T, len(ss))
if __name__ == "__main__":
    write("P", 10, sets(P3) + [(p,) for p in P4] + [(a, b) for a in P3[::4] for b in P4], "P")
    write("P", 10, list(itertools.combinations(P4, 2)), "P44")
    write("Q", 9, [(p,) for p in P3] + list(itertools.combinations(P3[::4], 2)) + [(p,) for p in P4], "Q")
    write("R", 10, sets(W3))
    write("A", 10, sets(W3))
    write("I", 9, sets(W3))
    write("C", 8, sets(W3))
