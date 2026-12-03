"""OEIS local lookup of simple affine variants of structured sequences that had no direct hit."""
import sys, json, re; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from hunter.prior_art import oeis
D = 'areas/automata/data/'
S = {}
for f in ('seq1d_400.json','seq2d_130.json','seqpile.json'):
    S.update(json.load(open(D+f)))
names = []
for f in ('scan_tot3c.txt','scan_tot2r2.txt','scan_2d.txt','scan_pile.txt'):
    for line in open(D+f):
        if line.startswith('    same') or re.search(r'A\d{6}', line): continue
        m = re.match(r"(\S+) .*\['(2reg|3reg|cfin|poly)", line)
        if m: names.append(m.group(1))
print(len(names), "structured sequences without direct hit")
def variants(s):
    yield "a-1", [x-1 for x in s]
    yield "a+1", [x+1 for x in s]
    if all((x-1) % 2 == 0 for x in s): yield "(a-1)/2", [(x-1)//2 for x in s]
    if all((x+1) % 2 == 0 for x in s): yield "(a+1)/2", [(x+1)//2 for x in s]
    for d in (2,3,4,6,8):
        if all(x % d == 0 for x in s[1:]): yield f"a/{d} (from n=1)", [x//d for x in s[1:]]
    yield "diff", [s[i+1]-s[i] for i in range(len(s)-1)]
    ps=[]; t=0
    for x in s: t+=x; ps.append(t)
    yield "psum", ps
for nm in names:
    s = S[nm][:26]
    for vn, v in variants(s):
        if len(set(v)) < 5: continue
        h = oeis.lookup_local(v, candidate="S6-scan", note=f"{nm} variant {vn}")['hits']
        if h: print(nm, "|", vn, "|", [(a, n[:70], w) for a, n, w in h[:3]], flush=True)
