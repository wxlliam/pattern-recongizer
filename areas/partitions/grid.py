"""Systematic grids of local rule sets.  Usage:  python areas/partitions/grid.py <grid> [args]
Each grid yields (name, tables, w, A, wts, ban) ; screening = product test + clustering of equal counts.
Results -> areas/partitions/out/<grid>.json ; all distinct sequences -> scratch file (for cross-grid clustering).
"""
import sys, json, itertools, math, os, time
from pathlib import Path
from core import count, table_from_pred, ROOT
from hunter import budget
from hunter.detect import series

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
SCR = Path(os.environ.get("S1_SCRATCH", str(OUT)))
N1, N2 = 30, 100


def primitive(tabs):
    m = len(tabs)
    return not any(m % p == 0 and all(tabs[i] == tabs[i % p] for i in range(m)) for p in range(1, m))


# ------------------------------------------------------------------ G1: distinct parts, forbidden differences by residue
def g1(m, W=4, bans=("none", "no1", "no12")):
    ds = list(range(1, W))
    opts = [None] + [frozenset(c) for k in range(W) for c in itertools.combinations(ds, k)]
    tab = {}
    for o in opts:
        tab[o] = table_from_pred(lambda w, o=o: not (w[0] and (o is None or any(w[d] for d in o))), W, 2)
    banmap = {"none": frozenset(), "no1": frozenset({(1, 1)}), "no12": frozenset({(1, 1), (2, 1)}),
              "no2": frozenset({(2, 1)}), "no123": frozenset({(1, 1), (2, 1), (3, 1)})}
    for choice in itertools.product(opts, repeat=m):
        allowed = [r for r in range(m) if choice[r] is not None]
        if not allowed:
            continue
        g = m
        for r in allowed:
            g = math.gcd(g, r)
        if g > 1:
            continue                      # rescaling of a smaller rule
        ok = True
        inter = False
        for r in allowed:
            for d in choice[r]:
                if choice[(r + d) % m] is None:
                    ok = False            # non-canonical: vacuous constraint
                inter = True
        if not ok or not inter:
            continue                      # no interaction = partition ideal of order 1
        tabs = [tab[c] for c in choice]
        if not primitive(tabs):
            continue
        desc = "[" + ",".join("X" if c is None else "{" + "".join(map(str, sorted(c))) + "}" for c in choice) + "]"
        for b in bans:
            yield (f"G1w{W}|m={m}|D={desc}|{b}", tabs, W, 2, [0, 1], banmap[b])


# ------------------------------------------------------------------ G2: multiplicities <= 2, window 3, sum bounds by residue
ADJ = (0,)


def g2_masks():
    masks = {}
    for cap in (0, 1, 2):
        for p in (1, 2, 3, 9):
            for s in (1, 2, 3, 9):
                for t in (1, 2, 3, 4, 9):
                  for adj in ADJ:
                    if cap == 0:
                        t_ = table_from_pred(lambda w: w[0] == 0, 3, 3); key = "X"
                    else:
                        t_ = table_from_pred(lambda w: w[0] == 0 or (w[0] <= cap and w[0] + w[1] <= p and w[0] + w[2] <= s
                                                         and w[0] + w[1] + w[2] <= t and not (adj & 1 and w[1])
                                                         and not (adj & 2 and w[2])), 3, 3)
                        key = f"c{cap}p{p}s{s}t{t}" + ("" if not adj else f"a{adj}")
                    masks.setdefault(t_, key)
    return masks


def g2(m, bans=("none", "f1=0", "f1<=1")):
    # NB the constraint is anchored at the smallest part of the window and only applies when f_s >= 1
    masks = g2_masks()
    items = sorted(masks.items(), key=lambda kv: kv[1])
    banmap = {"none": frozenset(), "f1=0": frozenset({(1, 1), (1, 2)}), "f1<=1": frozenset({(1, 2)}),
              "f1=0,f2<=1": frozenset({(1, 1), (1, 2), (2, 2)}), "f1=f2=0": frozenset({(1, 1), (1, 2), (2, 1), (2, 2)})}
    for choice in itertools.product(items, repeat=m):
        keys = [k for _, k in choice]
        allowed = [r for r in range(m) if keys[r] != "X"]
        if not allowed:
            continue
        g = m
        for r in allowed:
            g = math.gcd(g, r)
        if g > 1:
            continue
        tabs = [t for t, _ in choice]
        if not primitive(tabs):
            continue
        for b in bans:
            yield (f"G2|m={m}|{','.join(keys)}|{b}", tabs, 3, 3, [0, 1, 2], banmap[b])


# ------------------------------------------------------------------ G3: multiplicities <= 3, window 2, weighted pair bounds + parity atoms
def g3_masks(parity=True, weights=((1, 1), (1, 2), (2, 1))):
    masks = {}
    par_opts = [None] + ([("a", 0), ("a", 1), ("b", 0), ("b", 1)] if parity else [])
    for cap in (0, 1, 2, 3):
        if cap == 0:
            masks.setdefault(table_from_pred(lambda w: w[0] == 0, 2, 4), "X"); continue
        for (a, b) in weights:
            for k in range(1, 3 * (a + b) + 1):
                for par in par_opts:
                    def pred(w):
                        if w[0] > cap: return False
                        v = a * w[0] + b * w[1]
                        if v > k: return False
                        if par and v == k:
                            x = w[0] if par[0] == "a" else w[1]
                            if x % 2 != par[1]: return False
                        return True
                    key = f"c{cap}:{a}f+{b}g<={k}" + (f":top=>{'f' if par[0]=='a' else 'g'}%2={par[1]}" if par else "")
                    masks.setdefault(table_from_pred(pred, 2, 4), key)
    return masks


def g3(m, parity=True, weights=((1, 1), (1, 2), (2, 1)), bans=("none", "f1=0", "f1<=1", "f1<=2")):
    masks = g3_masks(parity, weights)
    items = sorted(masks.items(), key=lambda kv: kv[1])
    banmap = {"none": frozenset(), "f1=0": frozenset({(1, 1), (1, 2), (1, 3)}), "f1<=1": frozenset({(1, 2), (1, 3)}),
              "f1<=2": frozenset({(1, 3)})}
    for choice in itertools.product(items, repeat=m):
        keys = [k for _, k in choice]
        allowed = [r for r in range(m) if keys[r] != "X"]
        if not allowed:
            continue
        g = m
        for r in allowed:
            g = math.gcd(g, r)
        if g > 1:
            continue
        tabs = [t for t, _ in choice]
        if not primitive(tabs):
            continue
        for b in bans:
            yield (f"G3|m={m}|{' ; '.join(keys)}|{b}", tabs, 2, 4, [0, 1, 2, 3], banmap[b])


# ------------------------------------------------------------------ G4: two-coloured distinct parts, forbidden colour patterns at distance 1,2
def g4(m, bans=("none", "no1a", "no1")):
    # letters 0 = nothing, 1 = a, 2 = b, 3 = both a and b (if allowed)
    has = {0: (), 1: ("a",), 2: ("b",), 3: ("a", "b")}
    pairs = [("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")]
    subsets = [frozenset(c) for k in range(5) for c in itertools.combinations(pairs, k)]
    opts = []
    for both in (0, 1):
        for F1 in subsets:
            for F2 in subsets:
                def pred(w):
                    if w[0] == 3 and not both: return False
                    for x in has[w[0]]:
                        for y in has[w[1]]:
                            if (x, y) in F1: return False
                        for y in has[w[2]]:
                            if (x, y) in F2: return False
                    return True
                key = ("AB" if both else "ab") + ":d1{" + ",".join(x + y for x, y in sorted(F1)) + "}d2{" + ",".join(x + y for x, y in sorted(F2)) + "}"
                opts.append((table_from_pred(pred, 3, 4), key, both, F1, F2))
    banmap = {"none": frozenset(), "no1a": frozenset({(1, 1), (1, 3)}), "no1": frozenset({(1, 1), (1, 2), (1, 3)})}
    sw = {"a": "b", "b": "a"}
    def swapkey(o):
        return ("AB" if o[2] else "ab") + ":d1{" + ",".join(sorted(sw[x] + sw[y] for x, y in o[3])) + "}d2{" + ",".join(sorted(sw[x] + sw[y] for x, y in o[4])) + "}"
    for choice in itertools.product(opts, repeat=m):
        keys = [o[1] for o in choice]
        if all(not o[3] and not o[4] for o in choice):
            continue
        tabs = [o[0] for o in choice]
        if not primitive(tabs):
            continue
        for b in bans:
            if b != "no1a":
                sk = [swapkey(o) for o in choice]
                if sk < keys:
                    continue        # colour swap duplicate
            yield (f"G4|m={m}|{' ; '.join(keys)}|{b}", tabs, 3, 4, [0, 1, 1, 2], banmap[b])


GRIDS = {"g1": g1, "g2": g2, "g3": g3, "g4": g4}


def spec(tabs, w, A, wts, ban):
    return [w, A, list(wts), list(tabs), sorted(map(list, ban))]


def small_exponents(c, bound=4):
    a = series.euler_exponents(c)
    return a is not None and all(x is not None and abs(x) <= bound for x in a)


def run(label, gen, limit_s=560):
    t0 = time.time()
    seqs = {}            # tuple -> [names]
    specs = {}           # tuple -> [rule specs], parallel to names
    rules = {}
    n = 0
    stopped = False
    with budget("S1-partitions", f"grid {label}") as b:
        for name, tabs, w, A, wts, ban in gen:
            n += 1
            c = tuple(count(tabs, w, A, wts, N1, ban=ban))
            lst = seqs.get(c)
            if lst is None:
                seqs[c] = [name]
                rules[name] = (tabs, w, A, wts, ban)
                specs[c] = [spec(tabs, w, A, wts, ban)]
            elif len(lst) < 6:
                lst.append(name)
                specs[c].append(spec(tabs, w, A, wts, ban))
            if n % 5000 == 0 and time.time() - t0 > limit_s:
                stopped = True
                break
        products, killed = [], []
        for c, names in seqs.items():
            if c[0] != 1 or max(c) < 6:
                continue
            lc = list(c)
            pp30 = series.periodic_product(lc, min_repeats=2.0)
            if not pp30 and not small_exponents(lc):
                continue
            tabs, w, A, wts, ban = rules[names[0]]
            big = count(tabs, w, A, wts, N2, ban=ban, B=128)
            pp = series.periodic_product(big)
            if pp:
                products.append({"names": names, "specs": specs[c], "modulus": pp["modulus"], "exponents": pp["exponents"],
                                 "check_terms": pp["check_terms"], "terms": big[:61],
                                 "seen_at_30": bool(pp30 and pp30["modulus"] == pp["modulus"])})
            elif pp30:
                P = pp30["modulus"]
                pred = series.product_from_exponents([pp30["exponents"][i % P] for i in range(N2)], N2)
                bad = next(n for n in range(N2 + 1) if pred[n] != big[n])
                killed.append({"names": names, "specs": specs[c], "modulus": P, "exponents": pp30["exponents"], "fails_at": bad,
                               "count": big[bad], "product": pred[bad], "terms": big[:61]})
        clusters = [{"names": v, "terms": list(k)} for k, v in seqs.items() if len(v) > 1 and max(k) >= 6 and len(set(k[2:])) >= 5]
        b["raw_hypotheses"] = n
    res = {"grid": label, "rule_sets": n, "distinct_sequences": len(seqs), "stopped_by_time": stopped,
           "products": products, "killed": killed, "n_clusters": len(clusters), "wall_s": round(time.time() - t0, 1)}
    (OUT / f"{label}.json").write_text(json.dumps(res))
    with open(SCR / f"seqs_{label}.jsonl", "w") as f:
        for k, v in seqs.items():
            f.write(json.dumps({"n": v, "t": list(k), "s": specs[k]}) + "\n")
    print(label, "rule sets", n, "distinct", len(seqs), "products", len(products), "killed", len(killed), "clusters", len(clusters),
          "stopped" if stopped else "", f"{time.time()-t0:.0f}s", flush=True)
    return res


if __name__ == "__main__":
    g = sys.argv[1]
    args = [int(x) for x in sys.argv[2:]]
    if g == "g1":
        run(f"g1_m{args[0]}_w{args[1]}", g1(args[0], args[1]))
    elif g == "g2b":
        import grid as G
        G.ADJ = (0, 1, 2, 3)
        globals()["ADJ"] = (0, 1, 2, 3)
        print("unique masks", len(g2_masks()), flush=True)
        run(f"g2b_m{args[0]}", g2(args[0], bans=("none", "f1=0", "f1<=1") if args[0] < 3 else ("none",)))
    elif g == "g2":
        run(f"g2_m{args[0]}", g2(args[0]) if args[0] < 3 else g2(args[0], bans=("none",)))
    elif g == "g3":
        if args[0] <= 2:
            run(f"g3_m{args[0]}", g3(args[0]))
        else:
            run(f"g3_m{args[0]}", g3(args[0], parity=False, weights=((1, 1),), bans=("none", "f1<=1")))
    elif g == "g4":
        run(f"g4_m{args[0]}", g4(args[0]))
