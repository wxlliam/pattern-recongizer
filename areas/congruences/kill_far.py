"""Kill stage, far range.

  kill_far.py resid NAME N      residues of a(n) mod prime powers, n0..N  -> data/far_resid_NAME.json
  kill_far.py super NAME PMAX   a(p), a(p-1), a(2p), a(2p-1), partial sums, mod p^5, primes <= PMAX
                                -> data/far_super_NAME.json
Exact big-integer stepping of the verified recurrence (extend.py); every step checks exact divisibility.
"""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1])); sys.path.insert(0, str(HERE))
from hunter import budget
from hunter.detect import congr
import extend, zoo

MODS = [64, 81, 125, 49, 121, 169, 17, 19, 23, 29, 31]
BIG = 1
for m in MODS: BIG *= m

def resid(name, N):
    Z = zoo.build()
    seen = {m: set() for m in MODS}
    first = {m: {} for m in MODS}
    odd, v2 = [], []
    small = []
    for n, a in extend.stepper(name, N, Z):
        r = a % BIG
        small.append(r)
    return small

def main_resid(name, N):
    t = time.time()
    small = resid(name, N)
    out = {"name": name, "N": N}
    n0 = 4
    for m in [2, 4, 8, 16, 32, 64, 3, 9, 27, 81, 5, 25, 125, 7, 49, 11, 121, 13, 169, 17, 19, 23, 29, 31]:
        last_new, seen = 0, set()
        for n in range(n0, N + 1):
            r = small[n] % m
            if r not in seen:
                seen.add(r); last_new = n
        out[str(m)] = {"missing": sorted(set(range(m)) - seen) if len(seen) * 2 >= m else None,
                       "seen": sorted(seen) if len(seen) * 2 < m else None, "n_seen": len(seen), "last_new_at": last_new}
    out["mod64"] = None
    (HERE / "data" / f"far_resid_{name}.json").write_text(json.dumps(out))
    (HERE / "data" / f"far_small_{name}.json").write_text(json.dumps({"BIG": BIG, "res": small}))
    print(name, N, round(time.time() - t, 1), "s")
    for m in (8, 16, 32, 64, 9, 27, 25, 49, 19):
        d = out[str(m)]
        print("  m=%d seen %d last new residue at n=%d %s" % (m, d["n_seen"], d["last_new_at"],
              ("missing " + str(d["missing"])[:120]) if d["missing"] is not None else ("only " + str(d["seen"])[:120])))

def main_super(name, PMAX):
    Z = zoo.build()
    t = time.time()
    A = extend.exact_terms(name, 2 * PMAX, Z)
    P = [p for p in congr.primes_upto(PMAX) if p >= 5]
    out = {"name": name, "PMAX": PMAX, "a1": A[1], "a2": A[2], "rows": {}}
    for p in P:
        M = p ** 5
        row = {"a(p)": A[p] % M, "a(p-1)": A[p - 1] % M, "a(2p)": A[2 * p] % M, "a(2p-1)": A[2 * p - 1] % M}
        if p <= PMAX // 2 or True:
            for m in (1, -1):
                s, w = 0, 1
                for k in range(p):
                    s += A[k] * w; w *= m
                row[f"psum{m}"] = s % M
        out["rows"][p] = row
    (HERE / "data" / f"far_super_{name}.json").write_text(json.dumps(out))
    print(name, PMAX, len(P), "primes", round(time.time() - t, 1), "s")

if __name__ == "__main__":
    mode, name, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    with budget("S5-congruences", f"kill_far {mode} {name} {n}") as b:
        (main_resid if mode == "resid" else main_super)(name, n)
