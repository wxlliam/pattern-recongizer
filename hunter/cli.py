"""Command line: python -m hunter <command>

  fetch-oeis                 download the OEIS bulk snapshot (once)
  lookup 1,1,2,5,14,42       look terms up in the local snapshot
  search "words or terms"    cached, rate-limited OEIS web search
  hunt <area> [args...]      run areas/<area>/hunt.py
  ledger                     merge shards, print statistics
  yield                      strategies compared by survivors per CPU-hour
  validate                   check the "done when" conditions
  paper                      rebuild paper/paper.html
"""
from __future__ import annotations

import json
import re
import runpy
import sys
from pathlib import Path

from . import ledger as L
from .rank import rank

ROOT = Path(__file__).resolve().parent.parent


def cmd_ledger() -> None:
    cands = L.merge()
    print(json.dumps(L.stats(cands), indent=1))
    print("\nTop survivors:")
    for score, c in rank(cands)[:25]:
        print(f"  {score:5.1f}  {c.id}  [{c.truth} | {c.novelty}]  {c.statement[:110]}")


def yield_table() -> list[dict]:
    cands = L.merge()
    tot = L.budget_totals()
    rows = []
    for strat in sorted({c.strategy for c in cands} | set(tot)):
        cs = [c for c in cands if c.strategy == strat]
        t = tot.get(strat, {"cpu_s": 0.0, "wall_s": 0.0, "raw_hypotheses": 0})
        surv = sum(c.status in ("survivor", "paper") for c in cs)
        hours = t["cpu_s"] / 3600
        rows.append({"strategy": strat, "candidates": len(cs), "raw_hypotheses": t["raw_hypotheses"],
                     "killed": sum(c.status == "killed" for c in cs),
                     "lemma": sum(c.status == "lemma" for c in cs),
                     "known": sum(c.status == "known" for c in cs),
                     "other_dropped": sum(c.status in ("duplicate", "weak") for c in cs),
                     "survivors": surv, "cpu_hours": round(hours, 3),
                     "cpu_source": "estimate" if t.get("estimated") else "measured",
                     "survivors_per_cpu_hour": round(surv / hours, 2) if hours > 0 else None})
    return rows


def cmd_yield() -> None:
    rows = yield_table()
    if not rows:
        print("no data")
        return
    cols = list(rows[0])
    print(" | ".join(cols))
    for r in rows:
        print(" | ".join(str(r[c]) for c in cols))


def validate() -> list[str]:
    errs: list[str] = []
    cands = L.merge()
    for c in cands:
        errs += c.validate()
    if len(cands) < 200:
        errs.append(f"ledger holds {len(cands)} candidates; need at least 200")
    claims_file = ROOT / "paper" / "claims.json"
    if not claims_file.exists():
        errs.append("paper/claims.json missing")
        return errs
    ids = {c.id: c for c in cands}
    for cl in json.loads(claims_file.read_text()):
        tag = f"claim {cl['n']:02d}"
        for lid in cl["ledger_ids"]:
            if lid not in ids:
                errs.append(f"{tag}: ledger id {lid} not found")
            elif ids[lid].status != ("lemma" if cl.get("kind") == "lemma" else "paper"):
                errs.append(f"{tag}: ledger id {lid} has status {ids[lid].status}, expected "
                            f"{'lemma' if cl.get('kind') == 'lemma' else 'paper'}")
            elif not ids[lid].searches and ids[lid].novelty == "Not found by us":
                errs.append(f"{tag}: {lid} is 'Not found by us' but lists no searches")
        for key in ("verify", "independent", "debunk", "evidence", "independent_evidence"):
            if not (ROOT / cl[key]).exists():
                errs.append(f"{tag}: {key} path {cl[key]} missing")
        ind = ROOT / cl["independent"]
        if ind.exists():
            for f in ind.rglob("*"):
                if f.is_file() and f.suffix in (".py", ".go", ".rs", ".c", ".cpp", ".js"):
                    if re.search(r"\bhunter\b|\bareas\b|verify/", f.read_text(errors="replace")):
                        errs.append(f"{tag}: independent implementation {f.name} refers to the primary code")
    paper = ROOT / "paper" / "paper.html"
    if not paper.exists():
        errs.append("paper/paper.html missing")
    else:
        text = re.sub(r"<[^>]+>", " ", paper.read_text())
        for m in re.finditer(r"\b(new|novel)\b", text, re.I):
            ctx = text[max(0, m.start() - 50): m.end() + 50].replace("\n", " ")
            if not re.search(r"never (write|say|use)|not (say|write|call)|Newton|new area|new hunting|a new session", ctx, re.I):
                errs.append(f"paper uses the word {m.group(0)!r}: ...{ctx}...")
    return errs


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "fetch-oeis":
        from .prior_art import oeis
        oeis.fetch_snapshot()
    elif cmd == "lookup":
        from .prior_art import oeis
        terms = [int(x) for x in re.split(r"[,\s]+", " ".join(rest).strip()) if x]
        r = oeis.lookup_local(terms, note="cli")
        for a, n, v in r["hits"]:
            print(f"{a}  [{v}]  {n}")
        print(f"{len(r['hits'])} hit(s); snapshot {r['snapshot']}; query id {r['qid']}")
    elif cmd == "search":
        from .prior_art import oeis
        r = oeis.search(" ".join(rest), note="cli")
        for o in r["results"][:15]:
            print(o["number"], o["name"][:110])
        print(f"{r['count']} result(s); query id {r['qid']}")
    elif cmd == "hunt":
        script = ROOT / "areas" / rest[0] / "hunt.py"
        sys.argv = [str(script)] + rest[1:]
        runpy.run_path(str(script), run_name="__main__")
    elif cmd == "ledger":
        cmd_ledger()
    elif cmd == "yield":
        cmd_yield()
    elif cmd == "validate":
        errs = validate()
        print("\n".join(errs) if errs else "OK: all done-when checks pass")
        return 1 if errs else 0
    elif cmd == "paper":
        runpy.run_path(str(ROOT / "paper" / "build.py"), run_name="__main__")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
