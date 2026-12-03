import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis
d = json.loads((Path(__file__).parent / "out/detscan.json").read_text())
groups = {}
for h in d["hits"]:
    if h["mat"] == "Hmax": continue
    key = tuple(abs(int(x)) for x in h["d"][:12])
    groups.setdefault(key, []).append(h)
out = []
for key, hs in groups.items():
    if len(set(key)) < 5: continue
    terms = [t for t in key][:10]
    # strip leading zeros
    r = oeis.lookup_local(terms, candidate="S2-scan", note=f'{hs[0]["seq"]} {hs[0]["der"]} {hs[0]["mat"]}')
    hit = r["hits"][0][0] + " " + r["hits"][0][1][:60] if r["hits"] else "-"
    names = "; ".join(f'{h["seq"]}/{h["der"]}/{h["mat"]}' for h in hs[:4])
    out.append({"terms": [int(x) for x in hs[0]["d"]], "tag": hs[0]["tag"], "who": [(h["seq"], h["der"], h["mat"]) for h in hs], "oeis": [x[:2] for x in r["hits"][:3]], "qid": r["qid"]})
    print(f'{hs[0]["tag"][0][:5]:6}{names[:75]:76}| {hit[:70]} | {",".join(map(str,terms[:7]))[:60]}')
(Path(__file__).parent / "out/groups.json").write_text(json.dumps(out))
print(len(out), "groups")
