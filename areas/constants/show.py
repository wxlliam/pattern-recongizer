import json, sys
rows={}
for l in open(sys.argv[1]):
    r=json.loads(l); rows[r['name']]=r
def short(x):
    s=str(x); return s if len(s)<=14 else s[:5]+'..('+str(len(s))+'d)'
for nm in sys.argv[3:]:
    r=rows[nm]; print('==',nm,'|',r['desc'])
    for k in sys.argv[2].split(','):
        v=r['exp'].get(k,[]); print('  ',k,len(v),' '.join(short(x) for x in v[:int(60)]), r['flags'].get(k,''))
