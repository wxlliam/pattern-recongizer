"""G7: complete census of 'gap matrices'.  Partitions l_1 <= l_2 <= ... (parts may repeat when the gap is 0) with
       l_1 >= s   and   l_{j+1} - l_j >= D[l_j mod m][l_{j+1} mod m]   for consecutive parts.
D[r][r] = 0 means parts == r (mod m) may repeat without limit.  Exact DP, big-integer polynomials."""
import sys, json, itertools, os, time
from pathlib import Path
from core import ROOT
from hunter import budget
from hunter.detect import series


def count_gap(D, m, N, s=1, B=64):
    mask = (1 << (B * (N + 1))) - 1
    pre = [[0] * (N + 1) for _ in range(m)]
    total = 1
    for u in range(1, N + 1):
        r2 = u % m
        base = (1 << (B * u)) if u >= s else 0
        acc = 0
        for r in range(m):
            x = min(u - 1, u - D[r][r2])
            if x >= 1:
                acc += pre[r][x]
        if acc:
            base += (acc << (B * u)) & mask
        if D[r2][r2] == 0 and base:
            cur = tot = base
            while cur:
                cur = (cur << (B * u)) & mask
                tot += cur
            base = tot
        for r in range(m):
            pre[r][u] = pre[r][u - 1] + (base if r == r2 else 0)
        total += base
    one = (1 << B) - 1
    return [(total >> (B * n)) & one for n in range(N + 1)]


def brute_gap(D, m, N, s=1):
    out = []
    def gen(n, minpart):
        if n == 0:
            yield []
            return
        for q in range(minpart, n + 1):
            for rest in gen(n - q, q):
                yield [q] + rest
    for n in range(N + 1):
        c = 0
        for lam in gen(n, s):
            if all(lam[j + 1] - lam[j] >= D[lam[j] % m][lam[j + 1] % m] for j in range(len(lam) - 1)):
                c += 1
        out.append(c)
    return out


def grid(m, nopt):
    cells = [(r, r2) for r in range(m) for r2 in range(m)]
    opts = []
    for (r, r2) in cells:
        d0 = (r2 - r) % m
        opts.append([d0 + m * k for k in range(nopt)])
    for choice in itertools.product(*opts):
        D = [[0] * m for _ in range(m)]
        for (r, r2), d in zip(cells, choice):
            D[r][r2] = d
        for s in (1, 2, 3):
            yield (f"G7|m={m}|D={D}|s={s}", D, m, s)


if __name__ == "__main__":
    if sys.argv[1] == "test":
        import random
        random.seed(2)
        for _ in range(60):
            m = random.choice([1, 2, 3, 4])
            D = [[(r2 - r) % m + m * random.randint(0, 2) for r2 in range(m)] for r in range(m)]
            s = random.choice([1, 2, 3])
            assert count_gap(D, m, 18, s) == brute_gap(D, m, 18, s), (D, m, s)
        print("g7 DP agrees with brute force on 60 random gap matrices up to n=18")
        sys.exit()
    m, nopt = int(sys.argv[1]), int(sys.argv[2])
    label = f"g7_m{m}_o{nopt}"
    OUT = Path(__file__).resolve().parent / "out"
    SCR = Path(os.environ.get("S1_SCRATCH", str(OUT)))
    t0 = time.time(); seqs = {}; rules = {}; n = 0
    with budget("S1-partitions", f"grid {label}") as b:
        for name, D, m_, s in grid(m, nopt):
            n += 1
            c = tuple(count_gap(D, m_, 30, s))
            if c in seqs:
                if len(seqs[c]) < 6: seqs[c].append(name)
            else:
                seqs[c] = [name]; rules[name] = (D, m_, s)
        products, killed = [], []
        for c, names in seqs.items():
            lc = list(c)
            if max(c) < 6: continue
            pp30 = series.periodic_product(lc, min_repeats=2.0)
            a = series.euler_exponents(lc)
            if not pp30 and not all(abs(x) <= 4 for x in a):
                continue
            D, m_, s = rules[names[0]]
            big = count_gap(D, m_, 100, s, B=128)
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
