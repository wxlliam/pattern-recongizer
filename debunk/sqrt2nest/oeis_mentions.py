import sys, re
sys.path.insert(0, '.')
from hunter.prior_art import oeis
C='S4-0002'
pat=re.compile(r'a\(a\(|a\(n ?- ?a\(|a\(n ?- ?\d ?- ?a\(|nested|Hofstadter|meta-Fib|Conway|Mallows|Golomb', re.I)
for A in sys.argv[1:]:
    e=oeis.entry(A,candidate=C)
    if e is None: print(A,'NOT FETCHED'); continue
    lines=[l for l in (e['name']+'\n'+e['text']).split('\n') if pat.search(l)]
    print(A, '|', e['name'][:100], '| nested-recurrence lines:', len(lines))
    for l in lines[:8]: print('      ', l[:260])
