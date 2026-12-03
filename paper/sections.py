"""Generated sections of the paper: tables built from the ledger and the debunk verdicts,
and prose blocks read from paper/text/<name>.html.  Used through figures.EXTRA."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "paper" / "debunk_notes.json"       # per debunk tag: plain one-line statement and what decided it
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def esc(s) -> str:
    return html.escape(str(s))


def _text(name: str):
    def f(_cands):
        p = ROOT / "paper" / "text" / f"{name}.html"
        return p.read_text() if p.exists() else f"<p class='note'>[{name}: text missing]</p>"
    return f


def _claims() -> list[dict]:
    p = ROOT / "paper" / "claims.json"
    return json.loads(p.read_text()) if p.exists() else []


def _verdicts() -> list[dict]:
    notes = json.loads(NOTES.read_text()) if NOTES.exists() else {}
    out = []
    for p in sorted((ROOT / "debunk").glob("*/verdict.json")):
        v = json.loads(p.read_text())
        v["tag"] = p.parent.name
        v.update(notes.get(v["tag"], {}))
        out.append(v)
    order = {"SURVIVES": 0, "PROVED-NONTRIVIAL": 1, "TRIVIAL": 2, "KNOWN": 3, "REFUTED": 4}
    out.sort(key=lambda v: (order.get(v["verdict"], 9), v["tag"]))
    return out


def debunk_table(cands) -> str:
    by_id = {c.id: c for c in cands}
    head = "<tr><th>Candidate</th><th>Verdict</th><th>What decided it</th><th>Labels now</th></tr>"
    rows = ""
    for v in _verdicts():
        c = by_id.get(v["ledger_ids"][0])
        labels = f"{c.truth} · {c.novelty}" if c else ""
        cls = {"SURVIVES": "tested", "PROVED-NONTRIVIAL": "proven", "TRIVIAL": "known", "KNOWN": "known", "REFUTED": "refuted"}[v["verdict"]]
        word = {"SURVIVES": "survives", "PROVED-NONTRIVIAL": "proved, not trivial", "TRIVIAL": "explained away",
                "KNOWN": "already known", "REFUTED": "refuted"}[v["verdict"]]
        rows += (f"<tr><td>{v.get('plain', esc(v.get('summary', '')))}<br><span class='t3x'>{esc(', '.join(v['ledger_ids']))} · "
                 f"<code>debunk/{esc(v['tag'])}/</code></span></td>"
                 f"<td><span class='chip {cls}'><b>{word}</b></span></td><td>{v.get('decided', '')}</td><td>{esc(labels)}</td></tr>")
    return f'<div class="scroll"><table class="wide">{head}{rows}</table></div>'


def n_debunked(_cands) -> str:
    return str(len(_verdicts()))


def lemma_table(cands) -> str:
    by_id = {c.id: c for c in cands}
    p = ROOT / "paper" / "lemmas.json"
    items = json.loads(p.read_text()) if p.exists() else []
    head = "<tr><th>Statement</th><th>Labels</th><th>Proof</th></tr>"
    rows = ""
    for it in items:
        c = by_id[it["id"]]
        rows += (f"<tr><td>{it['plain']}<br><span class='t3x'>{esc(c.id)}</span></td>"
                 f"<td>{esc(c.truth)}<br>{esc(c.novelty)}{('<br><span class=t3x>' + it['ref'] + '</span>') if it.get('ref') else ''}</td>"
                 f"<td><code>{esc(it['proof'])}</code></td></tr>")
    return f'<div class="scroll"><table class="wide">{head}{rows}</table></div>'


def leads_table(cands) -> str:
    p = ROOT / "paper" / "leads.json"
    plain = json.loads(p.read_text()) if p.exists() else {}
    live = [c for c in cands if c.status == "survivor"]
    live.sort(key=lambda c: (c.id.split("-")[0], c.id))
    head = "<tr><th>Lead</th><th>Tested</th><th>Reproduce</th></tr>"
    rows = ""
    for c in live:
        td = c.truth_detail if len(c.truth_detail) < 90 else c.truth_detail[:88].rsplit(" ", 1)[0] + " …"
        rows += (f"<tr><td>{plain.get(c.id, esc(c.statement))}<br><span class='t3x'>{esc(c.id)} · {esc(c.truth)} · {esc(c.novelty)}</span></td>"
                 f"<td>{esc(td)}</td><td><code>{esc(c.script)}</code></td></tr>")
    if not live:
        return "<p>None left.</p>"
    return f'<div class="scroll"><table class="wide">{head}{rows}</table></div>'


def yield_table_full(cands) -> str:
    from hunter.cli import yield_table
    verdicts = _verdicts()
    alive_after = {}
    for v in verdicts:
        s = v["ledger_ids"][0].split("-")[0]
        alive_after.setdefault(s, [0, 0])
        alive_after[s][0] += 1
        alive_after[s][1] += v["verdict"] in ("SURVIVES", "PROVED-NONTRIVIAL")
    head = ("<tr><th>Strategy</th><th class=num>Screened</th><th class=num>Ledger</th><th class=num>Killed</th>"
            "<th class=num>Lemma</th><th class=num>Known</th><th class=num>Weak / dup.</th><th class=num>Hunter's survivors</th>"
            "<th class=num>CPU h (est.)</th><th class=num>Debunked</th><th class=num>Survived debunking</th></tr>")
    names = {"S1": "Partition identities", "S2": "Round determinants and tilings", "S3": "Pattern-avoidance census",
             "S4": "Self-referential recurrences", "S5": "Congruences", "S6": "Cellular automata", "S7": "Expansions of constants",
             "S8": "Cross-area matches"}
    body = ""
    for r in yield_table():
        s = r["strategy"].split("-")[0]
        d = alive_after.get(s, [0, 0])
        hs = sum(1 for c in cands if c.strategy == r["strategy"] and (c.status in ("survivor", "paper") or "[debunk/" in c.notes))
        body += (f"<tr><td>{esc(names.get(s, r['strategy']))}</td><td class=num>{r['raw_hypotheses']:,}</td><td class=num>{r['candidates']}</td>"
                 f"<td class=num>{r['killed']}</td><td class=num>{r['lemma']}</td><td class=num>{r['known']}</td>"
                 f"<td class=num>{r['other_dropped']}</td><td class=num>{hs}</td><td class=num>{r['cpu_hours']:.2f}</td>"
                 f"<td class=num>{d[0]}</td><td class=num>{d[1]}</td></tr>")
    return f'<div class="scroll"><table class="wide">{head}{body}</table></div>'


def n_raw_short(_cands) -> str:
    from hunter import ledger as L
    raw = sum(t["raw_hypotheses"] for t in L.budget_totals().values())
    return f"{raw / 1e6:.0f} million" if raw >= 1e6 else f"{raw:,}"


def _word(n: int) -> str:
    return WORDS[n] if n < len(WORDS) else str(n)


def n_claims_word(_cands) -> str:
    return _word(sum(1 for c in _claims() if c.get("kind", "finding") == "finding"))


def n_lemmas_word(_cands) -> str:
    return _word(sum(1 for c in _claims() if c.get("kind") == "lemma"))


EXTRA = {
    "debunk_table": debunk_table, "n_debunked": n_debunked, "lemma_table": lemma_table, "leads_table": leads_table,
    "yield_table_full": yield_table_full, "n_raw_short": n_raw_short, "n_claims_word": n_claims_word, "n_lemmas_word": n_lemmas_word,
    "short_version": _text("short_version"), "findings_intro": _text("findings_intro"),
    "yield_comment": _text("yield_comment"), "verified": _text("verified"),
}
