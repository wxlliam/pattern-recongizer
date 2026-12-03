import itertools
from w2lib import *
PB = ["".join(p) for p in itertools.permutations("123")]
def vinc(b): a, c, d = b; return [f"{a}-{c}-{d}", f"{a}{c}-{d}", f"{a}-{c}{d}", f"{a}{c}{d}"]
P3 = [v for b in PB for v in vinc(b)]
C3 = P3[::4]
P4 = ["-".join(p) for p in itertools.permutations("1234")]
def orbits(sets):
    seen, out = set(), []
    for s in sets:
        c = canon(s)
        if c not in seen: seen.add(c); out.append(c)
    return out
def write(tag, N, NSQ, sets):
    o = orbits(sets)
    with open(HERE / "data" / f"jobs_{tag}.txt", "w") as f:
        for s in o: f.write(f"{N} {NSQ} {' '.join(s)}\n")
    print(tag, len(sets), "sets ->", len(o), "orbits")
write("v3", 12, 10, [(p,) for p in P3] + list(itertools.combinations(P3, 2)))
write("c4", 12, 10, [(p,) for p in P4])
write("v3c4", 12, 10, [(a, b) for a in P3 for b in P4])
write("c4c4", 12, 10, list(itertools.combinations(P4, 2)))
write("c3t", 13, 11, list(itertools.combinations(C3, 3)))
