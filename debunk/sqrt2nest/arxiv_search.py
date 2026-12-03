import sys
sys.path.insert(0, '.')
from hunter.prior_art import arxiv
C='S4-0002'
for q in sys.argv[1:]:
    r=arxiv.search(q,max_results=12,candidate=C,note='debunk sqrt2nest')
    print('#'*8, q, 'qid', r['qid'], 'n', len(r['results']), 'err', r['error'])
    for o in r['results']:
        print('  ',o['id'],o['year'],o['title'][:110],'|',', '.join(o['authors'][:3]))
