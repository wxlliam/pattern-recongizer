"""Self-contained HTML report: <out>/report.html.  No external assets; figures are inline SVG drawn
from the evidence JSON files written next to it, so the picture and the evidence cannot drift apart."""
from __future__ import annotations

import html
import json
from pathlib import Path

CSS = """
:root{
  --bg:#fbfaf7; --surface:#ffffff; --ink:#1b1b1a; --ink2:#5d5c58; --ink3:#8a8984; --rule:#dedcd5;
  --accent:#1757ac; --s1:#257de0; --s2:#f47230; --good:#0b7a3b; --bad:#b3261e; --warn:#8a5a00;
  --chip:#f0eee8; --code:#f3f1ea; color-scheme: light;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#151514; --surface:#1d1d1b; --ink:#ecebe6; --ink2:#a9a8a2; --ink3:#7c7b76; --rule:#34332f;
    --accent:#84b9f3; --s1:#338ced; --s2:#e76624; --good:#5fcf8f; --bad:#ff8a80; --warn:#e3b341;
    --chip:#2a2a27; --code:#232320; color-scheme: dark;
  }
}
:root[data-theme="dark"]{
  --bg:#151514; --surface:#1d1d1b; --ink:#ecebe6; --ink2:#a9a8a2; --ink3:#7c7b76; --rule:#34332f;
  --accent:#84b9f3; --s1:#338ced; --s2:#e76624; --good:#5fcf8f; --bad:#ff8a80; --warn:#e3b341;
  --chip:#2a2a27; --code:#232320; color-scheme: dark;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Charter,"Iowan Old Style","Palatino Linotype",Georgia,serif;overflow-wrap:anywhere}
main{max-width:46rem;margin:0 auto;padding:2rem 16px 4rem}
h1{font-size:2rem;line-height:1.15;margin:0 0 .4rem}
h2{font-size:1.4rem;line-height:1.25;margin:2.6rem 0 .8rem;padding-top:1rem;border-top:1px solid var(--rule)}
h3{font:600 1.02rem/1.3 system-ui,-apple-system,"Segoe UI",sans-serif;margin:1.6rem 0 .3rem}
p{margin:.6rem 0}
.sub{color:var(--ink2);margin:0 0 1.2rem}
.sans,.labels,figcaption,table,.kicker,.note{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
.kicker{font-size:.76rem;letter-spacing:.09em;text-transform:uppercase;color:var(--ink3);margin:0 0 .2rem}
.statement{font-size:1.1rem;line-height:1.45;margin:.3rem 0 .8rem;padding:.1rem 0 .1rem .9rem;border-left:3px solid var(--accent)}
.labels{display:flex;flex-wrap:wrap;gap:.4rem;margin:.5rem 0 .8rem;font-size:.8rem}
.chip{background:var(--chip);border-radius:14px;padding:.2rem .65rem;max-width:100%}
.chip b{font-weight:650}
.chip.held b{color:var(--good)} .chip.refuted b{color:var(--bad)} .chip.insample b{color:var(--warn)}
figure{margin:1rem 0;background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:10px 10px 8px}
figure svg{display:block;width:100%;height:auto}
.panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
td:first-child{white-space:nowrap}
figcaption{font-size:.8rem;color:var(--ink2);margin-top:.4rem;line-height:1.4}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;font-size:.82rem;width:100%;font-variant-numeric:tabular-nums}
.scroll table{min-width:30rem}
th,td{text-align:left;padding:.32rem .5rem;border-bottom:1px solid var(--rule);vertical-align:top}
th{color:var(--ink2);font-weight:600}
code,.mono{font:.85em/1.4 ui-monospace,"SF Mono",Menlo,Consolas,monospace;background:var(--code);padding:.05em .3em;border-radius:4px}
.note{font-size:.84rem;color:var(--ink2);background:var(--surface);border:1px solid var(--rule);border-radius:8px;padding:.6rem .8rem;margin:.9rem 0}
.invalid{border-color:var(--bad);color:var(--bad);font-weight:600}
.wrong{border-left:3px solid var(--warn);padding-left:.9rem;font-size:.92rem}
.wrong ul{margin:.3rem 0 0;padding-left:1.1rem}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(7.6rem,1fr));gap:.55rem;margin:1rem 0}
.stat{background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:.6rem .7rem}
.stat .v{font:600 1.5rem/1.1 system-ui,sans-serif}
.stat .k{font:.75rem/1.3 system-ui,sans-serif;color:var(--ink2);margin-top:.2rem}
details{margin:.7rem 0} summary{cursor:pointer;font:.88rem system-ui,sans-serif;color:var(--accent)}
svg text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;fill:var(--ink);font-size:11px}
svg .t2{fill:var(--ink2)} svg .axis{stroke:var(--ink3);stroke-width:1} svg .grid{stroke:var(--rule);stroke-width:1}
svg .b1{fill:var(--s1)} svg .b2{fill:var(--s2)} svg .ln{fill:none;stroke:var(--s1);stroke-width:1.6}
svg .dot{fill:var(--s1)} svg .mark{stroke:var(--s2);stroke-width:1.2;stroke-dasharray:4 3} svg .err{stroke:var(--ink);stroke-width:1.2}
"""


def esc(x) -> str:
    return html.escape(str(x))


def _f(v, n=3) -> str:
    if v is None:
        return ""
    a = abs(v)
    if a != 0 and (a >= 1e5 or a < 1e-3):
        return f"{v:.2e}"
    return f"{v:.{n}g}"


# ---------------------------------------------------------------- figures (inline SVG, from evidence JSON)

W, H = 600, 230
SEP = "\x00"
PW, PL, PT, PB = 270, 44, 28, 40


def _panel_frame(x0, title, sub):
    return (f'<text x="{x0 + PL}" y="14" font-weight="600">{esc(title)}</text>'
            f'<text class="t2" x="{x0 + PL}" y="27">{esc(sub)}</text>')


def _yaxis(x0, lo, hi):
    out = []
    for i in range(4):
        v = lo + (hi - lo) * i / 3
        y = PT + (H - PT - PB) * (1 - i / 3) + 0
        out.append(f'<line class="grid" x1="{x0 + PL}" x2="{x0 + PL + PW - PL}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="t2" x="{x0 + PL - 4}" y="{y + 3:.1f}" text-anchor="end">{esc(_f(v, 3))}</text>')
    return "".join(out)


def figure(ev: dict) -> str:
    typ = ev.get("type")
    d, h = ev.get("discovery", {}), ev.get("holdout", {})
    parts = []
    pw = (W - 20) // 2
    if typ == "bars":
        vals = [b["hi"] for p in (d, h) for b in p.get("bars", [])] + [b["value"] for p in (d, h) for b in p.get("bars", [])]
        lows = [b["lo"] for p in (d, h) for b in p.get("bars", [])] + [0]
        hi = 1.0 if ev.get("fixed01") else (max(vals) if vals else 1.0)
        lo = 0.0 if ev.get("fixed01") else min(0.0, min(lows))
        hi = hi if hi > lo else lo + 1
        for pi, (name, p) in enumerate((("Discovery (first 60%)", d), ("Holdout (last 40%)", h))):
            x0 = 0                     # each period is its own SVG, so the two stack on a phone
            parts.append(SEP)
            parts.append(_panel_frame(x0, name, p.get("period", "")))
            parts.append(_yaxis(x0, lo, hi))
            bars = p.get("bars", [])
            if not bars:
                parts.append(f'<text class="t2" x="{x0 + PL + 10}" y="{H / 2}">not testable</text>')
                continue
            bw = (pw - PL - 10) / max(len(bars), 1)
            sy = lambda v: PT + (H - PT - PB) * (1 - (v - lo) / (hi - lo))
            for i, b in enumerate(bars):
                bx = x0 + PL + 5 + i * bw + bw * 0.15
                w = bw * 0.7
                y0, y1 = sy(max(b["value"], 0)), sy(min(b["value"], 0))
                cls = "b1" if i % 2 == 0 else "b2"
                parts.append(f'<rect class="{cls}" x="{bx:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{max(y1 - y0, 1):.1f}"/>')
                if b["hi"] > b["lo"]:
                    cx = bx + w / 2
                    parts.append(f'<line class="err" x1="{cx:.1f}" x2="{cx:.1f}" y1="{sy(b["lo"]):.1f}" y2="{sy(b["hi"]):.1f}"/>')
                lab = b["label"] if len(b["label"]) < 16 else b["label"][:15] + "."
                parts.append(f'<text class="t2" x="{bx + w / 2:.1f}" y="{H - PB + 14}" text-anchor="middle">{esc(lab)}</text>'
                             f'<text class="t2" x="{bx + w / 2:.1f}" y="{H - PB + 26}" text-anchor="middle">n={esc(b.get("n", ""))}</text>')
    else:
        key = "points"
        ys = [pt["y"] for p in (d, h) for pt in p.get(key, [])]
        lo, hi = (min(ys), max(ys)) if ys else (0.0, 1.0)
        if hi == lo:
            hi = lo + 1
        pad = (hi - lo) * 0.08
        lo, hi = lo - pad, hi + pad
        for pi, (name, p) in enumerate((("Discovery (first 60%)", d), ("Holdout (last 40%)", h))):
            x0 = 0                     # each period is its own SVG, so the two stack on a phone
            parts.append(SEP)
            parts.append(_panel_frame(x0, name, p.get("period", "")))
            parts.append(_yaxis(x0, lo, hi))
            pts = p.get(key, [])
            if not pts:
                parts.append(f'<text class="t2" x="{x0 + PL + 10}" y="{H / 2}">not testable</text>')
                continue
            xs = [pt["x"] for pt in pts]
            xl, xh = min(xs), max(xs)
            if xh == xl:
                xh = xl + 1
            sx = lambda v: x0 + PL + 5 + (pw - PL - 10) * (v - xl) / (xh - xl)
            sy = lambda v: PT + (H - PT - PB) * (1 - (v - lo) / (hi - lo))
            poly = " ".join(f"{sx(pt['x']):.1f},{sy(pt['y']):.1f}" for pt in pts)
            parts.append(f'<polyline class="ln" points="{poly}"/>')
            if typ == "line":
                for pt in pts:
                    parts.append(f'<circle class="dot" cx="{sx(pt["x"]):.1f}" cy="{sy(pt["y"]):.1f}" r="3"/>')
            if p.get("mark") is not None:
                mx = sx(p["mark"])
                parts.append(f'<line class="mark" x1="{mx:.1f}" x2="{mx:.1f}" y1="{PT}" y2="{H - PB}"/>')
            parts.append(f'<text class="t2" x="{x0 + PL}" y="{H - 8}">{esc(ev.get("xlabel", "position in period (left = earlier)"))}</text>')
    unit = ev.get("unit") or ev.get("ylabel", "")
    names = ("Discovery period", "Holdout period")
    svgs = "".join(f'<svg viewBox="-22 0 {pw + 32} {H}" role="img" aria-label="{names[i]}">{chunk}</svg>'
                   for i, chunk in enumerate("".join(parts).split(SEP)[1:]))
    return (f'<figure><div class="panels">{svgs}</div><figcaption>{esc(unit)}. First panel: the period the pattern was '
            'found in. Second panel: later data it had never seen.</figcaption></figure>')


# ---------------------------------------------------------------- sections

def chips(c: dict) -> str:
    t = {"Held out of sample": "held", "Refuted": "refuted", "In-sample only": "insample"}[c["truth"]]
    if c["kind"] == "data_problem":     # baselines (trend, seasonality) say nothing about a broken total
        return (f'<div class="labels"><span class="chip {t}">Truth: <b>{esc(c["truth"])}</b></span>'
                f'<span class="chip">{_f(c["surplus_bits"], 3)} surplus bits</span></div>'
                f'<p class="note" style="margin-top:0">{esc(c["truth_detail"])}</p>')
    return (f'<div class="labels"><span class="chip {t}">Truth: <b>{esc(c["truth"])}</b></span>'
            f'<span class="chip">Obviousness: <b>{esc(c["obviousness"])}</b></span>'
            f'<span class="chip">{_f(c["surplus_bits"], 3)} surplus bits</span></div>'
            f'<p class="note" style="margin-top:0">{esc(c["truth_detail"])}<br>{esc(c["obviousness_detail"])}</p>')


def wrong_block(c: dict) -> str:
    items = list(c.get("how_wrong", [])) + [
        "The split is by time, so a pattern that only exists in one era of the business can still pass if that era continues.",
        "Many things were tried; the bits shown already pay for that, but an unlucky run can still let one through (see the shuffled-data control).",
    ]
    return ('<div class="wrong"><b>How this could still be wrong</b><ul>' + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul></div>")


def problem_block(c: dict, ev: dict | None) -> str:
    out = [f'<h3>{esc(c["family"])} <span class="mono">{esc(c["table"])}</span></h3>',
           f'<div class="statement">{esc(c["statement"])}</div>', chips(c)]
    if ev:
        out.append(figure(ev))
        v = ev.get("violations", {})
        rows = v.get("rows", [])
        if rows:
            more = f" (first {len(rows)} of {v['count']} listed)" if v.get("count", 0) > len(rows) else ""
            out.append(f'<p class="sans" style="font-size:.9rem"><b>{v["count"]} row(s) break it.</b> Data rows (1 is the first row under the header){more}: '
                       f'<span class="mono">{esc(", ".join(str(r) for r in rows[:80]))}{" ..." if len(rows) > 80 else ""}</span></p>')
        ex = v.get("examples", [])
        if ex:
            cols = list(ex[0]["values"].keys())
            body = "".join("<tr><td>" + esc(e["row"]) + "</td>" + "".join(f"<td>{esc(e['values'].get(c_, ''))}</td>" for c_ in cols) + "</tr>"
                           for e in ex)
            out.append('<div class="scroll"><table><thead><tr><th>row</th>' + "".join(f"<th>{esc(c_)}</th>" for c_ in cols)
                       + f"</tr></thead><tbody>{body}</tbody></table></div>")
    out.append(wrong_block(c))
    return "\n".join(out)


def pattern_block(c: dict, ev: dict | None) -> str:
    out = [f'<h3>{esc(c["family"])} <span class="mono">{esc(c["table"])}</span></h3>',
           f'<div class="statement">{esc(c["statement"])}</div>', chips(c)]
    if ev:
        out.append(figure(ev))
    out.append(wrong_block(c))
    return "\n".join(out)


def build(out: Path, records: list[dict], counts: dict, params: dict, profile: dict, scramble: dict) -> str:
    ev = {}
    for r in records:
        if r.get("evidence_file"):
            p = out / r["evidence_file"]
            if p.exists():
                ev[r["id"]] = json.loads(p.read_text())
    probs = [r for r in records if r["kind"] == "data_problem" and r["n_violations"] and r["status"] in ("survivor", "refuted", "in_sample_only")]
    pats = [r for r in records if r["kind"] == "pattern" and r["status"] == "survivor"]
    other = [r for r in records if r["status"] in ("explained", "refuted", "in_sample_only", "dropped") and r not in probs]
    c = counts
    valid = c.get("valid", True)
    h = ["<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">",
         "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">",
         "<title>Tabular pattern report</title>", f"<style>{CSS}</style></head><body><main>",
         "<p class=\"kicker\">Private run - do not share</p><h1>What the tables show</h1>",
         f'<p class="sub">Tables: {esc(", ".join(profile))}. Found on the first 60% by time, checked on the last 40%, and charged for every comparison tried.</p>']
    if not valid:
        h.append(f'<p class="note invalid">RUN INVALID: the same search found {c["scramble_survivors"]} pattern(s) in scrambled copies of your data, '
                 "where nothing real can exist. Do not trust anything below.</p>")
    h.append('<div class="stats">' + "".join(
        f'<div class="stat"><div class="v">{esc(v)}</div><div class="k">{esc(k)}</div></div>' for k, v in [
            ("hypotheses tried", c["tried"]), ("held on discovery", c["held_on_discovery"]),
            ("refuted on holdout", c["refuted_on_holdout"]), ("in-sample only", c["in_sample_only"]),
            ("explained by a baseline", c["explained"]), ("dropped after cost", c["dropped_after_cost"]),
            ("survived", c["survived"]),
            ("survivors in scrambled copies", f'{c["scramble_survivors"]} of {c["scramble_copies"]} copies')]) + "</div>")
    h.append('<div class="note"><b>Labels.</b> Truth is one of: <i>Held out of sample</i> (it replicated on rows the search never saw; rows and period are stated), '
             '<i>In-sample only</i> (it held on the first period but could not be confirmed), <i>Refuted</i> (it failed on the holdout). '
             'Obviousness is one of: <i>Explained by a baseline</i> (the baseline is named) or <i>Not explained by the baselines we tried</i>. '
             'A surplus bit count is holdout evidence minus log2 of the number of hypotheses tried.</div>')
    h.append("<h2>Data problems</h2>")
    if probs:
        h.append("<p>Rules that hold almost everywhere in your tables but are broken on the rows listed. These come first because they are the most actionable.</p>")
        h += [problem_block(r, ev.get(r["id"])) for r in probs]
    else:
        h.append("<p>No rule violations were found by the checks that ran: totals against parts, running balances, repeated identifiers or rows, sign conventions, dates out of order, extreme values.</p>")
    h.append("<h2>Surviving patterns</h2>")
    if pats:
        h += [pattern_block(r, ev.get(r["id"])) for r in pats]
    else:
        h.append("<p>None. Nothing found on the first period held up on the last period after paying for the number of things tried. "
                 "That is a usable result: it means these tables do not contain a pattern of the kinds searched for at this effect size.</p>")
    h.append("<h2>What was set aside</h2>")
    if other:
        rows = "".join(
            f"<tr><td>{esc(r['status'].replace('_', ' '))}</td><td>{esc(r['family'])}</td><td>{esc(r['statement'][:140])}</td><td>{esc(r['drop_reason'][:140])}</td></tr>"
            for r in other[:80])
        h.append('<p>Patterns that held on the first period but were refuted, not confirmed, or explained by a simple baseline.'
                 f' Showing {min(len(other), 80)} of {len(other)}; all are in <span class="mono">ledger.jsonl</span>.</p>'
                 '<div class="scroll"><table><thead><tr><th>fate</th><th>kind</th><th>statement</th><th>why dropped</th></tr></thead><tbody>'
                 + rows + "</tbody></table></div>")
    else:
        h.append("<p>Nothing held on the first period.</p>")
    notes = [f"{t}: {n}" for t, p in profile.items() for n in p.get("notes", [])]
    sk = out / "skipped.json"
    if sk.exists():
        notes += [f"Not analysed: {x['file']}: {x['reason']}" for x in json.loads(sk.read_text())]
    h.append("<h2>Settings and checks</h2><div class=\"scroll\"><table><tbody>" + "".join(
        f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in params.items()) + "</tbody></table></div>")
    if notes:
        h.append("<ul>" + "".join(f"<li>{esc(n)}</li>" for n in notes) + "</ul>")
    h.append("</main></body></html>")
    return "\n".join(h)


def write_report(out: Path, rr) -> Path:
    out = Path(out)
    records = [json.loads(l) for l in (out / "ledger.jsonl").read_text().splitlines() if l.strip()]
    counts = json.loads((out / "counts.json").read_text())
    params = json.loads((out / "params.json").read_text())
    profile = json.loads((out / "profile.json").read_text())
    path = out / "report.html"
    path.write_text(build(out, records, counts, params, profile, {}))
    return path
