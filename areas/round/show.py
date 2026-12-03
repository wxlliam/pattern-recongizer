import json, sys
from pathlib import Path
d = json.loads((Path(__file__).parent / "out/detscan.json").read_text())
flt = sys.argv[1] if len(sys.argv) > 1 else None
for h in d["hits"]:
    if flt and flt not in (h["der"], h["mat"], h["seq"], h["tag"][0]): continue
    print(f'{h["seq"]:11}{h["der"]:9}{h["mat"]:7}{str(h["tag"]):22}', ",".join(h["d"][:9])[:110])
