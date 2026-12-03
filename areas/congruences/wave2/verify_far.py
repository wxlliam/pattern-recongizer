"""Evaluate every wave-2 law on the far data (n <= 20000) and on point evaluations at long repdigits.

    .venv/bin/python areas/congruences/wave2/verify_far.py        # needs far.py run first; writes data/far_results.json
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import zoo2, far
from analyze import valuations, digits, vp_int

N = far.NFAR
ns = np.arange(N + 1)
def bitstat(f): return np.array([f(bin(n)[2:]) for n in range(N + 1)], dtype=np.int64)
s2 = bitstat(lambda b: b.count("1"))
e11 = bitstat(lambda b: sum(1 for i in range(len(b) - 1) if b[i:i + 2] == "11"))
e10 = bitstat(lambda b: sum(1 for i in range(len(b) - 1) if b[i:i + 2] == "10"))
e01 = bitstat(lambda b: sum(1 for i in range(len(b) - 1) if b[i:i + 2] == "01"))
odd = ns & 1
v2n1 = np.array([vp_int(n + 1, 2) for n in range(N + 1)])
s2m1 = np.concatenate([[0], s2[:-1]])            # s2(n-1) for n >= 1
s2p1 = np.concatenate([s2[1:], [bin(N + 1).count("1")]])

LAWS2 = {  # name -> (variant, predicted valuation array, description)
    "B[2,0,0,0,2;1]": (0, e11, "e11(n)"), "B[2,0,0,0,2;-3]": (0, e11, "e11(n)"), "B[1,0,0,0,2;-1]": (0, e11, "e11(n)"),
    "B[1,0,0,0,2;3]": (0, e11, "e11(n)"), "B[0,2,0,0,2;1]": (0, e10, "e10(n)"), "B[0,2,0,0,2;-3]": (0, e10, "e10(n)"),
    "B[0,0,0,0,2;1]": (0, s2 - odd, "s2(n)-[n odd]"), "B[0,0,0,0,4;1]": (0, s2 - odd, "s2(n)-[n odd]"),
    "B[0,0,0,0,4;-3]": (0, s2 - odd, "s2(n)-[n odd]"), "B[2,0,0,0,0;-3]": (0, s2, "s2(n)"), "B[4,0,0,0,0;-3]": (0, s2, "s2(n)"),
    "B[1,0,0,1,2;1]": (0, 1 + e01, "1+e01(n)"), "B[0,0,1,1,2;-1]": (0, -1 + 2 * s2 - e01, "-1+2s2(n)-e01(n)"),
    "B[2,2,0,0,0;1]": (2, 3 * v2n1 - odd, "3 v2(n+1) - [n odd] (alternating partial sums)"),
    "B[1,1,0,0,0;1]": (2, v2n1, "v2(n+1) (alternating partial sums)"),
    "T1^2": (0, s2m1, "s2(n-1)"), "T1^4": (0, s2m1, "s2(n-1)"), "T1^6": (0, s2m1, "s2(n-1)"), "T1^8": (0, s2m1, "s2(n-1)"),
    "T7^2": (0, s2p1 - 1, "s2(n+1)-1"), "T7^4": (0, s2p1 - 1, "s2(n+1)-1"), "T7^6": (0, s2p1 - 1, "s2(n+1)-1"),
    "T7^8": (0, s2p1 - 1, "s2(n+1)-1"), "T6^2": (0, s2, "s2(n)"), "T6^4": (0, s2, "s2(n)"),
    "T4^1": (0, v2n1, "v2(n+1)"), "T4^2": (0, v2n1, "v2(n+1)"), "T4^3": (0, v2n1, "v2(n+1)"), "T0^6": (0, s2, "s2(n)"),
}
out = {"val2": {}, "res2": {}, "digit": {}, "points": {}}
R2 = far.load2()
for nm, (var, pred, desc) in LAWS2.items():
    i = far.SEL2.index(nm)
    v = valuations(R2[i, var][None, :], 2)[0]
    known = v >= 0
    bad = (v != pred) & known
    bad[0] = False
    out["val2"][nm] = {"variant": zoo2.VARIANTS[var], "law": desc, "tested_to": N, "unknown": int((~known[1:]).sum()),
                       "failures": int(bad.sum()), "first_bad": int(np.argmax(bad)) if bad.any() else None,
                       "max_valuation": int(v.max())}
for nm, var in (("B[2,0,2,0,0;1]", 0), ("B[2,0,2,0,0;-3]", 0), ("B[0,0,1,2,1;-1]", 3)):
    i = far.SEL2.index(nm)
    r = (R2[i, var] % np.uint64(16)).astype(np.int64)
    bad = r != (1 + 4 * s2) % 16
    r32 = (R2[i, var] % np.uint64(32)).astype(np.int64)
    bad32 = r32 != np.array([pow(5, int(s), 32) for s in s2])
    out["res2"][nm] = {"variant": zoo2.VARIANTS[var], "law": "a(n) == 1 + 4 s2(n) (mod 16)", "tested_to": N, "failures": int(bad.sum()),
                       "first_fail_mod32_of_5^s2": int(np.argmax(bad32)) if bad32.any() else None}
R = far.load357()
cen = json.loads((zoo2.DATA / "census.json").read_text())["digit"]
for h in cen:
    base, var = h["name"].split("/")
    if base not in far.SEL357:
        continue
    p = h["p"]; i = far.SEL357.index(base); vi = zoo2.VARIANTS.index(var)
    v = valuations(R[p][i, vi][None, :], p)[0]
    dv = [int(x) for x in v[:p]]
    pred = np.array([sum(dv[d] for d in digits(n, p)) for n in range(N + 1)])
    known = v >= 0
    bad = (v != pred) & known
    fb = int(np.argmax(bad)) if bad.any() else None
    out["digit"][f"{p}|{h['name']}"] = {"digit_valuations": dv, "tested_to": N, "failures": int(bad.sum()), "first_bad": fb,
                                        "first_bad_digits": None if fb is None else "".join(map(str, digits(fb, p)[::-1])),
                                        "v_at_bad": None if fb is None else int(v[fb]), "pred_at_bad": None if fb is None else int(pred[fb]),
                                        "all_bad": [int(x) for x in np.nonzero(bad)[0][:12]], "unknown": int((~known).sum()), "desc": h["desc"]}
# ---- point evaluations at long repdigits (base variant only)
pts = sorted({d * (p ** L - 1) // (p - 1) + lead * p ** L for p in (3, 5, 7) for d in range(1, p) for L in range(2, 14) for lead in (0, 1)
              if 20000 < d * (p ** L - 1) // (p - 1) + lead * p ** L <= 1_000_000})
names = [n for n in far.SEL357 if not n.startswith("T")]
sp = far.sel_specs(names)
(zoo2.DATA / "pts.spec").write_text("\n".join(s for _, _, s in sp) + "\n")
(zoo2.DATA / "pts.n").write_text(" ".join(map(str, pts)) + "\n")
from hunter import budget
with budget("S5-congruences", f"wave2 kill stage: point evaluations at {len(pts)} repdigit-type n up to 10^6, {len(names)} sequences, p=3,5,7"):
    txt = subprocess.check_output([str(zoo2.DATA / "seqgen"), str(zoo2.DATA / "pts.spec"), str(max(pts)), "-", "14", str(zoo2.DATA / "pts.n")]).decode()
val = {}
for line in txt.splitlines():
    p, s, n, r = map(int, line.split())
    val[(p, names[s], n)] = vp_int(r, p) if r else -1
for key, rec in out["digit"].items():
    p, nm = key.split("|"); p = int(p); base, var = nm.split("/")
    if var != "base" or base.startswith("T"):
        continue
    dv = rec["digit_valuations"]; bad = []; tested = []
    for n in pts:
        dg = digits(n, p)
        if not any(dv[d] for d in dg):
            continue
        pred = sum(dv[d] for d in dg); got = val[(p, base, n)]
        tested.append(n)
        if got != pred:
            bad.append((n, "".join(map(str, dg[::-1])), got, pred))
    out["points"][key] = {"n_tested": len(tested), "max_n": max(tested) if tested else None, "failures": bad}
(zoo2.DATA / "far_results.json").write_text(json.dumps(out, indent=1))
for k in ("val2", "res2"):
    for nm, r in out[k].items(): print(k, nm, r)
for nm, r in out["digit"].items(): print("digit", nm, {x: r[x] for x in ("digit_valuations", "failures", "first_bad", "first_bad_digits", "v_at_bad", "pred_at_bad", "all_bad")})
for nm, r in out["points"].items(): print("points", nm, r)
