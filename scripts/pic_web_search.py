"""Lightweight desensitized prior-art & novelty search across OpenAlex (ALL venues/conferences) + arXiv.

Design guarantees:
  - NO journal whitelist: explicitly covers niche journals (Optics Communications, Applied Optics,
    IEEE PTL/PJ, MDPI Photonics, etc.) and conferences (CLEO, OFC, ECOC, SPIE) to prevent false novelty.
  - Supports `--years 0` for ALL-TIME prior-art search; default `--years 10` (and `--years 2` for recent).
  - Ranks results by relevance (`relevance_score:desc` on OpenAlex, `sortBy=relevance` on arXiv).
  - PRIVACY NOTICE: Submit ONLY generic English technical keywords (platform, device class, physical effect).
    Never include unpublished proprietary design details or confidential parameter combinations.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

USER_AGENT = "pic-insight-web-search/1.1 (mailto:pic-insight-research@example.org)"
OPENALEX_MAILTO = "pic-insight-research@example.org"


def _http_get(url: str, timeout: int = 25, max_retries: int = 4) -> bytes:
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < max_retries:
                time.sleep(1.5 * (2 ** attempt))
                continue
            raise
        except Exception as exc:
            last_exc = exc
            if attempt + 1 < max_retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    assert last_exc is not None
    raise last_exc


def _reconstruct_abstract(inv_idx: dict | None) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    max_pos = max((max(v) for v in inv_idx.values() if v), default=-1)
    if max_pos < 0:
        return ""
    words = [""] * (max_pos + 1)
    for w, poss in inv_idx.items():
        for pos in poss:
            if 0 <= pos <= max_pos:
                words[pos] = w
    return " ".join(x for x in words if x).strip()


def search_openalex(query: str, year_from: int | None, limit: int) -> list[dict]:
    """Query OpenAlex across ALL journals, proceedings, and preprints (NO venue whitelist)."""
    params = {
        "search": query,
        "sort": "relevance_score:desc",
        "per-page": str(min(max(limit * 2, 15), 35)),
        "mailto": OPENALEX_MAILTO,
    }
    if year_from is not None:
        params["filter"] = f"from_publication_date:{year_from}-01-01"
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    data = json.loads(_http_get(url).decode("utf-8"))
    out = []
    for rank, item in enumerate(data.get("results", [])):
        title = " ".join((item.get("title") or "").split())
        if not title:
            continue
        venue = ((item.get("primary_location") or {}).get("source") or {}).get("display_name") or (item.get("type") or "OpenAlex")
        out.append({
            "source": "openalex",
            "rank": rank,
            "title": title,
            "year": item.get("publication_year"),
            "venue_or_id": venue,
            "cited_by_count": int(item.get("cited_by_count") or 0),
            "url": item.get("doi") or item.get("id") or "",
            "abstract": _reconstruct_abstract(item.get("abstract_inverted_index")),
        })
    return out


def search_arxiv(query: str, year_from: int | None, limit: int) -> list[dict]:
    clean = query.replace("-", " ")
    terms = [t.strip() for t in clean.split() if len(t.strip()) >= 3][:5]
    expr = "cat:physics.optics AND " + " AND ".join(f"all:{t}" for t in terms)
    params = {
        "search_query": expr,
        "start": "0",
        "max_results": str(min(max(limit * 2, 12), 25)),
        "sortBy": "relevance" if (year_from is None or year_from <= datetime.date.today().year - 3) else "submittedDate",
        "sortOrder": "descending",
    }
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    root = ET.fromstring(_http_get(url))
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for rank, entry in enumerate(root.findall("a:entry", ns)):
        pub = (entry.findtext("a:published", "", ns) or "").strip()
        yr = int(pub[:4]) if len(pub) >= 4 and pub[:4].isdigit() else None
        if year_from is not None and yr is not None and yr < year_from:
            continue
        title = " ".join((entry.findtext("a:title", "", ns) or "").split())
        abstract = " ".join((entry.findtext("a:summary", "", ns) or "").split())
        aid_url = (entry.findtext("a:id", "", ns) or "").strip()
        aid = aid_url.rsplit("/", 1)[-1] if "/" in aid_url else aid_url
        out.append({
            "source": "arxiv",
            "rank": rank,
            "title": title,
            "year": yr,
            "venue_or_id": f"arXiv:{aid}",
            "cited_by_count": None,
            "url": aid_url,
            "abstract": abstract,
        })
    return out


def merge_and_dedupe(oa_items: list[dict], ax_items: list[dict], limit: int) -> list[dict]:
    """Preserve relevance ranking (OpenAlex prioritized 2:1 with arXiv) while deduplicating titles."""
    seen: set[str] = set()
    merged: list[dict] = []
    i, j = 0, 0

    def _try_add(it: dict) -> bool:
        key = "".join(ch for ch in it["title"].lower() if ch.isalnum())
        if not key or key in seen:
            return False
        seen.add(key)
        merged.append(it)
        return True

    while len(merged) < limit and (i < len(oa_items) or j < len(ax_items)):
        for _ in range(2):
            if i < len(oa_items) and len(merged) < limit:
                _try_add(oa_items[i])
                i += 1
        if j < len(ax_items) and len(merged) < limit:
            _try_add(ax_items[j])
            j += 1
    return merged


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Desensitized prior-art & novelty search across OpenAlex (ALL journals/conferences, no whitelist) "
            "and arXiv (physics.optics). Use ONLY generic English technical keywords."
        )
    )
    parser.add_argument("query", type=str, help="Generic desensitized English keywords")
    parser.add_argument(
        "--years", type=int, default=10,
        help="Lookback window in years (default: 10; set 0 for ALL-TIME prior-art search; use 2 for recent)",
    )
    parser.add_argument("--limit", "-n", type=int, default=10, help="Max merged results to return (default: 10)")
    parser.add_argument("--source", choices=["both", "openalex", "arxiv"], default="both", help="Search source(s)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")
    args = parser.parse_args()

    year_from = None if args.years <= 0 else (datetime.date.today().year - args.years)
    oa_items: list[dict] = []
    ax_items: list[dict] = []
    errors: list[str] = []

    if args.source in ("openalex", "both"):
        try:
            oa_items = search_openalex(args.query, year_from, args.limit)
        except Exception as exc:
            errors.append(f"OpenAlex error: {exc}")
    if args.source in ("arxiv", "both"):
        try:
            ax_items = search_arxiv(args.query, year_from, args.limit)
        except Exception as exc:
            errors.append(f"arXiv error: {exc}")

    results = merge_and_dedupe(oa_items, ax_items, args.limit)
    window_label = "ALL-TIME (no year filter)" if year_from is None else f"year >= {year_from}"

    if args.as_json:
        print(json.dumps({
            "query": args.query,
            "scope": "OpenAlex (all journals & conferences, no whitelist) + arXiv (physics.optics)",
            "window": window_label,
            "year_from": year_from,
            "results": results,
            "errors": errors,
        }, ensure_ascii=False, indent=2))
        return

    print(f"=== pic-insight Prior-Art & Novelty Check ({window_label}, top {len(results)}) ===")
    print("Scope: OpenAlex (ALL journals & conferences, no venue whitelist) + arXiv (physics.optics)")
    print(f"Sort : relevance_score:desc | Query: {args.query}\n")
    for idx, r in enumerate(results, 1):
        cit_str = f" | cited={r['cited_by_count']}" if r.get("cited_by_count") is not None else ""
        print(f"[{idx}] ({r['year']}) [{r['venue_or_id']}{cit_str}] {r['title']}")
        if r["url"]:
            print(f"    URL: {r['url']}")
        ab = r["abstract"]
        if ab:
            print(f"    Abstract: {ab[:340]}{'...' if len(ab) > 340 else ''}")
        print()
    if errors:
        for e in errors:
            print(f"[WARN] {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
