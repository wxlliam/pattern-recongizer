import sys, json
sys.path.insert(0, '.')
from hunter.prior_art import oeis
C = 'S3-0051'
qids = []
a = [1,2,4,10,26,75,225,715,2347,7990,27908,99991,365587,1362310,5159208,19831101]
r = oeis.lookup_local(a, candidate=C, note='debunk ascentsyt a(n)')
print({k: (v if not isinstance(v, list) else v[:8]) for k, v in r.items() if k != 'terms'}); qids.append(r.get('qid'))
b = [1,2,5,15,52,202,859,3930,19095,97566,520257,2877834,16434105]
r = oeis.lookup_local(b, candidate=C, note='debunk ascentsyt 02-1 only'); print({k: (v if not isinstance(v, list) else v[:8]) for k, v in r.items() if k != 'terms'}); qids.append(r.get('qid'))
c = [1, 2, 5, 14, 46, 165, 634, 2597, 11143, 49745, 229853, 1092883, 5328197, 26554604]
r = oeis.lookup_local(c, candidate=C, note='debunk ascentsyt 0123 + 02-1'); print({k: (v if not isinstance(v, list) else v[:8]) for k, v in r.items() if k != 'terms'}); qids.append(r.get('qid'))
for A in ['A049401', 'A108304']:
    e = oeis.entry(A, candidate=C)
    print('=====', A)
    print(json.dumps(e, indent=0)[:6000] if e else None)
    m = oeis.mentions(A, ['ascent', 'vincular', 'consecutive', 'Yan', 'Duncan', 'Pudwell', 'Lin'], candidate=C)
    print('mentions', m); qids.append(m.get('qid') if isinstance(m, dict) else None)
print(qids)
