import sys
sys.path.insert(0, '.')
from hunter.prior_art import oeis
C='S4-0002'
for q in sys.argv[1:]:
    r=oeis.search(q,candidate=C,note='debunk sqrt2nest keyword')
    print('#'*8, repr(q), 'qid',r['qid'],'count',r['count'],'err',r['error'])
    for o in r['results'][:25]:
        print('  ',o['number'],o['name'][:150])
