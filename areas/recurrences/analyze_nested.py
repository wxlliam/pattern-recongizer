"""Classify the nested-recurrence grid output: dedupe, slow/eventually-periodic-difference, OEIS lookup."""
import sys, json, time, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis
HERE = Path(__file__).parent
rows = []
for line in open(HERE / "data/nested_out.txt"):
    tag, death, mind, maxd, terms, p2, p3, freq, tail = line.rstrip("\n").split(";")
    rows.append(dict(tag=tag, death=int(death), mind=int(mind), maxd=int(maxd),
                     terms=[int(x) for x in terms.split(",") if x],
                     p2=[int(x) for x in p2.split(",") if x], p3=[int(x) for x in p3.split(",") if x],
                     freq=[tuple(map(int, x.split(":"))) for x in freq.split(",") if x],
                     tail=[int(x) for x in tail.split(",")]))
print("rows", len(rows))
surv = [r for r in rows if r["death"] == 0]
dead = [r for r in rows if r["death"]]
print("survive to 1e6:", len(surv), "die:", len(dead))
# death histogram
late = sorted([r for r in dead if r["death"] > 1000], key=lambda r: -r["death"])
print("late deaths (>1000):", len(late))
seen = set()
for r in late[:60]:
    key = (r["death"], tuple(r["terms"][:150][-40:]))
    if key in seen: continue
    seen.add(key)
    print("  ", r["tag"], r["death"], r["mind"], r["maxd"])
# distinct survivors: key on terms 1..150 after stripping nothing
groups = collections.defaultdict(list)
for r in surv:
    groups[(tuple(r["terms"]), tuple(r["tail"]))].append(r["tag"])
print("distinct surviving sequences:", len(groups))
def diff_period(t):
    d = [t[i+1]-t[i] for i in range(len(t)-1)]
    for per in range(1, 41):
        for start in range(0, 60):
            if all(d[i] == d[i+per] for i in range(start, len(d)-per)) and len(d)-start >= 3*per:
                return per, start
    return None
out = []
t0 = time.time()
for (terms, tail), tags in groups.items():
    r = next(x for x in surv if x["tag"] == tags[0])
    per = diff_period(list(terms))
    rec = dict(tags=tags, n_tags=len(tags), terms=list(terms), tail=list(tail), mind=r["mind"], maxd=r["maxd"],
               p2=r["p2"], p3=r["p3"], freq=r["freq"], diff_period=per)
    if per is None:
        look = oeis.lookup_local(list(terms[:40]), candidate="S4-grid", note=tags[0])
        rec["oeis"] = [(a, n[:100], v) for a, n, v in look["hits"][:5]]; rec["qid"] = look["qid"]
    out.append(rec)
print("lookup time", time.time() - t0)
json.dump(out, open(HERE / "data/nested_classified.json", "w"))
n_per = sum(1 for r in out if r["diff_period"]); print("eventually periodic differences:", n_per)
rest = [r for r in out if not r["diff_period"]]
slow = [r for r in rest if r["mind"] >= 0 and r["maxd"] <= 1]
mono = [r for r in rest if r["mind"] >= 0 and r["maxd"] > 1]
wild = [r for r in rest if r["mind"] < 0]
print("non-periodic:", len(rest), "slow:", len(slow), "monotone non-slow:", len(mono), "non-monotone:", len(wild))
for name, L in (("slow", slow), ("mono", mono), ("wild", wild)):
    k = sum(1 for r in L if r["oeis"]); print(name, "with OEIS hit:", k, "without:", len(L) - k)
