"""Wave-2 helpers (S3-patterns): pattern parsing, symmetry canonicalisation that preserves cycle type, running cyc2."""
import itertools, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STATS = ["all","cyc","der","invol","totfix","totcyc","totexc","sq","inv","ord3","maxord",
         "fix1","fix2","issq","even","fpfinv","tot2cyc","cyc2","ord4"]
def parse(s):
    vals, adj, gap = [], [], False
    for ch in s:
        if ch == "-": gap = True; continue
        if vals: adj.append(not gap)
        vals.append(int(ch)); gap = False
    return tuple(vals), tuple(adj)
def fmt(p):
    s = str(p[0][0])
    for v, a in zip(p[0][1:], p[1]): s += ("" if a else "-") + str(v)
    return s
def rc(p):
    k = len(p[0]); return (tuple(k + 1 - v for v in reversed(p[0])), tuple(reversed(p[1])))
def inv(p):
    out = [0] * len(p[0])
    for i, x in enumerate(p[0]): out[x - 1] = i + 1
    return (tuple(out), p[1])
def canon(pats):
    """canonical representative under the symmetries that preserve cycle type and send the class to a class of the
    same kind: reverse-complement always; inverse (and inverse o rc) only when every pattern is classical."""
    ps = [parse(x) if isinstance(x, str) else x for x in pats]
    maps = [lambda p: p, rc]
    if all(not any(a) for _, a in ps): maps += [inv, lambda p: inv(rc(p))]
    return min(tuple(sorted(fmt(m(p)) for p in ps)) for m in maps)
def full_canon(pats):
    """canonical representative under the full symmetry group for the plain class size (reverse, complement, + inverse if classical)"""
    ps = [parse(x) if isinstance(x, str) else x for x in pats]
    rev = lambda p: (tuple(reversed(p[0])), tuple(reversed(p[1])))
    comp = lambda p: (tuple(len(p[0]) + 1 - v for v in p[0]), p[1])
    maps = [lambda p: p, rev, comp, rc]
    if all(not any(a) for _, a in ps): maps += [inv, lambda p: inv(rev(p)), lambda p: inv(comp(p)), lambda p: inv(rc(p))]
    return min(tuple(sorted(fmt(m(p)) for p in ps)) for m in maps)
def run(jobs):
    """jobs: list of 'N NSQ pat pat ...' lines -> dict name -> terms"""
    exe = HERE / "cyc2"
    if not exe.exists() or exe.stat().st_mtime < (HERE / "cyc2.c").stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "cyc2.c")], check=True)
    out = subprocess.run([str(exe)], input="\n".join(jobs) + "\n", capture_output=True, text=True, check=True).stdout
    d = {}
    for line in out.splitlines():
        if ": " not in line: continue          # statistics switched off for this job (NSQ = 0) print an empty row
        name, t = line.split(": ")
        d[name] = [int(x) for x in t.split(",")]
    return d
def load(files=None):
    seqs = {}
    for f in (files or sorted((HERE / "data").glob("raw_*.txt"))):
        for line in Path(f).read_text().splitlines():
            if ": " not in line: continue
            name, t = line.split(": ")
            v = [int(x) for x in t.split(",")]
            if len(v) > len(seqs.get(name, [])): seqs[name] = v
    return seqs
# ---- independent pure-Python brute force (shares no code with cyc2.c)
def contains(w, pat):
    vals, adj = pat
    k, n = len(vals), len(w)
    def go(idx, pos):
        if idx == k: return True
        rng = [pos[-1] + 1] if (idx > 0 and adj[idx - 1]) else range(pos[-1] + 1 if idx else 0, n)
        for i in rng:
            if i >= n: continue
            if all((w[i] < w[pos[j]]) == (vals[idx] < vals[j]) for j in range(idx)):
                if go(idx + 1, pos + [i]): return True
        return False
    return go(0, [])
def brute_class(n, pats):
    ps = [parse(x) for x in pats]
    for w in itertools.permutations(range(n)):
        if not any(contains(w, p) for p in ps): yield w
def cycle_type(w):
    seen, out = set(), []
    for i in range(len(w)):
        if i not in seen:
            l, j = 0, i
            while j not in seen: seen.add(j); j = w[j]; l += 1
            out.append(l)
    return sorted(out)
