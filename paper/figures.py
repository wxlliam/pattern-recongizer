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


# ----------------------------------------------------------------------------- claim 2

def _bin(e: int) -> str:
    return "var(--seq1)" if e == 1 else "var(--seq2)" if e == 2 else "var(--seq3)" if e <= 4 else "var(--seq4)" if e <= 8 else "var(--seq5)"


def fig_delannoy(ev: dict) -> str:
    fam = ev["data"]["families"]["a"]
    facs = fam["factors"]
    nmax = len(facs)
    primes = sorted({p for f in facs for p, _ in f})
    cw, ch, top, left = 19, 12, 50, 62
    W, H = 760, top + nmax * ch + 56
    out = [text(8, 16, "Which primes divide the determinant (first table)", 12.5, weight="600"),
           text(8, 40, "size n", 10.5, cls="t2")]
    for j, p in enumerate(primes):
        out.append(text(left + j * cw + cw / 2, top - 6, p, 9.5, "middle", "t2"))
    for i, f in enumerate(facs):
        n = i + 1
        y = top + i * ch
        if n in (1, 4, 8, 12, 16, 20, 24):
            out.append(text(left - 8, y + ch - 2.5, n, 10.5, "end", "t2"))
        for p, e in f:
            j = primes.index(p)
            out.append(f'<rect x="{left + j * cw + 1}" y="{y + 1}" width="{cw - 2}" height="{ch - 2}" rx="2" fill="{_bin(e)}">'
                       f'<title>n = {n}: {p}^{e} divides the determinant</title></rect>')
    # staircase: the primes below 4n
    pts = []
    for i in range(nmax):
        k = sum(1 for p in primes if p < 4 * (i + 1))
        x = left + k * cw
        pts += [(x, top + i * ch), (x, top + (i + 1) * ch)]
    out.append('<polyline fill="none" stroke="var(--ink3)" stroke-width="1" stroke-dasharray="3 3" points="'
               + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>')
    out.append(text(left + 15 * cw, top + 9 * ch, "no prime of size 4n or more", 10.5, cls="t3"))
    out.append(text(left + 15 * cw, top + 9 * ch + 13, "ever appears (dashed line)", 10.5, cls="t3"))
    ly = top + nmax * ch + 22
    out.append(text(8, ly, "exponent", 10.5, cls="t2"))
    x = 66
    for lab, e in (("1", 1), ("2", 2), ("3-4", 3), ("5-8", 5), ("9+", 9)):
        out.append(f'<rect x="{x}" y="{ly - 9}" width="14" height="10" rx="2" fill="{_bin(e)}"/>')
        out.append(text(x + 18, ly, lab, 10.5, cls="t2"))
        x += 30 + 7 * len(lab)
    bx, bw = 556, 150
    dig = fam["digits"][:nmax]
    dmax = 200
    out.append(text(bx, 16, "Digits in the determinant", 12.5, weight="600"))
    for tick in (0, 100, 200):
        xx = bx + bw * tick / dmax
        out.append(f'<line class="grid" x1="{xx:.1f}" y1="{top - 4}" x2="{xx:.1f}" y2="{top + nmax * ch + 2}"/>')
        out.append(text(xx, top + nmax * ch + 16, tick, 10.5, "middle", "t2"))
    for i, dg in enumerate(dig):
        out.append(hbar(bx, top + i * ch + 2, bw * dg / dmax, ch - 4, "var(--s1)", f"n = {i + 1}: the determinant has {dg} digits"))
    out.append(text(bx + bw * dig[-1] / dmax + 5, top + (nmax - 1) * ch + ch - 2.5, dig[-1], 10.5, cls="t2"))
    return svg(W, H, "".join(out), "Prime factorisation of the first Delannoy determinant for sizes 1 to 24, and its number of digits")


# ----------------------------------------------------------------------------- claim 3

def _layout_graph(f: list[int]):
    """Components of a functional graph: returns list of (cycle nodes, children map)."""
    size = len(f)
    pre = {x: [] for x in range(size)}
    for x, y in enumerate(f):
        pre[y].append(x)
    alive = set(range(size))
    while True:
        nxt = {f[x] for x in alive}
        if nxt == alive:
            break
        alive = nxt
    comps, seen = [], set()
    for s in sorted(alive):
        if s in seen:
            continue
        cyc, t = [], s
        while t not in seen:
            seen.add(t)
            cyc.append(t)
            t = f[t]
        comps.append(cyc)
    kids = {x: sorted(y for y in pre[x] if y not in alive) for x in range(size)}
    return comps, kids, alive, pre


def _state_diagram(f: list[int], n: int, x0: float, y0: float, width: float, uid: str):
    comps, kids, alive, pre = _layout_graph(f)

    def w(x):                       # width of the tree hanging on x, in slots
        return max(1, sum(w(k) for k in kids[x]))

    def depth(x):
        return 1 + max((depth(k) for k in kids[x]), default=0)

    comps.sort(key=lambda c: (-max(depth(x) for x in c), -len(c), -sum(w(x) for x in c)))
    slot, lev, r = 13.0, 17.0, 4.2
    # break the components into rows, then give each row only the height it needs
    rows, cur, used = [], [], 0.0
    for cyc in comps:
        cw_ = sum(w(x) for x in cyc) * slot + 9
        if cur and used + cw_ > width:
            rows.append(cur)
            cur, used = [], 0.0
        cur.append((cyc, cw_))
        used += cw_
    rows.append(cur)
    out, row_y = [], y0
    placed = []
    for row in rows:
        levels = max(depth(x) for cyc, _ in row for x in cyc)
        base_row = row_y + lev * (levels - 1) + 6
        cx = x0
        for cyc, cw_ in row:
            placed.append((cyc, cx, base_row))
            cx += cw_
        row_y = base_row + 24
    for cyc, cx, base in placed:
        pos = {}

        def place(x, left, level):
            ww = w(x) * slot
            pos[x] = (left + ww / 2, base - level * lev)
            l = left
            for k in kids[x]:
                place(k, l, level + 1)
                l += w(k) * slot

        l = cx
        for x in cyc:
            place(x, l, 0)
            l += w(x) * slot
        # edges
        for x, (px, py) in pos.items():
            if x in alive:
                continue
            qx, qy = pos[f[x]]
            out.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{qx:.1f}" y2="{qy:.1f}" stroke="var(--ink3)" stroke-width="1.2"/>')
        if len(cyc) == 1:
            px, py = pos[cyc[0]]
            out.append(f'<circle cx="{px:.1f}" cy="{py + 6.5:.1f}" r="4.6" fill="none" stroke="var(--ink3)" stroke-width="1.2"/>')
        else:
            for a, b in zip(cyc, cyc[1:] + cyc[:1]):
                (ax, ay), (bx_, by) = pos[a], pos[b]
                mx, bend = (ax + bx_) / 2, (7 if ax < bx_ else -7)
                out.append(f'<path d="M{ax:.1f},{ay:.1f} Q{mx:.1f},{ay + bend:.1f} {bx_:.1f},{by:.1f}" fill="none" stroke="var(--ink3)" stroke-width="1.2"/>')
        for x, (px, py) in pos.items():
            bits = "".join(str((x >> i) & 1) for i in range(n))
            if x in alive:
                kind, style = "returns forever", 'fill="var(--s1)" stroke="var(--surface)" stroke-width="1.5"'
            elif not pre[x]:
                kind, style = "never reached", 'fill="var(--surface)" stroke="var(--s2)" stroke-width="2"'
            else:
                kind, style = "passed through once", 'fill="var(--s2)" stroke="var(--surface)" stroke-width="1.5"'
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" {style}><title>state {bits}: {kind}</title></circle>')
    return "".join(out), row_y


def fig_autocorr(ev: dict) -> str:
    ex = ev["data"]["example_n6"]
    W = 760
    out = []
    bottom = 0
    for k, (B, x0) in enumerate((("100", 10), ("110", 395))):
        body, yb = _state_diagram(ex[B]["map"], 6, x0, 34, 355, B)
        out.append(text(x0, 16, f"Pattern {B} on a ring of 6 lamps", 12.5, weight="600"))
        out.append(body)
        bottom = max(bottom, yb)
        c = ex[B]
        cyc = ", ".join(f"{cnt} of length {l}" for l, cnt in c["cycles"])
        out.append(text(x0, bottom + 4, f"never reached: {c['leaves']} \u00b7 returning: {c['recurrent']} \u00b7 cycles: {cyc}", 10.5, cls="t2"))
    ly = bottom + 30
    out.append(f'<circle cx="16" cy="{ly - 4}" r="4.2" fill="var(--s1)"/>')
    out.append(text(26, ly, "state that returns forever (on a cycle)", 10.5, cls="t2"))
    out.append(f'<circle cx="262" cy="{ly - 4}" r="4.2" fill="var(--s2)"/>')
    out.append(text(272, ly, "state passed through once", 10.5, cls="t2"))
    out.append(f'<circle cx="436" cy="{ly - 4}" r="3.6" fill="var(--surface)" stroke="var(--s2)" stroke-width="2"/>')
    out.append(text(446, ly, "state never reached (no predecessor)", 10.5, cls="t2"))
    return svg(W, ly + 12, "".join(out), "State diagrams of the flip maps for the patterns 100 and 110 on a ring of six cells")


# ----------------------------------------------------------------------------- claim 4

def fig_involutions(ev: dict) -> str:
    ex = ev["data"]["examples_n4"]
    W, cw, chh = 760, 148, 128
    defs = ('<defs><marker id="ah-g" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            '<path d="M0,0.8 L7.2,4 L0,7.2 Z" fill="var(--ink3)"/></marker>'
            '<marker id="ah-b" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            '<path d="M0,0.8 L7.2,4 L0,7.2 Z" fill="var(--s1)"/></marker></defs>')
    out = [defs, text(8, 16, "The ten self-inverse shuffles of four cards, with the brackets rubbed out", 12.5, weight="600")]
    pts = [(-22, -22), (22, -22), (22, 22), (-22, 22)]               # positions of 1, 2, 3, 4 (clockwise)
    for idx, e in enumerate(ex):
        cx0 = 10 + (idx % 5) * cw
        cy0 = 30 + (idx // 5) * chh
        one = e["single_cycle"]
        col, mk = ("var(--s1)", "ah-b") if one else ("var(--ink3)", "ah-g")
        out.append(f'<rect x="{cx0}" y="{cy0}" width="{cw - 10}" height="{chh - 10}" rx="6" fill="var(--surface)" '
                   f'stroke="{"var(--s1)" if one else "var(--rule)"}" stroke-width="{2 if one else 1}"/>')
        out.append(text(cx0 + 10, cy0 + 19, e["cycles"], 11.5))
        out.append(text(cx0 + 10, cy0 + 36, "word " + " ".join(e["word"]), 11, cls="t2"))
        ox, oy = cx0 + (cw - 10) / 2, cy0 + 78
        w = [int(ch) for ch in e["word"]]
        for i in range(4):
            j = w[i] - 1
            ax, ay = ox + pts[i][0], oy + pts[i][1]
            if j == i:
                sx = ax + (9 if pts[i][0] > 0 else -9)
                out.append(f'<circle cx="{sx:.1f}" cy="{ay:.1f}" r="5.5" fill="none" stroke="{col}" stroke-width="1.4"/>')
                continue
            bx_, by = ox + pts[j][0], oy + pts[j][1]
            dx, dy = bx_ - ax, by - ay
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            nx, ny = -uy, ux
            sxp, syp = ax + ux * 7, ay + uy * 7
            exx, eyy = bx_ - ux * 8, by - uy * 8
            mx, my = (sxp + exx) / 2 + nx * 7, (syp + eyy) / 2 + ny * 7
            out.append(f'<path d="M{sxp:.1f},{syp:.1f} Q{mx:.1f},{my:.1f} {exx:.1f},{eyy:.1f}" fill="none" stroke="{col}" '
                       f'stroke-width="1.5" marker-end="url(#{mk})"/>')
        for i in range(4):
            ax, ay = ox + pts[i][0], oy + pts[i][1]
            out.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="7" fill="var(--surface)" stroke="{col}" stroke-width="1.4"/>')
            out.append(text(ax, ay + 3.6, i + 1, 9.5, "middle"))
        if one:
            out.append(text(cx0 + cw - 18, cy0 + 36, "one loop", 10.5, "end", weight="600"))
    ly = 30 + 2 * chh + 12
    out.append(f'<rect x="10" y="{ly - 10}" width="16" height="11" rx="3" fill="var(--surface)" stroke="var(--s1)" stroke-width="2"/>')
    out.append(text(32, ly, "the word sends 1 through all four positions in one loop", 10.5, cls="t2"))
    out.append(f'<rect x="350" y="{ly - 10}" width="16" height="11" rx="3" fill="var(--surface)" stroke="var(--rule)" stroke-width="1"/>')
    out.append(text(372, ly, "the word breaks into several loops", 10.5, cls="t2"))
    return svg(W, ly + 10, "".join(out), "The ten involutions of four elements, the words obtained by erasing parentheses, and which words are single cycles")


# ----------------------------------------------------------------------------- claim 5

def fig_fixedpoints(ev: dict) -> str:
    d = ev["data"]
    sib = d["siblings"]
    ns = d["N_siblings"]
    series = [("this lemma: exactly 1", "132", "var(--s1)"),
              ("middle-high-low forbidden", "231", "var(--s2)"),
              ("three rising forbidden", "123", "var(--s3)")]
    W, H, left, right, top, bot = 760, 340, 52, 250, 58, 40
    pw, ph = W - left - right, H - top - bot
    ymax = 2.0

    def X(n):
        return left + pw * (n - 1) / (ns - 1)

    def Y(v):
        return top + ph * (1 - v / ymax)

    out = [text(8, 16, "Average number of fixed points, by size of the shuffle", 12.5, weight="600")]
    for v in (0, 0.5, 1, 1.5, 2):
        out.append(f'<line class="grid" x1="{left}" y1="{Y(v):.1f}" x2="{left + pw}" y2="{Y(v):.1f}"/>')
        out.append(text(left - 8, Y(v) + 4, f"{v:g}", 10.5, "end", "t2"))
    for n in range(1, ns + 1):
        out.append(text(X(n), top + ph + 16, n, 10.5, "middle", "t2"))
    out.append(text(left + pw / 2, H - 6, "number of cards n", 10.5, "middle", "t2"))
    for lab, key, col in series:
        vals = [sib[key]["fixed"][i] / sib[key]["count"][i] for i in range(ns)]
        out.append(f'<polyline fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" points="'
                   + " ".join(f"{X(i + 1):.1f},{Y(v):.1f}" for i, v in enumerate(vals)) + '"/>')
        for i, v in enumerate(vals):
            out.append(f'<circle cx="{X(i + 1):.1f}" cy="{Y(v):.1f}" r="4" fill="{col}" stroke="var(--surface)" stroke-width="2">'
                       f'<title>n = {i + 1}: {sib[key]["fixed"][i]:,} fixed points in {sib[key]["count"][i]:,} shuffles = {v:.3f}</title></circle>')
        out.append(text(X(ns) + 12, Y(vals[-1]) + 4, lab.split(":")[0], 11))
        out.append(text(X(ns) + 12, Y(vals[-1]) + 18, f"{sib[key]['fixed'][-1]:,} / {sib[key]['count'][-1]:,} at n = {ns}", 10.5, cls="t2"))
    lx = 8
    for lab, key, col in series:
        out.append(f'<line x1="{lx}" y1="34" x2="{lx + 16}" y2="34" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')
        short = {"132": "low-high-middle forbidden (this lemma)", "231": "middle-high-low forbidden", "123": "three rising forbidden"}[key]
        out.append(text(lx + 22, 38, short, 10.5, cls="t2"))
        lx += 40 + 5.6 * len(short)
    return svg(W, H, "".join(out), "Average number of fixed points in three classes of permutations for sizes 1 to 12")


# ----------------------------------------------------------------------------- claim 6

def fig_ascent(ev: dict) -> str:
    d = ev["data"]
    seqs, tabs = d["sequences_n4"], d["tableaux_n4"]
    W = 760
    out = [text(8, 16, "The ten allowed words of length 4", 12.5, weight="600"),
           text(398, 16, "The ten ways to fill four boxes", 12.5, weight="600")]
    cwid, chh = 70, 96
    for idx, s in enumerate(seqs):
        x0 = 8 + (idx % 5) * cwid
        y0 = 30 + (idx // 5) * chh
        base = y0 + 58
        for i, ch in enumerate(s):
            h = 8 + 14 * int(ch)
            x = x0 + 4 + i * 13
            out.append(f'<path d="M{x},{base} V{base - h + 3} Q{x},{base - h} {x + 3},{base - h} H{x + 8} Q{x + 11},{base - h} {x + 11},{base - h + 3} V{base} Z" '
                       f'fill="var(--s1)"><title>word {s}: letter {i + 1} is {ch}</title></path>')
            out.append(text(x + 5.5, base + 14, ch, 10.5, "middle", "t2"))
        out.append(f'<line class="axis" x1="{x0 + 2}" y1="{base + .5}" x2="{x0 + 58}" y2="{base + .5}"/>')
    box = 14
    for idx, t in enumerate(tabs):
        x0 = 398 + (idx % 5) * cwid
        y0 = 30 + (idx // 5) * chh + 8
        for r, row in enumerate(t.split("/")):
            for c, ch in enumerate(row):
                out.append(f'<rect x="{x0 + c * box}" y="{y0 + r * box}" width="{box}" height="{box}" fill="var(--surface)" stroke="var(--ink3)" stroke-width="1"/>')
                out.append(text(x0 + c * box + box / 2, y0 + r * box + box - 3.5, ch, 9.5, "middle"))
    out.append(f'<line class="axis" x1="378" y1="26" x2="378" y2="{30 + 2 * chh - 12}"/>')
    return svg(W, 30 + 2 * chh, "".join(out), "The ten ascent sequences of length four that obey both rules, and the ten standard Young tableaux with four cells")


# ----------------------------------------------------------------------------- claim 7

KNOWN_TRIANGLES = {("2", "1"), ("1", "1/4"), ("2/3", "1/9"), ("3", "2")}       # in print: Sun-Tauraso, Sun


def fig_triangles(ev: dict) -> str:
    from fractions import Fraction
    pairs = ev["data"]["pairs"]
    W, cwid, chh = 760, 125, 132
    out = [text(8, 16, "The twelve triangles: sides 1, √u, √v, every angle a whole fraction of a turn", 12.5, weight="600")]
    for idx, pr in enumerate(pairs):
        b, c = float(Fraction(pr["b"])), float(Fraction(pr["c"]))
        disc = math.sqrt(max(b * b - 4 * c, 0.0))
        u, v = (b + disc) / 2, (b - disc) / 2
        A, Bs = math.sqrt(u), math.sqrt(v)                      # sides opposite the two base angles; base = 1
        # base from (0,0) to (1,0); apex at distance Bs from the left end and A from the right end
        px = (1 + Bs * Bs - A * A) / 2
        py = math.sqrt(max(Bs * Bs - px * px, 0.0))
        xs = [0.0, 1.0, px]
        wd, ht = max(xs) - min(xs), py
        sc = min(92 / wd, 58 / ht)
        x0 = 8 + (idx % 6) * cwid
        y0 = 30 + (idx // 6) * chh
        ox = x0 + (cwid - 14 - wd * sc) / 2 - min(xs) * sc
        oy = y0 + 70
        known = (pr["b"], pr["c"]) in KNOWN_TRIANGLES
        style = ('fill="none" stroke="var(--ink3)" stroke-width="1.5" stroke-dasharray="4 3"' if known
                 else 'fill="var(--seq1)" stroke="var(--s1)" stroke-width="1.5"')
        angs = sorted(round(math.degrees(a), 1) for a in (
            math.acos(max(-1, min(1, (1 + Bs * Bs - A * A) / (2 * Bs)))),
            math.acos(max(-1, min(1, (1 + A * A - Bs * Bs) / (2 * A)))),
            math.acos(max(-1, min(1, (A * A + Bs * Bs - 1) / (2 * A * Bs))))))
        alab = ", ".join(f"{a:g}°" for a in angs)
        out.append(f'<path d="M{ox:.1f},{oy:.1f} L{ox + sc:.1f},{oy:.1f} L{ox + px * sc:.1f},{oy - py * sc:.1f} Z" {style} stroke-linejoin="round">'
                   f'<title>b = {pr["b"]}, c = {pr["c"]}: angles {alab}; the sum is {"+1" if pr["legendre_first"][0] == 1 else "-1"} mod 25 at p = 5</title></path>')
        out.append(text(x0 + (cwid - 14) / 2, oy + 18, f"b = {pr['b']},  c = {pr['c']}", 11, "middle"))
        out.append(text(x0 + (cwid - 14) / 2, oy + 33, alab, 10.5, "middle", "t2"))
    ly = 30 + 2 * chh + 6
    out.append(f'<rect x="10" y="{ly - 10}" width="16" height="11" rx="2" fill="var(--seq1)" stroke="var(--s1)" stroke-width="1.5"/>')
    out.append(text(32, ly, "congruence not found in print", 10.5, cls="t2"))
    out.append(f'<rect x="230" y="{ly - 10}" width="16" height="11" rx="2" fill="none" stroke="var(--ink3)" stroke-width="1.5" stroke-dasharray="4 3"/>')
    out.append(text(252, ly, "congruence already published (Sun; Sun and Tauraso)", 10.5, cls="t2"))
    return svg(W, ly + 10, "".join(out), "The twelve triangles with sides 1, root u, root v whose angles are rational multiples of pi and for which u+v and uv are rational")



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


FIGURES = {1: fig_graycode, 2: fig_delannoy, 3: fig_autocorr, 4: fig_involutions, 5: fig_fixedpoints,
           6: fig_ascent, 7: fig_triangles}
import sections  # noqa: E402

EXTRA = {"graveyard_figure": graveyard_figure, **sections.EXTRA}
