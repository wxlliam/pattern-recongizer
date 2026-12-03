"""Write the S3-patterns ledger shard, proofs, check scripts and sequences.jsonl.  Run once from the repo root."""
import sys, json, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
from hunter import Ledger, budget
from hunter.detect import match
from hunter import explain
from hunter.prior_art import oeis
import candidates as CD
if len(sys.argv) > 2:
    import importlib; CD2 = importlib.import_module(sys.argv[2]); CD.C = CD.C + CD2.C
D = HERE / "data"

def load_all():
    seqs = {}
    for f in list(D.glob("raw_*.txt")) + list(D.glob("ext_*.txt")) + list((D / "deep").glob("d*.txt")):
        for line in f.read_text().splitlines():
            if ": " not in line: continue
            name, t = line.split(": ")
            v = [int(x) for x in t.split(",")]
            if len(v) > len(seqs.get(name, [])): seqs[name] = v
    return seqs
def norm_key(name):
    from analyze import parse_pat, norm, fmt
    t, p, f = name.split("|")
    return (t, tuple(sorted(fmt((norm(parse_pat(x)[0]), parse_pat(x)[1])) for x in p.split(","))), f)
def align(ours, an):
    o = oeis.terms(an)
    for st in range(0, 6):
        for i in range(0, 4):
            a, b = ours[i:], o[st:]
            k = min(len(a), len(b))
            if k >= 6 and a[:k] == b[:k]: return i, st, o
    raise SystemExit(f"no alignment with {an}")

CHECK = '''"""Check for {cid} ({status}).
{statement}
Run from the repo root:  .venv/bin/python areas/patterns/check_{cid}.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = {jobs!r}
d = run(jobs)
for k in {shown!r}: show(k, d[k])
ok = True
{body}
verdict(ok, {msg!r})
'''

def main():
    led = Ledger("S3-patterns")
    skip = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if len(led.all()) != skip:
        raise SystemExit(f"shard has {len(led.all())} entries, expected {skip}; refusing to append")
    seqs = load_all()
    bykey = {norm_key(k): k for k in seqs}
    def get(name):
        if name in seqs: return seqs[name]
        return seqs[bykey[norm_key(name)]]
    qlog = [json.loads(l) for l in (ROOT / "ledger" / "queries.jsonl").read_text().splitlines() if '"S3-' in l]
    summary = []
    with budget("S3-patterns", "census of pattern classes: record candidates") as b:
        import os; b["raw_hypotheses"] = int(os.environ.get("S3_RAW", 4274 + 844 + 1020 * 30))  # set S3_RAW for later batches so the main census is not counted again
        for c in CD.C[skip:]:
            qids = []
            bits = 0.0
            for name, start in c.get("seqs", []):
                s = get(name)
                r = oeis.lookup_local(s[:14], candidate="S3-" + c["tag"], note=name)
                qids.append(r["qid"])
                bits = max(bits, match.surplus_bits(s[start - 1:], c.get("fitted", 0), c["hyp"]))
                try: etags = explain.auto_explain(s)
                except Exception as ex: etags = [f"auto_explain failed: {ex}"]
                c["notes"] = (c.get("notes", "") + f" auto_explain({name}): {', '.join(map(str, etags)) or 'no generic reason'}.").strip()
            for q in qlog:
                if q.get("candidate") in c.get("tags", []) and q.get("service") in ("arxiv", "oeis-web"):
                    qids.append(q["qid"])
            nd = c["nd"]
            if qids and c["status"] != "killed": nd += " Query ids: " + ", ".join(qids[:14]) + "."
            fields = dict(area="pattern avoidance (permutation subsets, inversion/ascent sequences, set partitions)", kind=c["kind"],
                          statement=c["statement"], formal=c["formal"], source=c["source"], discovery_range=c["discovery_range"],
                          truth=c.get("truth", "Tested to N"), truth_detail=c["truth_detail"], novelty=c["novelty"], novelty_detail=nd,
                          status=c["status"], drop_reason=c.get("drop", ""), surplus_bits=round(bits, 1), hypotheses_tried=c["hyp"],
                          searches=qids, script="", notes=c.get("notes", ""))
            cand = led.add(**fields)
            cid = cand.id
            upd = {}
            if c.get("proof"):
                (HERE / "proofs" / f"{cid}.md").write_text(CD.PROOFS[c["proof"]])
                upd["truth_detail"] = c["truth_detail"].replace("<id>", cid)
            if c.get("jobs"):
                body, shown = [], []
                for chk in c["checks"]:
                    if chk[0] == "eq":
                        _, a, bb, sh, st = chk
                        body.append(f"ok &= same(d[{a!r}], d[{bb!r}], {sh}, {st})")
                        shown += [a, bb]
                    elif chk[0] == "ref":
                        _, a, an, _ = chk
                        i, st, o = align(get(a), an)
                        body.append(f"REF = {o[:40]!r}  # OEIS {an}, snapshot terms")
                        body.append(f"ok &= all(x == y for x, y in zip(d[{a!r}][{i}:], REF[{st}:])) and len(d[{a!r}]) > {i + 5}")
                        shown.append(a)
                    elif chk[0] == "brute":
                        _, a, pats, nmax = chk
                        body.append(f"from checklib import brute_cayley\nB = brute_cayley({nmax}, {pats!r}); show('independent brute force n<={nmax}', B)\nok &= B == d[{a!r}][:{nmax}]")
                    elif chk[0] == "pow23":
                        a = chk[1]
                        body.append(f"ok &= all(d[{a!r}][n - 1] == 2 ** (n - 2) + 3 ** (n - 2) for n in range(2, len(d[{a!r}]) + 1))")
                        shown.append(a)
                shown = list(dict.fromkeys(shown))
                (HERE / f"check_{cid}.py").write_text(CHECK.format(cid=cid, status=c["status"], statement=c["statement"], jobs=c["jobs"],
                                                                    shown=shown, body="\n".join(body), msg=c["formal"][-220:]))
                upd["script"] = f".venv/bin/python areas/patterns/check_{cid}.py"
            if upd: led.update(cid, **upd)
            summary.append((cid, c["tag"], c["status"], fields["truth"], fields["novelty"], round(bits, 1)))
            print(cid, c["tag"], c["status"], round(bits, 1))
    json.dump(summary, open(D / f"ledger_summary_{skip}.json", "w"))

if __name__ == "__main__":
    main()
