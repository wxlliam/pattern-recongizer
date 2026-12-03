"""Scoping: load table, compute Schonheim bound, list small instances with a gap."""
import json, re, time
from math import comb, ceil
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def schoenheim(v, k, t):
    if t == 0: return 1
    if t == 1: return -(-v // k)
    return -(-v * schoenheim(v - 1, k - 1, t - 1) // k)

def load():
    d = json.load(open(ROOT / "cache/coverings/coverdata.json"))
    out = {}
    for key, e in d.items():
        m = re.fullmatch(r"C\((\d+),(\d+),(\d+)\)", key)
        v, k, t = map(int, m.groups())
        out[(v, k, t)] = e
    return out

if __name__ == "__main__":
    T = load()
    fetched = time.strftime("%Y-%m-%d", time.gmtime())
    rows = []
    for (v, k, t), e in sorted(T.items()):
        if v <= 32 and k <= 16 and t <= 8 and t < k < v:
            rows.append({"v": v, "k": k, "t": t, "best_known": e["size"], "table_lower_bound": e["low_bd"],
                         "schoenheim": schoenheim(v, k, t),
                         "last_improvement": (e.get("imps") or [[None, None, None, None]])[0][2:4],
                         "source_url": "https://zenodo.org/api/records/24119701/files/coverdata.json/content (La Jolla Covering Repository, frozen release 1.2.1, doi 10.5281/zenodo.24119701)",
                         "fetched": fetched})
    json.dump(rows, open(HERE / "table.json", "w"), indent=0)
    print(len(T), "entries total;", len(rows), "in range")
    c = [r for r in rows if r["best_known"] > r["schoenheim"] and comb(r["v"], r["t"]) <= 3_000_000 and r["best_known"] <= 300]
    print(len(c), "with gap>0 & tractable")
    c.sort(key=lambda r: -(r["best_known"] - r["schoenheim"]) / r["schoenheim"])
    for r in c[:60]:
        print(r["v"], r["k"], r["t"], "bk", r["best_known"], "lb_tab", r["table_lower_bound"], "sch", r["schoenheim"], comb(r["v"], r["t"]), r["last_improvement"])
