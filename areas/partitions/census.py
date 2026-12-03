"""Complete censuses of small local rule classes: EVERY set of allowed windows (not only 'difference' rules).
   python areas/partitions/census.py K w m [bans]
A rule set = for each residue r mod m an arbitrary set of allowed windows (x_s..x_{s+w-1}), x <= K, the all-zero
window always allowed.  Filtered out (and counted): non-primitive period, 'rectangular' tables (order-1 ideals).
"""
import sys, itertools
from core import count
from grid import run, primitive


def rectangular(t, w, A):
    """allowed set is a product set A_0 x A_1 x ... x A_{w-1}  -> no interaction."""
    wins = []
    for code in range(A ** w):
        if (t >> code) & 1:
            c, win = code, []
            for _ in range(w):
                win.append(c % A); c //= A
            wins.append(tuple(reversed(win)))
    proj = [set(x[j] for x in wins) for j in range(w)]
    size = 1
    for p in proj:
        size *= len(p)
    return size == len(wins)


def census(K, w, m, bans=("none",)):
    A = K + 1
    nw = A ** w
    full = (1 << nw) - 1
    banmap = {"none": frozenset(), "f1=0": frozenset((1, f) for f in range(1, A)),
              "f1<=1": frozenset((1, f) for f in range(2, A))}
    tabs_all = [t for t in range(1, 1 << nw, 2)]          # bit 0 (all-zero window) set
    rect = {t: rectangular(t, w, A) for t in tabs_all} if len(tabs_all) <= 70000 else None
    for choice in itertools.product(tabs_all, repeat=m):
        if rect is not None and all(rect[t] for t in choice):
            continue
        if not primitive(choice):
            continue
        for b in bans:
            yield (f"C|K={K}|w={w}|m={m}|T={list(choice)}|{b}", list(choice), w, A, list(range(A)), banmap[b])


def describe(K, w, tabs):
    """Human-readable: the forbidden windows per residue."""
    A = K + 1
    out = []
    for r, t in enumerate(tabs):
        forb = []
        for code in range(A ** w):
            if not (t >> code) & 1:
                c, win = code, []
                for _ in range(w):
                    win.append(c % A); c //= A
                forb.append("".join(map(str, reversed(win))))
        out.append(f"s={r} mod {len(tabs)}: forbid " + (",".join(forb) or "-"))
    return " ; ".join(out)


if __name__ == "__main__":
    K, w, m = map(int, sys.argv[1:4])
    bans = tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("none",)
    run(f"census_K{K}_w{w}_m{m}", census(K, w, m, bans))
