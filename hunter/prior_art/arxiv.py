"""arXiv prior-art search via the public API: cached, rate limited, logged."""
from __future__ import annotations

import hashlib
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from .oeis import ROOT, UA, _log, _polite_wait

CACHE = ROOT / "cache" / "arxiv"
NS = {"a": "http://www.w3.org/2005/Atom"}


def search(query: str, max_results: int = 10, candidate: str = "", note: str = "") -> dict:
    """`query` uses arXiv API syntax, e.g. 'all:"cylindric partitions" AND all:identity'.

    Returns {"results": [{"id", "title", "authors", "year", "summary"}], "qid"}.
    """
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{query}|{max_results}".encode()).hexdigest()[:20]
    p = CACHE / f"{key}.xml"
    cached = p.exists()
    err = None
    if cached:
        body = p.read_text()
    else:
        _polite_wait("export.arxiv.org", gap=4.0)
        url = ("https://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(query)
               + f"&max_results={max_results}")
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read().decode("utf-8", "replace")
            p.write_text(body)
        except Exception as e:
            body, err = "", str(e)
    out = []
    if body:
        try:
            for e in ET.fromstring(body).findall("a:entry", NS):
                out.append({
                    "id": (e.findtext("a:id", "", NS) or "").rsplit("/abs/", 1)[-1],
                    "title": re.sub(r"\s+", " ", e.findtext("a:title", "", NS)).strip(),
                    "authors": [a.findtext("a:name", "", NS) for a in e.findall("a:author", NS)][:6],
                    "year": (e.findtext("a:published", "", NS) or "")[:4],
                    "summary": re.sub(r"\s+", " ", e.findtext("a:summary", "", NS)).strip(),
                })
        except ET.ParseError as e:
            err = f"parse error: {e}"
    qid = _log({"service": "arxiv", "query": query, "cached": cached, "n_hits": len(out), "error": err,
                "hits": [[o["id"], o["title"][:120]] for o in out], "candidate": candidate, "note": note})
    return {"results": out, "qid": qid, "error": err}


def log_external(service: str, query: str, summary: str, candidate: str = "", hits: list | None = None) -> str:
    """Record a search made outside this module (web search tool, FindStat, a paper read by hand)."""
    return _log({"service": service, "query": query, "n_hits": len(hits or []), "hits": hits or [],
                 "summary": summary, "candidate": candidate})
