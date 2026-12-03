"""Run the covering-design search over a parameter list, verify with check.py, write results.jsonl.

usage: python areas/coverings/run.py [--budget SECONDS_TOTAL] [--per T1] [--workers 2] [--list auto|v,k,t;v,k,t...] [--seed N]
Labels: "Improves table entry" / "Matches table entry" / "Falls short" (table = La Jolla release in table.json).
Instances are tried at b = best known; on success b-1 is attempted (improvement hunt);
on failure b+1, b+2, ... are tried so that a size is still recorded.
"""
import argparse, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from scope import schoenheim, load  # noqa: E402

BIN = HERE / "search"
PY = sys.executable


def run_one(v, k, t, b, seed, secs, out):
    r = subprocess.run([str(BIN), str(v), str(k), str(t), str(b), str(seed), str(secs), str(out)], capture_output=True)
    return r.returncode == 0


def verified(v, k, t, path):
    r = subprocess.run([PY, str(HERE / "check.py"), str(v), str(k), str(t), str(path)], capture_output=True, text=True)
    return r.returncode == 0, r.stdout.strip()


def work(args):
    (v, k, t, best, lb_tab, seed, per) = args
    t0 = time.time()
    DD = HERE / "designs"; DD.mkdir(exist_ok=True)
    final = DD / f"C_{v}_{k}_{t}.txt"
    tmp = DD / f".tmp_{v}_{k}_{t}.txt"
    got = None
    b = best
    while b <= best + max(3, best // 10) and got is None:
        if run_one(v, k, t, b, seed, per if b == best else per / 2, tmp):
            ok, msg = verified(v, k, t, tmp)
            if ok:
                got = b; tmp.replace(final)
        b += 1
    if got is not None and got <= best:  # hunt for an improvement
        b = got - 1
        while b >= max(1, lb_tab):
            if run_one(v, k, t, b, seed + 1, per, tmp):
                ok, msg = verified(v, k, t, tmp)
                if ok:
                    got = b; tmp.replace(final)
                    b -= 1
                    continue
            break
    if tmp.exists(): tmp.unlink()
    label = "Falls short" if got is None or got > best else ("Matches table entry" if got == best else "Improves table entry")
    row = {"v": v, "k": k, "t": t, "size_found": got, "lower_bound_schoenheim": schoenheim(v, k, t),
           "table_lower_bound": lb_tab, "table_best_known": best, "label": label, "seed": seed,
           "seconds": round(time.time() - t0, 1), "design": str(final.relative_to(HERE.parent.parent)) if got else None,
           "table_consulted": True}
    if label == "Improves table entry":
        ok, msg = verified(v, k, t, final)
        row["recheck"] = msg
    return row


def pick(T, n):
    c = []
    for (v, k, t), e in T.items():
        if v <= 32 and k <= 16 and 3 <= t <= 8 and t < k < v and e["size"] > e["low_bd"] and comb(v, t) <= 60000 and e["size"] <= 150:
            c.append((comb(v, t) * e["size"] * comb(k, t), (v, k, t)))
    c.sort()
    step = max(1, len(c) // n)
    return [p for _, p in c[::step]][:n]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=float, default=20)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--list", default="auto")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=str(HERE / "results.jsonl"))
    a = ap.parse_args()
    T = load()
    plist = pick(T, a.n) if a.list == "auto" else [tuple(map(int, s.split(","))) for s in a.list.split(";")]
    jobs = [(v, k, t, T[(v, k, t)]["size"], T[(v, k, t)]["low_bd"], a.seed, a.per) for v, k, t in plist]
    with ThreadPoolExecutor(a.workers) as ex, open(a.out, "w") as f:
        for row in ex.map(work, jobs):
            f.write(json.dumps(row) + "\n"); f.flush()
            print(row["v"], row["k"], row["t"], row["size_found"], "bk", row["table_best_known"], row["label"], row["seconds"], flush=True)
