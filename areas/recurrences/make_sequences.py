"""Write areas/recurrences/sequences.jsonl for the cross-area matching pass."""
import sys, json
from math import gcd
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1])); sys.path.insert(0, str(HERE))
from hunter.detect.match import is_boring
sys.set_int_max_str_digits(0)
out, seen = [], set()
def put(name, desc, offset, terms):
    terms = [int(t) for t in terms][:60]
    while terms and abs(terms[-1]) > 10**60: terms.pop()
    key = tuple(terms)
    if len(terms) < 12 or is_boring(terms) or key in seen: return
    seen.add(key); out.append(dict(name=name, desc=desc, offset=offset, terms=terms))

def describe(tag):
    parts = tag.split("|"); kind = parts[0]; ic = parts[-1].replace(".", ","); conv = parts[-2]
    pairs = [tuple(map(int, p.split(","))) for p in parts[1:-2]]
    def arg(s, p): return f"a(n-{s}-a(n-{p}))" if s else f"a(n-a(n-{p}))"
    if kind == "C2":
        (s, i), (t, j) = pairs
        rhs = (f"a(a(n-{i})-{s})" if s else f"a(a(n-{i}))") + " + " + arg(t, j)
    else:
        rhs = " + ".join(arg(s, p) for s, p in pairs)
    c = "" if conv == "c0" else " with a(m) = 0 for m <= 0"
    return f"a(1..)={ic}; a(n) = {rhs}{c}"

for r in json.load(open(HERE / "data/nested_classified.json")):
    if r["diff_period"]: continue
    put("S4-nest:" + r["tags"][0], describe(r["tags"][0]), 1, r["terms"])

def F(r, N):
    f = [0] * (N + 1)
    for n in range(1, N + 1):
        x = n - 1
        for _ in range(r): x = f[x]
        f[n] = n - x
    return f
for r in range(2, 9):
    b = [0] + list(range(1, r + 1))
    for n in range(r + 1, 70): b.append(b[b[n - 2]] + b[n - 1 - b[n - 2]])
    put(f"S4-flip-b{r}", f"b(i)=i for i<={r}; b(n) = b(b(n-2)) + b(n-1-b(n-2)); equals flipF_{r}(n+2)-1 (mirrored Hofstadter tree, S4-0001)", 1, b[1:61])
    put(f"S4-flip-a{r}", f"a(1..{r})=1; a(n) = a(a(n-2)) + a(n-1-a(n-1)); equals n+1-b_{r}(n)", 1, [n + 1 - b[n] for n in range(1, 61)])
    put(f"S4-flipF{r}", f"parent function of the left-right mirrored tree of F_{r}(n) = n - F_{r}^({r})(n-1), nodes relabelled level by level", 1, [1, 1] + [b[n] + 1 for n in range(1, 59)])
    put(f"S4-F{r}", f"F(0)=0, F(n) = n - F^({r})(n-1) ({r}-fold iterate)", 0, F(r, 60)[:60])
for j in range(1, 8):
    a = [0] + [1] * (j + 1)
    for n in range(j + 2, 70): a.append(a[n - a[n - j]] + a[n - j - a[n - j - 1]])
    put(f"S4-J{j}", f"a(1..{j+1})=1; a(n) = a(n-a(n-{j})) + a(n-{j}-a(n-{j+1}))", 1, a[1:61])
a = [0, 2, 2, 2]
for n in range(4, 70): a.append(a[a[n - 3]] + a[n - 1 - a[n - 2]])
put("S4-sqrt2", "a(1..3)=2; a(n) = a(a(n-3)) + a(n-1-a(n-2)); equals 2*(n - floor(n/sqrt 2))", 1, a[1:61])

VAR = {"v0": "a(n)=a(n-1)+gcd(n+c,a(n-1))", "v1": "a(n)=a(n-1)+gcd(n^2+c,a(n-1))", "v2": "a(n)=a(n-1)+gcd(n,a(n-2))", "v3": "a(n)=a(n-1)+gcd(n(n+1)/2+c,a(n-1))",
       "v4": "a(n)=a(n-1)+gcd(2n-1+c,a(n-1))", "v5": "a(n)=a(n-1)+gcd(n,a(n-1)+c)", "v6": "a(n)=a(n-1)+gcd(n,a(n-1))+c", "v7": "a(n)=a(n-1)+gcd(n^3+c,a(n-1))"}
for line in open(HERE / "data/rowland_1e4.txt"):
    p = line.rstrip("\n").split(";")
    if len(p) != 8: continue
    v, c, a1 = p[0].split("|")
    terms = [int(x) for x in p[5].split(",") if x]
    put("S4-gcd:" + p[0], f"{VAR[v]} with c={c[1:]}, initial value(s) a(1..)={a1[1:].replace('.', ',')}", 1, terms)
    steps = [int(x.split(":")[1]) for x in p[3].split(",") if x]
    put("S4-gcdsteps:" + p[0], f"successive steps different from 1 of: {VAR[v]} with c={c[1:]}, a(1..)={a1[1:].replace('.', ',')}", 1, steps)
d = json.load(open(HERE / "data/division_grid.json"))
for i, s in enumerate(d["somos"]):
    if s["fail"] is None and s["maxbits"] > 8:
        put(f"S4-div{i}", f"{s['name']} (u=x(n-1), v=x(n-2), w=x(n-3)), x(0..)={','.join(map(str, s['init']))}; integral for all {s['n_terms']} computed terms", 0, [int(t) for t in s["terms"]])
for m in range(2, 10):
    put(f"S4-goebel-fail-m{m}", f"first n with x(n) not an integer, where x(1)=a, n*x(n) = (n-1)*x(n-1) + x(n-1)^{m}; indexed by a = 2..30", 2,
        [g["fail"] for g in d["goebel"] if g["fam"] == "G1" and g["m"] == m])
with open(HERE / "sequences.jsonl", "w") as f:
    for o in out: f.write(json.dumps(o) + "\n")
print(len(out), "sequences written")
