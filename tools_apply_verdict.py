"""Apply a debunk verdict to the ledger:  .venv/bin/python tools_apply_verdict.py <tag> [key=value ...]

Reads debunk/<tag>/verdict.json, adds its query ids to `searches`, and sets the fields given
on the command line (status=, truth=, truth_detail=, novelty=, novelty_detail=, drop_reason=).
The verdict text itself is appended to `notes`.
"""
import json
import sys
from pathlib import Path

from hunter.ledger import Ledger

tag = sys.argv[1]
changes = dict(a.split("=", 1) for a in sys.argv[2:])
v = json.loads((Path("debunk") / tag / "verdict.json").read_text())
for cid in v["ledger_ids"]:
    led = Ledger({"S1": "S1-partitions", "S2": "S2-round", "S3": "S3-patterns", "S4": "S4-recurrences",
                  "S5": "S5-congruences", "S6": "S6-automata", "S7": "S7-constants", "S8": "S8-crossarea"}[cid.split("-")[0]])
    c = led.get(cid)
    note = f" [debunk/{tag}: {v['verdict']}. {v.get('summary', '')}]"
    led.update(cid, searches=sorted(set(c.searches) | set(v.get("queries", []))),
               notes=(c.notes + note) if f"debunk/{tag}" not in c.notes else c.notes, **changes)
    errs = led.get(cid).validate()
    print(cid, "->", led.get(cid).status, led.get(cid).truth, "/", led.get(cid).novelty, errs or "ok")
