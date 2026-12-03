import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from domino_scan import region, symmetric, canon
from tilings import matchings, aztec
from detscan import lpf

def strip_forced(cells):
    cells = set(cells)
    changed = True
    while changed:
        changed = False
        for c in list(cells):
            if c not in cells: continue
            x, y = c
            nb = [p for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if p in cells]
            if len(nb) == 1:
                cells.discard(c); cells.discard(nb[0]); changed = True
    return cells

def draw(cells):
    xs = [p[0] for p in cells]; ys = [p[1] for p in cells]
    return "\n".join("".join("#" if (x, y) in cells else "." for x in range(min(xs), max(xs) + 1)) for y in range(max(ys), min(ys) - 1, -1))

d = json.load(open(Path(__file__).parent / f"out/domino_scan{sys.argv[1]}.json"))
kinds = {}
for h in d["hits"]:
    lw = tuple(map(tuple, h["lw"])); rw = tuple(map(tuple, h["rw"]))
    n = 4
    r = region(lw, rw, h["w0"], n)
    red = strip_forced(r)
    az = [k for k in range(1, 9) if red and canon(red) == canon(aztec(k))]
    key = (tuple(h["vals"])[:2], "reduces to AD(%d) at n=4" % az[0] if az else ("empty" if not red else f"irreducible core of {len(red)} cells (region {len(r)})"))
    kinds.setdefault(key, []).append((lw, rw, h["w0"], h["sym"]))
for k, v in kinds.items():
    print(k, len(v), "e.g.", v[0])
    if "irreducible" in k[1]:
        lw, rw, w0, _ = v[0]
        print(draw(strip_forced(region(lw, rw, w0, 3))))
