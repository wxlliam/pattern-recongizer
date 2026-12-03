"""G6: gap conditions that depend on the POSITION of the part (mod p) and on its residue (mod m).

from-smallest ("S"): parts l_1 <= l_2 <= ... ; l_1 >= s ; l_{j+1} - l_j >= g[j mod p][l_j mod m]   (j = 1,2,..)
from-largest  ("L"): parts u_1 >= u_2 >= ... ; smallest part >= s ; u_j - u_{j+1} >= g[j mod p][u_j mod m]
Exact DP with big-integer polynomials (base 2^B).
"""
import sys, json, itertools, os, time
from pathlib import Path
from core import ROOT
from hunter import budget
from hunter.detect import series


def count_pos(g, p, m, N, s=1, direction="S", B=64):
    mask = (1 << (B * (N + 1))) - 1
    # pre[t][r] = sum of F[t][v] over v processed so far with v mod m == r, kept as list indexed by v (prefix sums)
    F = [[0] * (N + 1) for _ in range(p)]
    pre = [[[0] * (N + 1) for _ in range(m)] for _ in range(p)]   # pre[t][r][x] = sum_{v<=x, v%m==r} F[t][v]
    total = 1
    for u in range(1, N + 1):
        base = [0] * p
        if u >= s:
            if direction == "S":
                base[1 % p] += 1 << (B * u)
            else:
                for t in range(p):
                    base[t] += 1 << (B * u)
        for t in range(p):
            if direction == "S":
                t2 = (t + 1) % p
                for r in range(m):
                    gap = max(g[t][r], 1)                      # strictly smaller v handled here; v == u below
                    x = u - gap
                    if x >= 1 and pre[t][r][x]:
                        base[t2] += (pre[t][r][x] << (B * u)) & mask
            else:
                t2 = (t - 1) % p
                gap = max(g[t2][u % m], 1)
                x = u - gap
                if x >= 1:
                    acc = 0
                    for r in range(m):
                        acc += pre[t][r][x]
                    if acc:
                        base[t2] += (acc << (B * u)) & mask
        # repeated copies of u (gap 0)
        tot = base[:]
        cur = base[:]
        while any(cur):
            nxt = [0] * p
            for t in range(p):
                if not cur[t]:
                    continue
                if direction == "S":
                    if g[t][u % m] == 0:
                        nxt[(t + 1) % p] += (cur[t] << (B * u)) & mask
                else:
                    t2 = (t - 1) % p
                    if g[t2][u % m] == 0:
                        nxt[t2] += (cur[t] << (B * u)) & mask
            for t in range(p):
                tot[t] += nxt[t]
            cur = nxt
        for t in range(p):
            F[t][u] = tot[t]
            for r in range(m):
                pre[t][r][u] = pre[t][r][u - 1] + (tot[t] if u % m == r else 0)
        if direction == "S":
            total += sum(tot)
        else:
            total += tot[1 % p]
    one = (1 << B) - 1
    return [(total >> (B * n)) & one for n in range(N + 1)]


def brute_pos(g, p, m, N, s=1, direction="S"):
    out = []
    def gen(n, maxpart):
        if n == 0:
            yield []
            return
        for q in range(min(n, maxpart), 0, -1):
            for rest in gen(n - q, q):
                yield [q] + rest
    for n in range(N + 1):
        c = 0
        for lam in gen(n, n):          # decreasing
            if lam and lam[-1] < s:
                continue
            ok = True
            if direction == "S":
                inc = lam[::-1]
                for j in range(1, len(inc)):
                    if inc[j] - inc[j - 1] < g[j % p][inc[j - 1] % m]:
                        ok = False; break
            else:
                for j in range(1, len(lam)):
                    if lam[j - 1] - lam[j] < g[j % p][lam[j - 1] % m]:
                        ok = False; break
            c += ok
        out.append(c)
    return out


def grid(p, m, gmax=3):
    for flat in itertools.product(range(gmax + 1), repeat=p * m):
        g = [list(flat[t * m:(t + 1) * m]) for t in range(p)]
        if p > 1 and all(g[t] == g[0] for t in range(p)):
            continue      # position-independent: ordinary difference conditions
        for s in (1, 2):
            for d in ("S", "L"):
                yield (f"G6|p={p}|m={m}|g={g}|s={s}|{d}", g, p, m, s, d)


if __name__ == "__main__":
    if sys.argv[1] == "test":
        import random
        random.seed(1)
        for _ in range(40):
            p, m = random.choice([(1, 1), (2, 1), (2, 2), (3, 1), (3, 2), (1, 2)])
            g = [[random.randint(0, 3) for _ in range(m)] for _ in range(p)]
            s = random.choice([1, 2]); d = random.choice("SL")
            a, b = count_pos(g, p, m, 16, s, d), brute_pos(g, p, m, 16, s, d)
            assert a == b, (g, p, m, s, d, a, b)
        print("g6 DP agrees with brute force on 40 random rules up to n=16")
        sys.exit()
    p, m = int(sys.argv[1]), int(sys.argv[2])
    label = f"g6_p{p}_m{m}"
    OUT = Path(__file__).resolve().parent / "out"
    SCR = Path(os.environ.get("S1_SCRATCH", str(OUT)))
    t0 = time.time(); seqs = {}; rules = {}; n = 0
    with budget("S1-partitions", f"grid {label}") as b:
        for name, g, p_, m_, s, d in grid(p, m):
            n += 1
            c = tuple(count_pos(g, p_, m_, 30, s, d))
            if c in seqs:
                if len(seqs[c]) < 6: seqs[c].append(name)
            else:
                seqs[c] = [name]; rules[name] = (g, p_, m_, s, d)
        products, killed = [], []
        for c, names in seqs.items():
            lc = list(c)
            if max(c) < 6: continue
            pp30 = series.periodic_product(lc, min_repeats=2.0)
            a = series.euler_exponents(lc)
            if not pp30 and not all(abs(x) <= 4 for x in a):
                continue
            g, p_, m_, s, d = rules[names[0]]
            big = count_pos(g, p_, m_, 100, s, d, B=128)
            pp = series.periodic_product(big)
            if pp:
                products.append({"names": names, "modulus": pp["modulus"], "exponents": pp["exponents"], "terms": big[:61],
                                 "check_terms": pp["check_terms"]})
            elif pp30:
                P = pp30["modulus"]
                pred = series.product_from_exponents([pp30["exponents"][i % P] for i in range(100)], 100)
                bad = next(k for k in range(101) if pred[k] != big[k])
                killed.append({"names": names, "modulus": P, "exponents": pp30["exponents"], "fails_at": bad,
                               "count": big[bad], "product": pred[bad], "terms": big[:61]})
        b["raw_hypotheses"] = n
    res = {"grid": label, "rule_sets": n, "distinct_sequences": len(seqs), "stopped_by_time": False,
           "products": products, "killed": killed, "wall_s": round(time.time() - t0, 1)}
    (OUT / f"{label}.json").write_text(json.dumps(res))
    with open(SCR / f"seqs_{label}.jsonl", "w") as f:
        for k, v in seqs.items():
            f.write(json.dumps({"n": v, "t": list(k)}) + "\n")
    print(label, "rule sets", n, "distinct", len(seqs), "products", len(products), "killed", len(killed), f"{time.time()-t0:.0f}s")
