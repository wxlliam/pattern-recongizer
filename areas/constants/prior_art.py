import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis, arxiv
which = sys.argv[1]
out = {}
if which == "names":
    for pat, c in [(r"l(u|ue)roth", 'S7-0006'), (r"pierce expansion of (sqrt|square)", 'S7-0016'), (r"pierce expansion", 'S7-0008'),
                   (r"engel expansion of (sqrt|square)", 'S7-0017'), (r"fermat numbers.*reciprocal|reciprocals? of (the )?fermat", 'S7-0010'), (r"cahen", 'S7-0014')]:
        r = oeis.names_search(pat, limit=40, candidate=c)
        out['names:' + pat] = {'qid': r['qid'], 'hits': r['hits'][:40]}
        print(pat, r['qid'], len(r['hits']))
        for a, n in r['hits'][:12]: print('    ', a, n[:110])
else:
    qs = json.loads(sys.argv[2])
    for q, c in qs:
        r = arxiv.search(q, max_results=8, candidate=c)
        out['arxiv:' + q] = {'qid': r['qid'], 'err': r['error'], 'hits': [(x['id'], x['title'], x['year']) for x in r['results']]}
        print(q, r['qid'], r['error'])
        for x in r['results']: print('    ', x['id'], x['year'], x['title'][:110])
p = Path(__file__).resolve().parent / 'data' / 'prior_art.jsonl'
with open(p, 'a') as fh: fh.write(json.dumps(out) + "\n")
