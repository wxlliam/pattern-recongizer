"""Cross-family matching: CA sequences vs sandpile/rotor vs ring statistics, up to the transform menu."""
import sys, json; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from hunter.detect import match
from scan_ring import load
D='areas/automata/data/'
S={}
for f in ('seq1d_400.json','seq2d_130.json','seqpile.json'):
    S.update(json.load(open(D+f)))
S.update(load())
# keep one representative per distinct sequence within a family; family = prefix
def fam(k):
    if k.startswith('eca'): return 'eca'
    if k.startswith('tot3c'): return 'tot3c'
    if k.startswith('tot2r2'): return 'tot2r2'
    if k.startswith('lin'): return 'lin'
    if k.startswith('ring'): return 'ring'
    if k.startswith('pile') or k.startswith('rotor'): return 'pile'
    return '2d'
reps={}
for k,s in S.items():
    s=s[:60]
    if match.is_boring(s): continue
    reps.setdefault((fam(k),tuple(s)),k)
seqs={k:list(t) for (f,t),k in reps.items()}
print(len(seqs),"distinct (family, sequence) pairs")
# equal across families
by=dict()
for (f,t),k in reps.items(): by.setdefault(t[:20],[]).append((f,k))
n=0
for t,l in by.items():
    fs={f for f,_ in l}
    if len(fs)>1:
        n+=1; print("EQ20", sorted(l)[:6], list(t[:12]))
hits=match.cross_match(seqs,min_terms=14)
seen=set()
for h in sorted(hits,key=lambda h:-h['surplus_bits']):
    if fam(h['a'])==fam(h['b']): continue
    key=(h['a'],h['b'],h['transform'])
    if key in seen: continue
    seen.add(key)
    print("X", h['a'], h['a_offset'], h['b'], h['transform'], h['terms'], round(h['surplus_bits'],1))
