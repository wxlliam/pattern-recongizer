import sys, re
sys.path.insert(0, '.')
from hunter.prior_art import oeis
C='S4-0002'
words=['a(a(','recurrence','nested','Hofstadter','meta','Conway','Mallows','Cloitre','sqrt(2)','a(n-1-a','a(n-a(']
for A in sys.argv[1:]:
    e=oeis.entry(A,candidate=C)
    if e is None: print(A,'NOT FETCHED'); continue
    print('='*100); print(A, e['name']); print(e['data'][:120])
    print(e['text'])
