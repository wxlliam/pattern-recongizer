"""Write everything a run produces, and only under the output directory."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check_out_dir(out: Path) -> Path:
    """Inside this repository, output is allowed only under data/private/ (git-ignored)."""
    out = out.resolve()
    try:
        rel = out.relative_to(ROOT)
    except ValueError:
        return out                      # outside the repository: the caller chose it
    if not (rel.parts[:2] == ("data", "private")):
        raise SystemExit(f"refusing to write results about private data to {out}: "
                         "inside the repository only data/private/ is allowed")
    return out


def write_all(out: Path, rr) -> dict:
    out = check_out_dir(Path(out))
    (out / "evidence").mkdir(parents=True, exist_ok=True)
    s = rr.main
    with open(out / "ledger.jsonl", "w") as f:
        for c in s.records:
            f.write(json.dumps(c.to_json(), sort_keys=True) + "\n")
    for cid, ev in s.evidence.items():
        (out / "evidence" / f"{cid}.json").write_text(json.dumps(ev, indent=1))
    counts = dict(s.counts)
    counts["scramble_copies"] = rr.params.scramble_k
    counts["scramble_survivors"] = sum(len(x) for x in rr.scramble_survivors)
    counts["valid"] = rr.valid
    (out / "counts.json").write_text(json.dumps(counts, indent=1))
    (out / "params.json").write_text(json.dumps(rr.params.to_json(), indent=1))
    prof = {t.name: {"rows": t.n, "time_column": t.time_col, "notes": t.notes,
                     "derived_columns": t.relations,
                     "columns": {c: p.to_json() for c, p in t.prof.items()}} for t in rr.tables}
    (out / "profile.json").write_text(json.dumps(prof, indent=1, default=str))
    (out / "scramble.json").write_text(json.dumps({"survivors_per_copy": rr.scramble_survivors}, indent=1))
    return counts
