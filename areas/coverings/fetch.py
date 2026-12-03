"""Polite, cached, read-only fetch of the covering-design table (GET only).

The tabulated best-known sizes come from the frozen La Jolla Covering Repository
data release on Zenodo (coverdata.json, ~8 MB; the 4 GB covers.json is not fetched).
Every request is appended to ledger/queries.jsonl; at least 4 s between requests.
"""
import json, sys, time
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art.oeis import _polite_wait, _log, CACHE  # reuse the shared limiter and ledger

ROOT = Path(__file__).resolve().parents[2]
CDIR = ROOT / "cache" / "coverings"
UA = "pattern-hunter/0.1 (research lookup; cached; low rate)"
BASE = "https://zenodo.org/api/records/24119701/files/"
FILES = ["coverdata.json", "README.md", "covering_code.py"]

def get(name):
    CDIR.mkdir(parents=True, exist_ok=True)
    p = CDIR / name
    if p.exists():
        return p
    _polite_wait("zenodo.org", 4.0)
    url = BASE + name + "/content"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300) as r:
        data = r.read()
    p.write_bytes(data)
    _log({"service": "zenodo-ljcr", "query": url, "bytes": len(data), "candidate": "", "note": "table fetch, GET only",
          "fetched": time.strftime("%Y-%m-%d", time.gmtime())})
    return p

if __name__ == "__main__":
    for f in FILES:
        print(get(f))
