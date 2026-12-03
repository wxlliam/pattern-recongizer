"""Build paper/paper.html: one self-contained page, no external resources.

Inputs
  paper/claims.json            the claims in the paper, in order
  paper/findings/claim_NN.html prose for each finding (sections marked by <!--name-->)
  paper/figures.py             FIGURES[n](evidence) -> inline SVG, drawn from evidence/claim_NN.json
  paper/frontmatter.html       summary, method and closing sections (uses {{placeholders}})
  ledger/                      merged ledger, budgets, query log

Every figure is drawn from the JSON written by the verify script for that claim,
so the picture and the evidence cannot drift apart.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "paper"))

from hunter import ledger as L          # noqa: E402
from hunter.cli import yield_table      # noqa: E402

CSS = """
:root{
  --bg:#fbfaf7; --surface:#ffffff; --ink:#1b1b1a; --ink2:#5d5c58; --ink3:#8a8984; --rule:#dedcd5;
  --accent:#1757ac; --s1:#257de0; --s2:#f47230; --s3:#00b894; --s4:#f2a600; --s5:#ee7fac; --s6:#008a17;
  --seq1:#cce3fd; --seq2:#84b9f3; --seq3:#338ced; --seq4:#1757ac; --seq5:#0e3d7e;
  --good:#0b7a3b; --bad:#b3261e; --warn:#8a5a00; --chip:#f0eee8; --code:#f3f1ea;
  color-scheme: light;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#151514; --surface:#1d1d1b; --ink:#ecebe6; --ink2:#a9a8a2; --ink3:#7c7b76; --rule:#34332f;
    --accent:#84b9f3; --s1:#338ced; --s2:#e76624; --s3:#00a888; --s4:#d28e05; --s5:#e24d8b; --s6:#0aac23;
    --seq1:#0e3d7e; --seq2:#1757ac; --seq3:#338ced; --seq4:#84b9f3; --seq5:#cce3fd;
    --good:#5fcf8f; --bad:#ff8a80; --warn:#e3b341; --chip:#2a2a27; --code:#232320;
    color-scheme: dark;
  }
}
:root[data-theme="dark"]{
  --bg:#151514; --surface:#1d1d1b; --ink:#ecebe6; --ink2:#a9a8a2; --ink3:#7c7b76; --rule:#34332f;
  --accent:#84b9f3; --s1:#338ced; --s2:#e76624; --s3:#00a888; --s4:#d28e05; --s5:#e24d8b; --s6:#0aac23;
  --seq1:#0e3d7e; --seq2:#1757ac; --seq3:#338ced; --seq4:#84b9f3; --seq5:#cce3fd;
  --good:#5fcf8f; --bad:#ff8a80; --warn:#e3b341; --chip:#2a2a27; --code:#232320;
  color-scheme: dark;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.6 Charter,"Iowan Old Style","Palatino Linotype",Georgia,serif}
main{max-width:46rem;margin:0 auto;padding:2.5rem 16px 5rem}
h1{font-size:2.3rem;line-height:1.15;margin:0 0 .4rem;letter-spacing:-.01em;text-wrap:balance}
h2{font-size:1.5rem;line-height:1.25;margin:3.2rem 0 .8rem;padding-top:1.2rem;border-top:1px solid var(--rule);text-wrap:balance}
h3{font-size:1.08rem;margin:1.8rem 0 .4rem;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.01em}
p{margin:.7rem 0}
a{color:var(--accent)}
.sub{color:var(--ink2);font-size:1.1rem;margin:0 0 1.6rem}
.sans,.labels,figcaption,table,.kicker,.toc,.note{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
.kicker{font-size:.78rem;letter-spacing:.09em;text-transform:uppercase;color:var(--ink3);margin:0 0 .3rem}
.statement{font-size:1.22rem;line-height:1.45;margin:.4rem 0 1rem;padding:.2rem 0 .2rem 1rem;border-left:3px solid var(--accent)}
.labels{display:flex;flex-wrap:wrap;gap:.45rem;margin:.6rem 0 1rem;font-size:.82rem}
.chip{background:var(--chip);border-radius:999px;padding:.22rem .7rem;white-space:nowrap}
.chip b{font-weight:650}
.chip.proven b{color:var(--good)} .chip.refuted b{color:var(--bad)} .chip.tested b{color:var(--accent)} .chip.known b{color:var(--warn)}
figure{margin:1.4rem 0;background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:14px 14px 10px;overflow-x:auto}
figure svg{display:block;max-width:100%;height:auto;margin:0 auto}
figcaption{font-size:.84rem;color:var(--ink2);margin-top:.6rem;line-height:1.45}
table{border-collapse:collapse;font-size:.84rem;width:100%;margin:.8rem 0;font-variant-numeric:tabular-nums}
table.wide{min-width:34rem}
.t3x{color:var(--ink3);font-size:.78rem}
td code{white-space:normal;word-break:break-word}
th,td{text-align:left;padding:.36rem .55rem;border-bottom:1px solid var(--rule);vertical-align:top}
th{color:var(--ink2);font-weight:600}
td.num,th.num{text-align:right}
.scroll{overflow-x:auto}
code,.mono{font:.86em/1.4 ui-monospace,"SF Mono",Menlo,Consolas,monospace;background:var(--code);padding:.08em .3em;border-radius:4px}
pre{background:var(--code);padding:.8rem 1rem;border-radius:8px;overflow-x:auto;font:.8rem/1.5 ui-monospace,Menlo,Consolas,monospace}
pre code{background:none;padding:0}
.note{font-size:.86rem;color:var(--ink2);background:var(--surface);border:1px solid var(--rule);border-radius:8px;padding:.7rem .9rem;margin:1rem 0}
.wrong{border-left:3px solid var(--warn);padding-left:1rem}
.toc{font-size:.9rem;margin:1.4rem 0;padding:0;list-style:none;columns:1}
.toc li{margin:.25rem 0}
.toc .n{display:inline-block;width:1.6rem;color:var(--ink3)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(8.2rem,1fr));gap:.6rem;margin:1.2rem 0}
.stat{background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:.7rem .8rem}
.stat .v{font:600 1.7rem/1.1 system-ui,sans-serif;font-variant-numeric:tabular-nums}
.stat .k{font:.78rem/1.3 system-ui,sans-serif;color:var(--ink2);margin-top:.25rem}
.math{font-style:italic}
.proof{border-left:3px solid var(--rule);padding-left:1rem;color:var(--ink)}
details{margin:.8rem 0}
summary{cursor:pointer;font-family:system-ui,sans-serif;font-size:.9rem;color:var(--accent)}
svg text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;fill:var(--ink)}
svg .t2{fill:var(--ink2)} svg .t3{fill:var(--ink3)}
svg .axis{stroke:var(--rule);stroke-width:1} svg .grid{stroke:var(--rule);stroke-width:1}
@media (max-width:520px){body{font-size:16.5px} h1{font-size:1.8rem} .statement{font-size:1.1rem}}
@media print{body{background:#fff} figure{break-inside:avoid}}
"""


def esc(s) -> str:
    return html.escape(str(s))


def chip(kind: str, label: str, detail: str = "") -> str:
    cls = {"Proven": "proven", "Refuted": "refuted", "Tested to N": "tested", "Numerical": "tested",
           "Known": "known", "Not found by us": "tested"}.get(label, "")
    d = f" · {esc(detail)}" if detail else ""
    return f'<span class="chip {cls}">{esc(kind)}: <b>{esc(label)}</b>{d}</span>'


def sections(text: str) -> dict[str, str]:
    """Split a findings file on <!--name--> markers."""
    parts = re.split(r"<!--\s*([a-z_]+)\s*-->", text)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def labelled(claims: list[dict]) -> list[dict]:
    """Number findings and lemmas separately, in the order of claims.json."""
    k = {"finding": 0, "lemma": 0}
    out = []
    for cl in claims:
        kind = cl.get("kind", "finding")
        k[kind] += 1
        out.append({**cl, "kind": kind, "label": f"{'Finding' if kind == 'finding' else 'Lemma'} {k[kind]}"})
    return out


def render_finding(cl: dict, cands: dict, figures: dict) -> str:
    n = cl["n"]
    sec = sections((ROOT / "paper" / "findings" / f"claim_{n:02d}.html").read_text())
    ev = json.loads((ROOT / cl["evidence"]).read_text())
    c = cands[cl["ledger_ids"][0]]
    fig = figures[n](ev) if n in figures else ""
    out = [f'<section id="f{n}" class="{cl["kind"]}">',
           f'<p class="kicker">{esc(cl["label"])} · {esc(cl["area"])}</p>',
           f'<h2 style="border-top:0;padding-top:0;margin-top:.2rem">{esc(cl["title"])}</h2>',
           f'<div class="statement">{sec.get("statement", "")}</div>',
           '<div class="labels">',
           chip("Truth", c.truth, cl.get("truth_short", "")),
           chip("Novelty", c.novelty, cl.get("novelty_short", "")),
           f'<span class="chip">Ledger: <b>{esc(", ".join(cl["ledger_ids"]))}</b></span>',
           '</div>']
    if cl["kind"] == "lemma":
        out.append('<p class="note">Filed as a lemma: a debunker found a complete proof of about one page, '
                   'so by the rule we set ourselves this is explained, not discovered.</p>')
    if fig:
        out.append(f'<figure>{fig}<figcaption>{sec.get("caption", "")}</figcaption></figure>')
    for key, title in (("plain", "What it says"), ("evidence", "Evidence"), ("novelty", "Has anyone written this down?"),
                       ("proof", "Proof, or the best attempt at one"), ("wrong", "How it could still be wrong")):
        if sec.get(key):
            cls = ' class="wrong"' if key == "wrong" else ""
            out.append(f"<h3>{title}</h3><div{cls}>{sec[key]}</div>")
    out.append(f'<p class="note">Reproduce: <code>{esc(".venv/bin/python " + cl["verify"])}</code> · '
               f'independent implementation: <code>{esc(cl["independent"])}</code> · '
               f'debunking report: <code>{esc(cl["debunk"])}</code></p>')
    out.append("</section>")
    return "\n".join(out)


def yield_html() -> str:
    rows = yield_table()
    head = ("<tr><th>Strategy</th><th class=num>Screened</th><th class=num>Candidates</th><th class=num>Killed</th>"
            "<th class=num>Lemma</th><th class=num>Known</th><th class=num>Weak / dup.</th><th class=num>Survivors</th>"
            "<th class=num>CPU h</th><th class=num>Survivors / CPU h</th></tr>")
    body = ""
    for r in rows:
        body += ("<tr><td>{strategy}</td><td class=num>{raw_hypotheses:,}</td><td class=num>{candidates}</td>"
                 "<td class=num>{killed}</td><td class=num>{lemma}</td><td class=num>{known}</td>"
                 "<td class=num>{other_dropped}</td><td class=num>{survivors}</td><td class=num>{cpu_hours:.2f}</td>"
                 "<td class=num>{spc}</td></tr>").format(spc="–" if r["survivors_per_cpu_hour"] is None
                                                         else f'{r["survivors_per_cpu_hour"]:.1f}', **r)
    return f'<div class="scroll"><table>{head}{body}</table></div>'


def main() -> None:
    cands_list = L.merge()
    cands = {c.id: c for c in cands_list}
    st = L.stats(cands_list)
    claims = labelled(json.loads((ROOT / "paper" / "claims.json").read_text()))
    try:
        import figures as F
        figures = F.FIGURES
        extra = getattr(F, "EXTRA", {})
    except ImportError:
        figures, extra = {}, {}
    queries = sum(1 for _ in open(ROOT / "ledger" / "queries.jsonl")) if (ROOT / "ledger" / "queries.jsonl").exists() else 0
    raw = sum(t["raw_hypotheses"] for t in L.budget_totals().values())
    bs = st["by_status"]
    ph = {
        "n_candidates": f"{st['total']:,}", "n_raw": f"{raw:,}", "n_killed": bs.get("killed", 0),
        "n_lemma": bs.get("lemma", 0), "n_known": bs.get("known", 0),
        "n_weak": bs.get("weak", 0) + bs.get("duplicate", 0),
        "n_survivor": bs.get("survivor", 0), "n_paper": bs.get("paper", 0), "n_claims": len(claims),
        "n_queries": f"{queries:,}", "yield_table": yield_html(),
        "findings": "\n".join(render_finding(cl, cands, figures) for cl in claims),
        "toc": "\n".join(f'<li><span class="n">{esc(cl["label"])}</span><a href="#f{cl["n"]}">{esc(cl["title"])}</a></li>' for cl in claims),
        "findings_only": "\n".join(render_finding(cl, cands, figures) for cl in claims if cl["kind"] == "finding"),
        "lemmas_only": "\n".join(render_finding(cl, cands, figures) for cl in claims if cl["kind"] == "lemma"),
    }
    for k, fn in extra.items():
        ph[k] = fn(cands_list)
    body = (ROOT / "paper" / "frontmatter.html").read_text()
    for _ in range(3):                                  # prose blocks may themselves contain placeholders
        body = re.sub(r"\{\{(\w+)\}\}", lambda m: str(ph.get(m.group(1), m.group(0))), body)
    title = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    page = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{re.sub('<[^>]+>', '', title.group(1)) if title else 'Pattern Hunter'}</title>"
            f"<style>{CSS}</style></head><body><main>\n{body}\n</main></body></html>\n")
    (ROOT / "paper" / "paper.html").write_text(page)
    left = re.findall(r"\{\{\w+\}\}", page)
    print(f"wrote paper/paper.html ({len(page) // 1024} KB, {sum(c["kind"] == "finding" for c in claims)} findings, {sum(c["kind"] == "lemma" for c in claims)} lemmas)" + (f"; unfilled: {set(left)}" if left else ""))


if __name__ == "__main__":
    main()
