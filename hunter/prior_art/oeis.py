"""OEIS prior-art lookup: local snapshot first, polite cached web queries second.

Every lookup, local or remote, is appended to ledger/queries.jsonl with what came
back.  Remote requests are spaced at least MIN_GAP seconds apart across ALL
processes on this machine (file lock), and each distinct query is fetched once.
"""
from __future__ import annotations

import fcntl
import gzip
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CACHE = ROOT / "cache" / "oeis"
QUERY_LOG = ROOT / "ledger" / "queries.jsonl"
MIN_GAP = 4.0
UA = "pattern-hunter/0.1 (research lookup; cached; low rate)"

_blob: bytes | None = None
_names: dict[str, str] | None = None
_snapshot = ""


def fetch_snapshot(force: bool = False) -> None:
    """Download the official bulk files once (two requests)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    for fn in ("stripped.gz", "names.gz"):
        p = CACHE / fn
        if p.exists() and not force:
            continue
        _polite_wait("oeis.org")
        req = urllib.request.Request(f"https://oeis.org/{fn}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r:
            p.write_bytes(r.read())


def _load() -> None:
    global _blob, _names, _snapshot
    if _blob is not None:
        return
    if not (CACHE / "stripped.gz").exists():
        fetch_snapshot()
    raw = gzip.open(CACHE / "stripped.gz", "rb").read()
    m = re.search(rb"Last Modified: ([^\n]+)", raw[:400])
    _snapshot = m.group(1).decode().strip() if m else "unknown"
    _blob = raw
    _names = {}
    with gzip.open(CACHE / "names.gz", "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("A"):
                a, _, nm = line.rstrip("\n").partition(" ")
                _names[a] = nm


def _log(rec: dict) -> str:
    rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rec["qid"] = hashlib.sha1(json.dumps([rec["service"], rec["query"]]).encode()).hexdigest()[:12]
    QUERY_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(QUERY_LOG, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec["qid"]


def _polite_wait(host: str, gap: float = MIN_GAP) -> None:
    lock = ROOT / "cache" / f".ratelimit-{host}"
    lock.parent.mkdir(parents=True, exist_ok=True)
    with open(lock, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            last = float(f.read().strip() or 0)
        except ValueError:
            last = 0.0
        wait = last + gap - time.time()
        if wait > 0:
            time.sleep(wait)
        f.seek(0)
        f.truncate()
        f.write(str(time.time()))
        f.flush()


# ---------------------------------------------------------------- local snapshot

def _find_all(needle: bytes, limit: int = 25) -> list[str]:
    assert _blob is not None
    out, pos = [], 0
    while len(out) < limit:
        i = _blob.find(needle, pos)
        if i < 0:
            break
        ls = _blob.rfind(b"\n", 0, i) + 1
        a = _blob[ls:ls + 7].decode()
        if a.startswith("A") and (not out or out[-1] != a):
            out.append(a)
        pos = _blob.find(b"\n", i)
        if pos < 0:
            break
    return out


def lookup_local(terms: list[int], candidate: str = "", min_terms: int = 6, note: str = "") -> dict:
    """Search the snapshot for the terms as a contiguous run, with the standard disguises.

    Variants tried, in order: as given; without the first 1, 2, 3 terms; absolute
    values; without leading zeros/ones.  Returns {"hits": [(A-number, name, variant)],
    "qid": ...}.  A hit means "the numbers match an OEIS entry on these terms" and
    nothing more: the caller must still read the entry.
    """
    _load()
    terms = [int(t) for t in terms]
    variants = [("as given", terms)]
    for k in (1, 2, 3):
        if len(terms) - k >= min_terms:
            variants.append((f"drop first {k}", terms[k:]))
    if any(t < 0 for t in terms):
        variants.append(("absolute values", [abs(t) for t in terms]))
    hits, seen = [], set()
    for vname, v in variants:
        if len(v) < min_terms:
            continue
        v = v[:40]
        while len(",".join(map(str, v))) > 200 and len(v) > min_terms:
            v = v[:-1]            # OEIS lines are ~260 chars long; keep the needle shorter
        needle = ("," + ",".join(map(str, v)) + ",").encode()
        for a in _find_all(needle):
            if a not in seen:
                seen.add(a)
                hits.append((a, _names.get(a, ""), vname))
    qid = _log({"service": "oeis-local", "snapshot": _snapshot, "query": ",".join(map(str, terms[:40])),
                "variants": [v[0] for v in variants], "n_hits": len(hits),
                "hits": [[a, n[:120], v] for a, n, v in hits[:10]], "candidate": candidate, "note": note})
    return {"hits": hits, "qid": qid, "snapshot": _snapshot}


def lookup_many(seqs: dict[str, list[int]], window: int = 8, skip: tuple[int, ...] = (0, 1, 2),
                note: str = "") -> dict[str, list[tuple[str, str, str]]]:
    """Batch version of `lookup_local`: one pass over the snapshot for any number of sequences.

    For each sequence, and for each number of leading terms in `skip` dropped, the first
    `window` terms are looked for as a contiguous run anywhere in an OEIS entry; candidates
    are then confirmed on all the terms both sides have.  Cost is one scan of the snapshot
    (about 20 s) however many sequences are given, against ~0.3 s per sequence for
    `lookup_local`.  Use this to prescreen a census; use `lookup_local` (which also logs a
    per-candidate query id) for anything that goes in the ledger.  The batch is logged as
    one query.
    """
    _load()
    want: dict[tuple, list[tuple[str, int]]] = {}
    for key, terms in seqs.items():
        terms = [int(t) for t in terms]
        for k in skip:
            w = tuple(terms[k:k + window])
            if len(w) == window and len(set(w)) > 2:
                want.setdefault(w, []).append((key, k))
    hits: dict[str, list[tuple[str, str, str]]] = {}
    for line in _blob.split(b"\n"):
        if not line.startswith(b"A"):
            continue
        anum, _, rest = line.partition(b" ")
        try:
            t = [int(x) for x in rest.strip(b",").split(b",") if x]
        except ValueError:
            continue
        for i in range(len(t) - window + 1):
            for key, k in want.get(tuple(t[i:i + window]), ()):
                mine = [int(x) for x in seqs[key]][k:]
                n = min(len(mine), len(t) - i)
                if mine[:n] == t[i:i + n]:
                    a = anum.decode()
                    if all(h[0] != a for h in hits.get(key, [])):
                        hits.setdefault(key, []).append((a, _names.get(a, ""), f"drop first {k}, OEIS offset {i}, {n} terms"))
    _log({"service": "oeis-local-batch", "snapshot": _snapshot, "query": f"batch of {len(seqs)} sequences, window {window}",
          "n_hits": len(hits), "hits": [[k, v[0][0]] for k, v in list(hits.items())[:20]], "candidate": "", "note": note})
    return hits


def name(anum: str) -> str:
    _load()
    return _names.get(anum, "")


def terms(anum: str) -> list[int]:
    """Terms of an OEIS entry from the snapshot."""
    _load()
    i = _blob.find(("\n" + anum + " ,").encode())
    if i < 0:
        return []
    j = _blob.find(b"\n", i + 1)
    return [int(x) for x in _blob[i + 10:j].decode().strip(",").split(",") if x]


def names_search(pattern: str, limit: int = 30, candidate: str = "") -> dict:
    """Regex search over OEIS names in the snapshot (finding an object by its description)."""
    _load()
    rx = re.compile(pattern, re.I)
    hits = [(a, n) for a, n in _names.items() if rx.search(n)][:limit]
    qid = _log({"service": "oeis-local-names", "snapshot": _snapshot, "query": pattern,
                "n_hits": len(hits), "hits": [[a, n[:120]] for a, n in hits[:10]], "candidate": candidate})
    return {"hits": hits, "qid": qid}


# ---------------------------------------------------------------- remote (cached, rate limited)

def _cached_get(url: str, key: str) -> tuple[str, bool]:
    p = CACHE / "web" / (hashlib.sha1(key.encode()).hexdigest()[:20] + ".json")
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        return p.read_text(), True
    _polite_wait("oeis.org")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode("utf-8", "replace")
    except Exception as e:  # network trouble is logged, not fatal
        body = json.dumps({"error": str(e)})
        return body, False
    p.write_text(body)
    return body, False


def search(query: str, candidate: str = "", note: str = "") -> dict:
    """OEIS web search (terms or words).  Returns {"count", "results": [...], "qid"}.

    Each result: number, name, and the comment / formula / reference / link / xref
    text joined, so the caller can check whether an entry mentions a given object.
    """
    url = "https://oeis.org/search?fmt=json&q=" + urllib.parse.quote(query)
    body, cached = _cached_get(url, "search:" + query)
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        data = {"error": "non-JSON reply"}
    if isinstance(data, dict):
        if "error" in data:
            results, err = [], data["error"]
        else:
            results, err = data.get("results") or [], None
    else:
        results, err = data or [], None
    out = []
    for r in results:
        text = "\n".join(sum((r.get(k, []) for k in ("comment", "formula", "reference", "link", "xref", "example")), []))
        out.append({"number": f"A{int(r['number']):06d}", "name": r.get("name", ""),
                    "data": r.get("data", ""), "text": text, "keyword": r.get("keyword", "")})
    qid = _log({"service": "oeis-web", "query": query, "cached": cached, "n_hits": len(out), "error": err,
                "hits": [[o["number"], o["name"][:120]] for o in out[:10]], "candidate": candidate, "note": note})
    return {"count": len(out), "results": out, "qid": qid, "error": err}


def entry(anum: str, candidate: str = "") -> dict | None:
    """Full text of one OEIS entry (cached)."""
    r = search("id:" + anum, candidate=candidate, note="entry fetch")
    return r["results"][0] if r["results"] else None


def mentions(anum: str, words: list[str], candidate: str = "") -> dict:
    """Does the OEIS entry mention any of the given words?  (case-insensitive)"""
    e = entry(anum, candidate)
    if e is None:
        return {"found": None, "entry": None}
    blob = (e["name"] + "\n" + e["text"]).lower()
    return {"found": [w for w in words if w.lower() in blob], "entry": e}
