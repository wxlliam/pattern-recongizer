"""Figures for the paper, drawn as inline SVG from the evidence JSON files.

FIGURES[n](evidence) -> svg string for finding n (evidence = parsed evidence/claim_NN.json).
EXTRA[name](ledger candidates) -> html for a {{name}} placeholder in frontmatter.html.

Colours come from CSS custom properties defined in build.py, so the same SVG follows the
light and dark themes.  Text always uses the ink tokens, never a series colour.
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def esc(s) -> str:
    return html.escape(str(s))


def svg(w: int, h: int, body: str, label: str, min_w: int = 520) -> str:
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}" '
            f'style="min-width:{min_w}px" xmlns="http://www.w3.org/2000/svg">{body}</svg>')


def text(x, y, s, size=12, anchor="start", cls="", weight="") -> str:
    w = f' font-weight="{weight}"' if weight else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{c}{w}>{esc(s)}</text>'


def hbar(x0, y, length, thick, fill, title="") -> str:
    """Horizontal bar anchored at x0 with a rounded data end."""
    r = min(4, thick / 2, max(length, 0) / 2)
    x1 = x0 + max(length, 0)
    d = (f"M{x0:.1f},{y:.1f} H{x1 - r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} V{y + thick - r:.1f} "
         f"Q{x1:.1f},{y + thick:.1f} {x1 - r:.1f},{y + thick:.1f} H{x0:.1f} Z")
    t = f"<title>{esc(title)}</title>" if title else ""
    return f'<path d="{d}" fill="{fill}">{t}</path>'


# ----------------------------------------------------------------------------- finding 1

def fig_graycode(ev: dict) -> str:
    d = ev["data"]
    rows = d["rows"][:32]
    T = d["T"]
    cell, top, left = 7, 34, 62
    W, H = 760, top + 32 * cell + 44
    cx = left + 31 * cell + cell / 2                       # centre column
    out = []
    fills = {"1": "var(--seq2)", "2": "var(--seq4)"}
    for n, row in enumerate(rows):
        y = top + n * cell
        for j, ch in enumerate(row):
            if ch != "0":
                x = cx + (j - n) * cell - cell / 2
                out.append(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{cell - 1}" height="{cell - 1}" rx="1" fill="{fills[ch]}"/>')
    for n in (0, 8, 16, 24, 31):
        out.append(text(8, top + n * cell + 6.5, f"step {n}", 10.5, cls="t2"))
    # right panel: T(n) as bars on the same rows
    bx, bw, tmax = 536, 190, 64
    for tick in (0, 16, 32, 48, 64):
        x = bx + bw * tick / tmax
        out.append(f'<line class="grid" x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{top + 32 * cell + 2}"/>')
        out.append(text(x, top + 32 * cell + 16, tick, 10.5, "middle", "t2"))
    for n in range(32):
        y = top + n * cell
        out.append(hbar(bx, y + 1, bw * T[n] / tmax, cell - 2, "var(--s1)", f"step {n}: total {T[n]} = 2 x {(T[n] - 1) // 2} + 1"))
    for n in (1, 2, 4, 8, 16, 31):
        out.append(text(bx + bw * T[n] / tmax + 5, top + n * cell + 6.5, T[n], 10.5, cls="t2"))
    out.append(text(8, 16, "The automaton, steps 0 to 31", 12.5, weight="600"))
    out.append(text(bx, 16, "Sum of the row", 12.5, weight="600"))
    out.append(text(bx + bw / 2, top + 32 * cell + 34, "total of all cell values", 10.5, "middle", "t2"))
    # legend for the two cell values
    ly = top + 32 * cell + 26
    out.append(f'<rect x="8" y="{ly - 9}" width="10" height="10" rx="1.5" fill="var(--seq2)"/>')
    out.append(text(22, ly, "cell value 1", 10.5, cls="t2"))
    out.append(f'<rect x="104" y="{ly - 9}" width="10" height="10" rx="1.5" fill="var(--seq4)"/>')
    out.append(text(118, ly, "cell value 2", 10.5, cls="t2"))
    out.append(text(202, ly, "(empty = 0)", 10.5, cls="t3"))
    return svg(W, H, "".join(out), "Space-time diagram of the three-colour automaton for 32 steps, with the sum of each row as a bar")


# ----------------------------------------------------------------------------- graveyard

GRAVE_ROWS = [
    # key in evidence/graveyard.json, sub-key, label, what the axis value counts
    ("ascent_catalan", "first_diff_n", "Pattern-avoiding words = Catalan numbers", "S3-0033"),
    ("sandpile", "first_diff_n", "Sandpile topplings = n/4 + n/16 + ...", "S6-0024"),
    ("rogers_ramanujan_mimic", "first_diff_n", "A gap rule = Rogers-Ramanujan product", "S1-0009"),
    ("rule154", "n", "Rule 154 longest cycle = n x power of 2", "S6-0005"),
    ("goebel", "squares_start_2", "Goebel's sequence stays whole (known)", "S4-0029"),
    ("division_recurrence", "first_noninteger_index", "A division recurrence stays whole", "S4-0038"),
    ("moore", "first_diff_step", "Two life-like rules, same population", "S6-0022"),
    ("goebel", "cubes_start_11", "Cubic Goebel from 11 stays whole", "S4-0030"),
    ("gcd_steps", "first_composite_n", "A gcd rule only ever adds primes", "S4-0026"),
    ("sigma_mod_12", "first_n", "sigma(n) is never 10 mod 12", "S5-0036"),
    ("nested_death", "undefined_at", "A nested recurrence never dies", "S4-0019"),
    ("sigma_of_tau", "n", "sigma(d(n)) is never 5 mod 12", "S5-0044"),
]


def graveyard_figure(_cands=None) -> str:
    d = json.loads((ROOT / "evidence" / "graveyard.json").read_text())["data"]
    rows = [(lab, int(d[k][sub]), lid) for k, sub, lab, lid in GRAVE_ROWS]
    rows.sort(key=lambda r: r[1])
    left, right, top, rh = 292, 96, 30, 26
    W = 760
    H = top + rh * len(rows) + 40
    pw = W - left - right
    lo, hi = 0.0, 14.0                                        # log10 axis

    def X(v):
        return left + pw * (math.log10(v) - lo) / (hi - lo)

    out = [text(left, 14, "Index of the first counterexample (log scale)", 12.5, weight="600")]
    for e in range(0, 15, 2):
        x = left + pw * e / 14
        out.append(f'<line class="grid" x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{top + rh * len(rows)}"/>')
        lab = "1" if e == 0 else ("100" if e == 2 else f"10^{e}")
        out.append(text(x, top + rh * len(rows) + 16, lab, 10.5, "middle", "t2"))
    for i, (lab, v, lid) in enumerate(rows):
        y = top + i * rh + rh / 2
        out.append(text(left - 12, y + 4, lab, 11.5, "end"))
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{X(v):.1f}" y2="{y:.1f}" stroke="var(--s2)" stroke-width="2" stroke-linecap="round"/>')
        out.append(f'<circle cx="{X(v):.1f}" cy="{y:.1f}" r="5" fill="var(--s2)" stroke="var(--surface)" stroke-width="2">'
                   f'<title>{esc(lab)}: first fails at {v:,} (ledger {lid})</title></circle>')
        out.append(text(X(v) + 10, y + 4, f"{v:,}" if v < 10 ** 9 else "8.6 x 10^13", 11, cls="t2"))
    out.append(text(left + pw / 2, H - 6, "every guess below held at every index to the left of its dot", 10.5, "middle", "t3"))
    return ("<figure>" + svg(W, H, "".join(out), "How long each refuted guess held before its first counterexample", 640)
            + "<figcaption>Twelve guesses that passed their discovery range and then failed, placed at the index of the first "
              "counterexample. All twelve are recomputed by <code>verify/graveyard.py</code> and, independently, by "
              "<code>independent/graveyard/</code>. The last one was never going to fall to brute force: the counterexample "
              "was built by hand from the structure of the guess.</figcaption></figure>")


FIGURES = {1: fig_graycode}
import sections  # noqa: E402

EXTRA = {"graveyard_figure": graveyard_figure, **sections.EXTRA}
