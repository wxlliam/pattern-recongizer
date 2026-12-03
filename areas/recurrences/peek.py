import collections,sys
rows=[]
for line in open("data/nested_out.txt"):
    tag, death, mind, maxd, terms, p2, p3, freq, tail = line.rstrip("\n").split(";")
    rows.append((tag,int(death),int(mind),int(maxd),tuple(int(x) for x in terms.split(",") if x),p2,p3,freq,tail))
def diff_period(t):
    d = [t[i+1]-t[i] for i in range(len(t)-1)]
    for per in range(1, 41):
        for start in range(0, 60):
            if len(d)-start >= 3*per and all(d[i] == d[i+per] for i in range(start, len(d)-per)):
                return per, start
    return None
g=collections.defaultdict(list)
for r in rows:
    if r[1]==0: g[(r[4],r[8])].append(r)
kinds=collections.Counter()
slow=[];mono=[];wild=[]
for k,L in g.items():
    r=L[0]
    if diff_period(list(r[4])): kinds["periodic"]+=1; continue
    if r[2]>=0 and r[3]<=1: slow.append(L)
    elif r[2]>=0: mono.append(L)
    else: wild.append(L)
print(kinds,len(slow),len(mono),len(wild))
which=sys.argv[1]
for L in {"slow":slow,"mono":mono,"wild":wild}[which]:
    r=L[0]
    print(len(L),r[0],"|",",".join(map(str,r[4][:40])),"| p2",r[5][-40:],"| tail",r[8], "| freq", r[7][:100])
