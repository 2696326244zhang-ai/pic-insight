"""Desensitized prior-art & novelty search across OpenAlex, arXiv, Crossref, and Semantic Scholar.

v1.3 Reliability & Rate-Limit Governance:
  - NO journal whitelist: covers niche journals (Optics Communications, Applied Optics,
    IEEE PTL/PJ, MDPI Photonics, etc.) and conferences (CLEO, OFC, ECOC, SPIE).
  - Supports `--years 0` for ALL-TIME prior-art search; default `--years 10`.
  - Compliant User-Agent + optional env vars (`OPENALEX_MAILTO`, `CROSSREF_MAILTO`, `S2_API_KEY`);
    zero hardcoded personal emails or API keys.
  - Conservative pacing (`--delay`), bounded exponential backoff honoring `Retry-After`
    with strict per-wait and max-retry caps, plus fast per-source circuit breaker on
    consecutive HTTP 429 rate-limit responses.
  - Local TTL response cache under `cache/web_search/` (ignored by `.gitignore`), with
    `--no-cache` override.
  - Explicit structured per-source status (`ok` / `cached` / `rate_limited` / `timeout` / `error`)
    so callers never mistake rate-limited failures for empty prior art.
  - PRIVACY NOTICE: Submit ONLY generic English technical keywords.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CACHE_DIR = ROOT_DIR / "cache" / "web_search"
USER_AGENT = "pic-insight/1.3 (+https://github.com/2696326244zhang-ai/pic-insight)"

# Hard upper bounds so rate-limited APIs never hang an interactive agent turn
DEFAULT_DELAY_S = 1.0
DEFAULT_TIMEOUT_S = 18
DEFAULT_MAX_RETRIES = 2
MAX_SINGLE_WAIT_S = 6.0
DEFAULT_CACHE_TTL_S = 7 * 24 * 3600  # 7 days
CIRCUIT_BREAKER_THRESHOLD = 2


class SourceRequestError(RuntimeError):
    """Structured error carrying normalized status for degraded reporting."""

    def __init__(self, status: str, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.detail = detail


class RateLimitCircuitBreaker:
    """Tracks consecutive rate-limit responses per external source and fast-skips tripped sources."""

    def __init__(self, threshold: int = CIRCUIT_BREAKER_THRESHOLD) -> None:
        self.threshold = max(1, threshold)
        self._consecutive_429: dict[str, int] = {}
        self._tripped: set[str] = set()

    def is_open(self, source: str) -> bool:
        return source in self._tripped

    def record_success(self, source: str) -> None:
        self._consecutive_429[source] = 0

    def record_rate_limit(self, source: str) -> bool:
        cnt = self._consecutive_429.get(source, 0) + 1
        self._consecutive_429[source] = cnt
        if cnt >= self.threshold:
            self._tripped.add(source)
            return True
        return False


def _parse_retry_after(header_val: str | None) -> float | None:
    if not header_val:
        return None
    raw = header_val.strip()
    try:
        secs = float(raw)
        return max(0.0, secs)
    except ValueError:
        return None


def _http_get(
    url: str,
    source: str,
    breaker: RateLimitCircuitBreaker,
    extra_headers: dict[str, str] | None = None,
    timeout: int = DEFAULT_TIMEOUT_S,
    max_retries: int = DEFAULT_MAX_RETRIES,
    max_wait_s: float = MAX_SINGLE_WAIT_S,
    delay_s: float = DEFAULT_DELAY_S,
) -> bytes:
    if breaker.is_open(source):
        raise SourceRequestError("rate_limited", f"{source} circuit breaker open after consecutive HTTP 429 responses")

    headers = {"User-Agent": USER_AGENT}
    if extra_headers:
        headers.update(extra_headers)

    for attempt in range(max_retries + 1):
        if attempt == 0 and delay_s > 0:
            time.sleep(min(delay_s, 0.2))
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                breaker.record_success(source)
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                tripped = breaker.record_rate_limit(source)
                retry_hdr = exc.headers.get("Retry-After") if exc.headers else None
                retry_after = _parse_retry_after(retry_hdr)
                if tripped or attempt >= max_retries:
                    msg = f"HTTP 429 rate limited (Retry-After={retry_hdr or 'none'}, circuit_open={tripped})"
                    raise SourceRequestError("rate_limited", msg) from exc
                wait_s = retry_after if retry_after is not None else (1.5 * (2 ** attempt))
                time.sleep(min(max(wait_s, 0.2), max_wait_s))
                continue
            if exc.code in (500, 502, 503, 504):
                if attempt >= max_retries:
                    raise SourceRequestError("error", f"HTTP {exc.code} server error") from exc
                time.sleep(min(1.2 * (2 ** attempt), max_wait_s))
                continue
            raise SourceRequestError("error", f"HTTP {exc.code}: {exc.reason}") from exc
        except (TimeoutError, socket.timeout) as exc:
            if attempt >= max_retries:
                raise SourceRequestError("timeout", f"request timed out after {timeout}s") from exc
            time.sleep(min(1.0 * (attempt + 1), max_wait_s))
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                if attempt >= max_retries:
                    raise SourceRequestError("timeout", f"connection timed out: {exc.reason}") from exc
                time.sleep(min(1.0 * (attempt + 1), max_wait_s))
                continue
            if attempt >= max_retries:
                raise SourceRequestError("error", f"network error: {exc.reason}") from exc
            time.sleep(min(1.0 * (attempt + 1), max_wait_s))
        except Exception as exc:
            raise SourceRequestError("error", f"{type(exc).__name__}: {exc}") from exc

    raise SourceRequestError("error", f"{source} request exhausted retries")


def _cache_file_for(cache_dir: Path, source: str, query: str, year_from: int | None, limit: int) -> Path:
    key_obj = {"source": source, "query": " ".join(query.lower().split()), "year_from": year_from, "limit": limit}
    digest = hashlib.sha256(json.dumps(key_obj, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    return cache_dir / f"{source}_{digest}.json"


def _read_cache(path: Path, ttl_s: int) -> list[dict] | None:
    if not path.exists():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        ts = float(payload.get("cached_at", 0.0))
        if ttl_s > 0 and (time.time() - ts) > ttl_s:
            return None
        items = payload.get("items")
        return items if isinstance(items, list) else None
    except Exception:
        return None


def _write_cache(path: Path, items: list[dict]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"cached_at": time.time(), "items": items}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except Exception:
        pass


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


def search_openalex(
    query: str,
    year_from: int | None,
    limit: int,
    breaker: RateLimitCircuitBreaker,
    delay_s: float = DEFAULT_DELAY_S,
) -> list[dict]:
    """Query OpenAlex across ALL journals, proceedings, and preprints (NO venue whitelist)."""
    params = {
        "search": query,
        "sort": "relevance_score:desc",
        "per-page": str(min(max(limit * 2, 15), 35)),
    }
    mailto = os.environ.get("OPENALEX_MAILTO", "").strip()
    if mailto:
        params["mailto"] = mailto
    if year_from is not None:
        params["filter"] = f"from_publication_date:{year_from}-01-01"
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    data = json.loads(_http_get(url, "openalex", breaker, delay_s=delay_s).decode("utf-8"))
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


def search_arxiv(
    query: str,
    year_from: int | None,
    limit: int,
    breaker: RateLimitCircuitBreaker,
    delay_s: float = DEFAULT_DELAY_S,
) -> list[dict]:
    clean = query.replace("-", " ")
    terms = [t.strip() for t in clean.split() if len(t.strip()) >= 3][:5]
    if not terms:
        terms = [query.strip()]
    expr = "cat:physics.optics AND " + " AND ".join(f"all:{t}" for t in terms)
    params = {
        "search_query": expr,
        "start": "0",
        "max_results": str(min(max(limit * 2, 12), 25)),
        "sortBy": "relevance" if (year_from is None or year_from <= datetime.date.today().year - 3) else "submittedDate",
        "sortOrder": "descending",
    }
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    root = ET.fromstring(_http_get(url, "arxiv", breaker, delay_s=delay_s))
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


def search_crossref(
    query: str,
    year_from: int | None,
    limit: int,
    breaker: RateLimitCircuitBreaker,
    delay_s: float = DEFAULT_DELAY_S,
) -> list[dict]:
    params = {
        "query.bibliographic": query,
        "rows": str(min(max(limit * 2, 12), 25)),
    }
    mailto = os.environ.get("CROSSREF_MAILTO", "").strip()
    if mailto:
        params["mailto"] = mailto
    if year_from is not None:
        params["filter"] = f"from-pub-date:{year_from}-01-01"
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    data = json.loads(_http_get(url, "crossref", breaker, delay_s=delay_s).decode("utf-8"))
    out = []
    for rank, item in enumerate((data.get("message") or {}).get("items", [])):
        titles = item.get("title") or []
        title = " ".join(titles[0].split()) if titles else ""
        if not title:
            continue
        yr = None
        for dk in ("published-print", "published-online", "issued", "created"):
            parts = ((item.get(dk) or {}).get("date-parts") or [[]])[0]
            if parts and isinstance(parts[0], int):
                yr = parts[0]
                break
        containers = item.get("container-title") or []
        venue = containers[0] if containers else (item.get("type") or "Crossref")
        doi = (item.get("DOI") or "").strip()
        out.append({
            "source": "crossref",
            "rank": rank,
            "title": title,
            "year": yr,
            "venue_or_id": venue,
            "cited_by_count": int(item.get("is-referenced-by-count") or 0),
            "url": f"https://doi.org/{doi}" if doi else (item.get("URL") or ""),
            "abstract": " ".join((item.get("abstract") or "").split()),
        })
    return out


def search_s2(
    query: str,
    year_from: int | None,
    limit: int,
    breaker: RateLimitCircuitBreaker,
    delay_s: float = DEFAULT_DELAY_S,
) -> list[dict]:
    params = {
        "query": query,
        "limit": str(min(max(limit * 2, 12), 25)),
        "fields": "title,year,venue,citationCount,url,abstract",
    }
    if year_from is not None:
        params["year"] = f"{year_from}-"
    url = "https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(params)
    extra_headers = {}
    api_key = os.environ.get("S2_API_KEY", "").strip()
    if api_key:
        extra_headers["x-api-key"] = api_key
    data = json.loads(_http_get(url, "s2", breaker, extra_headers=extra_headers, delay_s=delay_s).decode("utf-8"))
    out = []
    for rank, item in enumerate(data.get("data", [])):
        title = " ".join((item.get("title") or "").split())
        if not title:
            continue
        out.append({
            "source": "s2",
            "rank": rank,
            "title": title,
            "year": item.get("year"),
            "venue_or_id": item.get("venue") or "Semantic Scholar",
            "cited_by_count": int(item.get("citationCount") or 0),
            "url": item.get("url") or "",
            "abstract": " ".join((item.get("abstract") or "").split()),
        })
    return out


SOURCE_DISPATCH = {
    "openalex": search_openalex,
    "arxiv": search_arxiv,
    "crossref": search_crossref,
    "s2": search_s2,
}


def merge_and_dedupe(source_buckets: dict[str, list[dict]], limit: int) -> list[dict]:
    """Merge multi-source results while preserving OpenAlex priority (2:1) and deduplicating titles."""
    seen: set[str] = set()
    merged: list[dict] = []

    def _try_add(it: dict) -> bool:
        key = "".join(ch for ch in it["title"].lower() if ch.isalnum())
        if not key or key in seen:
            return False
        seen.add(key)
        merged.append(it)
        return True

    order = [s for s in ("openalex", "arxiv", "crossref", "s2") if source_buckets.get(s)]
    cursors = {s: 0 for s in order}
    weights = {"openalex": 2, "arxiv": 1, "crossref": 1, "s2": 1}

    while len(merged) < limit and any(cursors[s] < len(source_buckets[s]) for s in order):
        for s in order:
            for _ in range(weights.get(s, 1)):
                if cursors[s] < len(source_buckets[s]) and len(merged) < limit:
                    _try_add(source_buckets[s][cursors[s]])
                    cursors[s] += 1
    return merged


def run_prior_art_search(
    query: str,
    years: int = 10,
    limit: int = 10,
    source_spec: str = "both",
    delay_s: float = DEFAULT_DELAY_S,
    use_cache: bool = True,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    cache_ttl_s: int = DEFAULT_CACHE_TTL_S,
    breaker: RateLimitCircuitBreaker | None = None,
) -> dict:
    year_from = None if years <= 0 else (datetime.date.today().year - years)
    if source_spec == "both":
        targets = ["openalex", "arxiv"]
    elif source_spec == "all":
        targets = ["openalex", "arxiv", "crossref", "s2"]
    else:
        targets = [source_spec]

    cb = breaker if breaker is not None else RateLimitCircuitBreaker()
    buckets: dict[str, list[dict]] = {}
    source_status: dict[str, dict] = {}
    errors: list[str] = []

    for idx, src in enumerate(targets):
        cfile = _cache_file_for(cache_dir, src, query, year_from, limit)
        if use_cache:
            cached = _read_cache(cfile, cache_ttl_s)
            if cached is not None:
                buckets[src] = cached
                source_status[src] = {"status": "cached", "hits": len(cached), "detail": "loaded from local cache"}
                continue

        if idx > 0 and delay_s > 0:
            time.sleep(min(delay_s, MAX_SINGLE_WAIT_S))

        fn = SOURCE_DISPATCH[src]
        try:
            items = fn(query, year_from, limit, cb, delay_s=delay_s)
            buckets[src] = items
            source_status[src] = {"status": "ok", "hits": len(items), "detail": "live query succeeded"}
            if use_cache:
                _write_cache(cfile, items)
        except SourceRequestError as exc:
            buckets[src] = []
            source_status[src] = {"status": exc.status, "hits": 0, "detail": exc.detail}
            errors.append(f"{src} [{exc.status}]: {exc.detail}")
        except Exception as exc:
            buckets[src] = []
            source_status[src] = {"status": "error", "hits": 0, "detail": f"{type(exc).__name__}: {exc}"}
            errors.append(f"{src} [error]: {type(exc).__name__}: {exc}")

    results = merge_and_dedupe(buckets, limit)
    degraded = any(v["status"] in ("rate_limited", "timeout", "error") for v in source_status.values())
    window_label = "ALL-TIME (no year filter)" if year_from is None else f"year >= {year_from}"

    return {
        "query": query,
        "scope": "OpenAlex (all journals & conferences, no whitelist) + arXiv (physics.optics)"
        + (" + Crossref + Semantic Scholar" if source_spec == "all" else ""),
        "window": window_label,
        "year_from": year_from,
        "degraded": degraded,
        "source_status": source_status,
        "results": results,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Desensitized prior-art & novelty search across OpenAlex (no whitelist) and arXiv "
            "(plus optional Crossref / Semantic Scholar) with rate-limit governance and local TTL cache."
        )
    )
    parser.add_argument("query", type=str, help="Generic desensitized English keywords")
    parser.add_argument(
        "--years", type=int, default=10,
        help="Lookback window in years (default: 10; set 0 for ALL-TIME prior-art search; use 2 for recent)",
    )
    parser.add_argument("--limit", "-n", type=int, default=10, help="Max merged results to return (default: 10)")
    parser.add_argument(
        "--source", choices=["both", "openalex", "arxiv", "crossref", "s2", "all"], default="both",
        help="Search source(s) (default: both = openalex + arxiv)",
    )
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY_S, help=f"Pacing delay in seconds between requests (default: {DEFAULT_DELAY_S})")
    parser.add_argument("--no-cache", action="store_true", help="Bypass local TTL cache under cache/web_search/")
    parser.add_argument("--cache-ttl", type=int, default=DEFAULT_CACHE_TTL_S, help=f"Cache TTL in seconds (default: {DEFAULT_CACHE_TTL_S})")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON with structured source_status")
    args = parser.parse_args(argv)

    report = run_prior_art_search(
        query=args.query,
        years=args.years,
        limit=args.limit,
        source_spec=args.source,
        delay_s=max(0.0, args.delay),
        use_cache=not args.no_cache,
        cache_ttl_s=max(0, args.cache_ttl),
    )

    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    print(f"=== pic-insight Prior-Art & Novelty Check ({report['window']}, top {len(report['results'])}) ===")
    print(f"Scope  : {report['scope']}")
    print(f"Sort   : relevance_score:desc | Query: {report['query']}")
    status_line = ", ".join(
        f"{src}={info['status']}({info['hits']})" for src, info in report["source_status"].items()
    )
    print(f"Sources: {status_line}")
    if report["degraded"]:
        print("[WARN] Degraded coverage: one or more sources returned rate_limited/timeout/error. Do NOT claim absolute novelty without manual Google Scholar verification.")
    print()

    for idx, r in enumerate(report["results"], 1):
        cit_str = f" | cited={r['cited_by_count']}" if r.get("cited_by_count") is not None else ""
        print(f"[{idx}] ({r['year']}) [{r['venue_or_id']}{cit_str}] {r['title']}")
        if r["url"]:
            print(f"    URL: {r['url']}")
        ab = r["abstract"]
        if ab:
            print(f"    Abstract: {ab[:340]}{'...' if len(ab) > 340 else ''}")
        print()

    if report["errors"]:
        for e in report["errors"]:
            print(f"[WARN] {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
