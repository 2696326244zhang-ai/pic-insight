"""Fetch high-purity public integrated-photonics metadata, OA links & abstracts from OpenAlex and arXiv.

Design guarantees:
  - Equal treatment of all 6 PIC categories (`source`, `modulator`, `passive`,
    `detector_sensor`, `nonlinear_quantum`, `compute_interconnect`).
  - Strict top-10 PIC journal whitelist by default.
  - Title-targeted OpenAlex queries (`title.search`) + strict title inclusion/exclusion
    filters + PIC context check to prevent cross-category drift.
  - Drops records without a usable abstract (`len(abstract) < 120` chars).
  - Parses `cited_by_count`, `is_oa`, `oa_url`, and `arxiv_id` (legal OA metadata only).
  - Supports `--backfill-oa` to enrich existing DB records and `--fill-to N` to top up
    each category to N unique papers cleanly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import socket
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"
DEFAULT_API_CACHE = ROOT_DIR / "cache" / "openalex"

TOP_PIC_JOURNALS = [
    "Nature Photonics",
    "Optica",
    "Light: Science & Applications",
    "Laser & Photonics Reviews",
    "ACS Photonics",
    "Photonics Research",
    "Optics Express",
    "Optics Letters",
    "Journal of Lightwave Technology",
    "Nanophotonics",
]

# PIC context terms (at least one must appear in title or abstract to exclude bulk/free-space optics)
PIC_CONTEXT_TERMS = (
    "integrated", "on-chip", "chip-scale", "photonic chip", "waveguide",
    "microring", "microdisk", "microresonator", "microcavity", "photonic circuit",
    "silicon photonics", "silicon-on-insulator", "silicon nitride", "lithium niobate",
    "lithium tantalate", "thin-film", "tfln", "lnoi", "soi", "sin",
    "heterogeneous", "hybrid integration", "co-packaged", "foundry", "cmos",
    "grating coupler", "edge coupler", "mach-zehnder", "dfb", "dbr", "ring resonator",
    "optical phased array", "photonic integrated",
)

# Balanced, high-purity title search profiles across all 6 equal PIC categories
CATEGORY_PROFILES = {
    "source": {
        "title_queries": [
            "integrated laser",
            "on-chip laser",
            "tunable laser lithium niobate OR silicon",
            "waveguide laser OR microlaser OR nanolaser",
            "external cavity laser photonic",
            "DBR laser OR DFB laser integrated",
            "waveguide amplifier lithium niobate OR erbium",
            "heterogeneous laser silicon OR nitride",
            "hybrid laser silicon photonics",
            "microdisk laser OR microring laser",
            "semiconductor laser silicon nitride OR photonic",
            "narrow-linewidth laser integrated OR chip",
            "quantum dot laser silicon",
            "erbium-doped waveguide amplifier OR laser",
        ],
        "must_title_any": (
            "laser", "microlaser", "nanolaser", "lasing", "waveguide amplifier",
            "optical amplifier", "light source",
        ),
        "exclude_title_any": (
            "lidar", "photodetector", "neural network", "optical computing",
            "photonic computing", "spectrometer", "biosensor", "gas sensor",
            "laser writing", "laser-written", "laser machining", "laser ablation",
            "laser-induced", "femtosecond laser", "fiber laser", "ultrafast laser",
            "laser scanning", "laser welding", "laser-printed",
        ),
    },
    "modulator": {
        "title_queries": [
            "electro-optic modulator",
            "Mach-Zehnder modulator",
            "microring modulator OR ring modulator",
            "electro-absorption modulator OR optical modulator",
            "phase shifter silicon OR nitride OR lithium niobate",
            "acousto-optic modulator integrated OR waveguide",
            "silicon modulator OR lithium niobate modulator",
            "plasmonic modulator OR graphene modulator waveguide",
            "thermo-optic phase shifter silicon OR nitride",
            "traveling-wave modulator OR thin-film modulator",
            "electro-optic modulation waveguide OR resonator",
            "high-speed optical modulator silicon OR lithium niobate",
            "integrated phase modulator OR intensity modulator",
        ],
        "must_title_any": (
            "modulator", "phase shifter", "electro-optic modulation",
            "intensity modulation", "optical modulation", "thermo-optic phase",
        ),
        "exclude_title_any": (
            "neural network", "deep learning", "optical computing", "photonic computing",
            "tensor", "microcomb", "frequency comb", "lidar", "quantum key",
            "metasurface", "spatial light modulator", "all-optical",
        ),
    },
    "passive": {
        "title_queries": [
            "grating coupler silicon OR nitride OR lithium niobate",
            "mode converter OR polarization rotator waveguide",
            "optical switch silicon OR photonic",
            "waveguide Bragg grating OR arrayed waveguide grating",
            "ultralow-loss waveguide OR low-loss waveguide silicon OR nitride OR lithium niobate",
            "subwavelength grating waveguide",
            "multimode interference OR directional coupler waveguide",
            "edge coupler OR spot-size converter photonic",
            "polarization beam splitter silicon OR nitride",
            "mode multiplexer OR demultiplexer silicon waveguide",
            "wavelength division multiplexer silicon OR nitride",
            "optical isolator OR circulator waveguide OR integrated",
            "waveguide bend OR crossing silicon photonics",
            "microring filter OR add-drop filter silicon",
        ],
        "must_title_any": (
            "waveguide", "grating coupler", "edge coupler", "spot-size",
            "mode converter", "mode multiplexer", "polarization", "optical switch",
            "multimode interference", "mmi", "arrayed waveguide", "awg",
            "bragg grating", "beam splitter", "directional coupler",
            "multiplexer", "demultiplexer", "add-drop", "optical filter",
            "isolator", "circulator", "bend", "resonator", "crossing",
        ),
        "exclude_title_any": (
            "laser", "lasing", "amplifier", "modulator", "phase shifter",
            "photodetector", "detector", "neural network", "computing",
            "quantum", "single-photon", "frequency comb", "microcomb",
            "second-harmonic", "second harmonic", "harmonic", "parametric", "lidar",
            "sensor", "sensing", "spectrometer", "comb",
            "nonlinear", "periodically poled", "ppln", "wavelength conversion",
            "frequency conversion", "kerr", "soliton", "supercontinuum",
            "four-wave", "raman", "brillouin",
        ),
    },
    "detector_sensor": {
        "title_queries": [
            "waveguide photodetector",
            "integrated photodetector silicon OR germanium OR graphene",
            "on-chip spectrometer OR integrated spectrometer",
            "optical phased array silicon OR photonic",
            "integrated photonic sensor OR waveguide sensor",
            "photonic LiDAR OR chip-scale LiDAR",
            "microring sensor OR biosensor silicon",
            "germanium photodiode silicon photonics",
            "avalanche photodiode waveguide OR silicon",
            "optical gyroscope integrated OR waveguide",
            "gas sensor waveguide OR silicon photonics",
            "graphene photodetector waveguide OR silicon",
            "beam steering optical phased array",
            "photonic integrated spectrometer OR refractometer",
        ],
        "must_title_any": (
            "photodetector", "photodiode", "detector", "spectrometer",
            "optical phased array", "lidar", "sensor", "sensing", "biosensor",
            "gyroscope", "gas detection", "refractometer",
        ),
        "exclude_title_any": (
            "neural network", "optical computing", "photonic computing",
            "single-photon source", "frequency comb", "microcomb", "fiber sensor",
            "optical fiber",
        ),
    },
    "nonlinear_quantum": {
        "title_queries": [
            "microcomb OR Kerr frequency comb",
            "electro-optic frequency comb lithium niobate",
            "second-harmonic generation waveguide lithium niobate OR nitride",
            "integrated quantum photonic",
            "single-photon source chip OR waveguide",
            "squeezed light OR entangled photon chip OR waveguide",
            "optical parametric oscillator integrated OR chip",
            "supercontinuum generation waveguide",
            "four-wave mixing silicon nitride OR waveguide",
            "soliton microcomb silicon nitride OR lithium niobate",
            "periodically poled lithium niobate waveguide",
            "photon-pair source silicon OR nitride OR lithium niobate",
            "quantum photonic chip OR processor",
            "sum-frequency OR difference-frequency waveguide lithium niobate",
        ],
        "must_title_any": (
            "microcomb", "frequency comb", "soliton", "second-harmonic",
            "second harmonic", "sum-frequency", "difference-frequency",
            "parametric", "four-wave mixing", "quantum photonic", "quantum",
            "single-photon", "entangled", "squeezed", "supercontinuum",
            "nonlinear", "frequency conversion", "kerr", "photon-pair",
            "periodically poled",
        ),
        "exclude_title_any": (
            "neural network", "deep learning", "lidar", "biosensor", "gas sensor",
            "fiber", "metasurface",
        ),
    },
    "compute_interconnect": {
        "title_queries": [
            "photonic neural network",
            "integrated optical computing OR photonic computing",
            "photonic tensor core OR matrix multiplication",
            "optical interconnect silicon photonics",
            "co-packaged optics",
            "silicon photonic transceiver",
            "photonic-electronic integrated OR photonic packaging",
            "micro-transfer printing photonic",
            "optical neural network integrated OR chip",
            "photonic processor OR programmable photonic",
            "silicon photonics transmitter OR receiver",
            "optical matrix multiplication integrated",
            "reservoir computing photonic chip OR waveguide",
            "photonic interconnect data center",
        ],
        "must_title_any": (
            "neural network", "optical computing", "photonic computing",
            "tensor", "matrix", "accelerator", "deep learning", "inference",
            "co-packaged", "interconnect", "transceiver", "transmitter",
            "receiver", "data link", "data center", "packaging",
            "photonic-electronic", "transfer printing", "processor",
            "photonic processing", "programmable photonic", "reservoir computing",
        ),
        "exclude_title_any": (
            "biosensor", "gas sensor", "second-harmonic", "second harmonic",
            "single-photon source", "quantum key", "lidar", "metasurface",
            "free-space", "diffractive optical network",
        ),
    },
}

USER_AGENT = "pic-insight/1.3 (+https://github.com/2696326244zhang-ai/pic-insight)"
MIN_ABSTRACT_CHARS = 120
DEFAULT_DELAY_S = 0.6
MAX_SINGLE_WAIT_S = 6.0
DEFAULT_CACHE_TTL_S = 7 * 24 * 3600
CIRCUIT_BREAKER_THRESHOLD = 2
ARXIV_ID_RE = re.compile(r"(?:arxiv\.org/(?:abs|pdf)/|10\.48550/arXiv\.)([0-9]{4}\.[0-9]{4,5}(?:v\d+)?)", re.I)


class FetchSourceError(RuntimeError):
    def __init__(self, status: str, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.detail = detail


class SourceCircuitBreaker:
    def __init__(self, threshold: int = CIRCUIT_BREAKER_THRESHOLD) -> None:
        self.threshold = max(1, threshold)
        self._counts: dict[str, int] = {}
        self._open: set[str] = set()

    def is_open(self, source: str) -> bool:
        return source in self._open

    def record_ok(self, source: str) -> None:
        self._counts[source] = 0

    def record_429(self, source: str) -> bool:
        c = self._counts.get(source, 0) + 1
        self._counts[source] = c
        if c >= self.threshold:
            self._open.add(source)
            return True
        return False


def _parse_retry_after(raw: str | None) -> float | None:
    if not raw:
        return None
    try:
        return max(0.0, float(raw.strip()))
    except ValueError:
        return None


def _api_cache_path(cache_dir: Path, source: str, url: str) -> Path:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return cache_dir / f"{source}_{digest}.bin"


def _http_get(
    url: str,
    source: str = "openalex",
    breaker: SourceCircuitBreaker | None = None,
    timeout: int = 20,
    max_retries: int = 2,
    max_wait_s: float = MAX_SINGLE_WAIT_S,
    use_cache: bool = True,
    cache_dir: Path = DEFAULT_API_CACHE,
    cache_ttl_s: int = DEFAULT_CACHE_TTL_S,
) -> tuple[bytes, str]:
    """Fetch URL with TTL cache, bounded Retry-After backoff, and fast 429 circuit breaker.

    Returns (payload_bytes, status) where status is 'cached' or 'ok'.
    """
    cpath = _api_cache_path(cache_dir, source, url)
    if use_cache and cpath.exists():
        age = time.time() - cpath.stat().st_mtime
        if cache_ttl_s <= 0 or age <= cache_ttl_s:
            return cpath.read_bytes(), "cached"

    if breaker is not None and breaker.is_open(source):
        raise FetchSourceError("rate_limited", f"{source} circuit breaker open after consecutive HTTP 429")

    for attempt in range(max_retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                if breaker is not None:
                    breaker.record_ok(source)
                if use_cache:
                    try:
                        cpath.parent.mkdir(parents=True, exist_ok=True)
                        cpath.write_bytes(data)
                    except Exception:
                        pass
                return data, "ok"
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                tripped = breaker.record_429(source) if breaker is not None else False
                retry_hdr = exc.headers.get("Retry-After") if exc.headers else None
                retry_s = _parse_retry_after(retry_hdr)
                if tripped or attempt >= max_retries:
                    raise FetchSourceError(
                        "rate_limited", f"HTTP 429 (Retry-After={retry_hdr or 'none'}, circuit_open={tripped})"
                    ) from exc
                wait_s = retry_s if retry_s is not None else (1.5 * (2 ** attempt))
                time.sleep(min(max(wait_s, 0.2), max_wait_s))
                continue
            if exc.code in (500, 502, 503, 504):
                if attempt >= max_retries:
                    raise FetchSourceError("error", f"HTTP {exc.code} server error") from exc
                time.sleep(min(1.2 * (2 ** attempt), max_wait_s))
                continue
            raise FetchSourceError("error", f"HTTP {exc.code}: {exc.reason}") from exc
        except (TimeoutError, socket.timeout) as exc:
            if attempt >= max_retries:
                raise FetchSourceError("timeout", f"timed out after {timeout}s") from exc
            time.sleep(min(1.0 * (attempt + 1), max_wait_s))
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                if attempt >= max_retries:
                    raise FetchSourceError("timeout", f"connection timeout: {exc.reason}") from exc
                time.sleep(min(1.0 * (attempt + 1), max_wait_s))
                continue
            if attempt >= max_retries:
                raise FetchSourceError("error", f"network error: {exc.reason}") from exc
            time.sleep(min(1.0 * (attempt + 1), max_wait_s))
        except Exception as exc:
            raise FetchSourceError("error", f"{type(exc).__name__}: {exc}") from exc

    raise FetchSourceError("error", f"{source} exhausted retries")


def reconstruct_openalex_abstract(inv_idx: dict | None) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    max_pos = max((max(positions) for positions in inv_idx.values() if positions), default=-1)
    if max_pos < 0:
        return ""
    words = [""] * (max_pos + 1)
    for word, positions in inv_idx.items():
        for pos in positions:
            if 0 <= pos <= max_pos:
                words[pos] = word
    return " ".join(w for w in words if w).strip()


def extract_oa_metadata(item: dict) -> tuple[int, int, str | None, str | None]:
    """Return (cited_by_count, is_oa, oa_url, arxiv_id) from an OpenAlex work object."""
    cited = int(item.get("cited_by_count") or 0)
    oa_info = item.get("open_access") or {}
    is_oa = 1 if oa_info.get("is_oa") else 0

    best_loc = item.get("best_oa_location") or {}
    locations = item.get("locations") or []

    arxiv_id: str | None = None
    pdf_candidates: list[str] = []
    landing_candidates: list[str] = []

    def _inspect_url(u: str | None, is_pdf_hint: bool = False) -> None:
        nonlocal arxiv_id
        if not u or not isinstance(u, str):
            return
        u = u.strip()
        if not u:
            return
        m = ARXIV_ID_RE.search(u)
        if m and not arxiv_id:
            arxiv_id = m.group(1)
        if is_pdf_hint or u.lower().endswith(".pdf") or "/pdf/" in u.lower():
            if u not in pdf_candidates:
                pdf_candidates.append(u)
        else:
            if u not in landing_candidates:
                landing_candidates.append(u)

    # Check best_oa_location first
    if best_loc.get("pdf_url"):
        _inspect_url(best_loc.get("pdf_url"), is_pdf_hint=True)
    if best_loc.get("landing_page_url"):
        _inspect_url(best_loc.get("landing_page_url"), is_pdf_hint=False)

    # Check open_access.oa_url
    if oa_info.get("oa_url"):
        _inspect_url(oa_info.get("oa_url"))

    # Scan all OA locations (also discovers legal arXiv / PMC mirrors)
    for loc in locations:
        if not isinstance(loc, dict):
            continue
        if loc.get("is_oa"):
            if loc.get("pdf_url"):
                _inspect_url(loc.get("pdf_url"), is_pdf_hint=True)
            if loc.get("landing_page_url"):
                _inspect_url(loc.get("landing_page_url"), is_pdf_hint=False)
        else:
            # Even if primary isn't OA, check if a location URL reveals an arXiv ID
            for k in ("pdf_url", "landing_page_url"):
                u = loc.get(k) or ""
                m = ARXIV_ID_RE.search(u)
                if m and not arxiv_id:
                    arxiv_id = m.group(1)

    # Pick best legal OA URL: prefer direct PDF (especially publisher OA PDF / PMC / arXiv PDF), else OA landing page
    oa_url: str | None = None
    if pdf_candidates:
        oa_url = pdf_candidates[0]
    elif arxiv_id:
        oa_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
        is_oa = 1
    elif landing_candidates:
        oa_url = landing_candidates[0]

    if is_oa == 0 and not oa_url:
        oa_url = None

    return cited, is_oa, oa_url, arxiv_id


def _infer_platform(text: str) -> str:
    low = text.lower()
    if "lithium niobate" in low or "tfln" in low or "lnoi" in low or "linbo3" in low:
        return "TFLN"
    if "lithium tantalate" in low or "tflt" in low or "litao3" in low:
        return "TFLT"
    if "silicon nitride" in low or "si3n4" in low or " sin " in low or "sin-on" in low:
        return "SiN"
    if "silicon-on-insulator" in low or "silicon photonics" in low or "silicon photonic" in low or " soi " in low:
        return "SOI"
    if "indium phosphide" in low or " inp " in low or "iii-v" in low or "gaas" in low:
        return "III-V/Hybrid"
    if "silicon" in low:
        return "SOI"
    return "Hybrid"


def _infer_band(text: str) -> str | None:
    low = text.lower()
    if "1550" in low or "c-band" in low or "telecom" in low:
        return "1550"
    if "1310" in low or "o-band" in low:
        return "1310"
    if "mid-infrared" in low or "mid-ir" in low:
        return "mid-IR"
    if "visible" in low:
        return "visible"
    if "near-infrared" in low or "nir" in low:
        return "NIR"
    return None


def _passes_category_purity(title: str, abstract: str, category: str) -> bool:
    t_low = title.lower()
    full_low = f"{title} {abstract}".lower()
    prof = CATEGORY_PROFILES[category]
    if not any(kw in t_low for kw in prof["must_title_any"]):
        return False
    if any(bad in t_low for bad in prof["exclude_title_any"]):
        return False
    if not any(ctx in full_low for ctx in PIC_CONTEXT_TERMS):
        return False
    return True


def _norm_title_key(title: str) -> str:
    return "".join(ch for ch in title.lower() if ch.isalnum())


def _load_existing_keys(db_path: Path, category: str | None = None) -> tuple[set[str], set[str], int]:
    if not db_path.exists():
        return set(), set(), 0
    conn = sqlite3.connect(str(db_path))
    try:
        dois = {
            r[0].lower()
            for r in conn.execute("SELECT doi FROM papers WHERE doi IS NOT NULL AND doi != '';").fetchall()
        }
        titles = {
            _norm_title_key(r[0])
            for r in conn.execute("SELECT title FROM papers WHERE title IS NOT NULL;").fetchall()
        }
        cat_count = 0
        if category:
            cat_count = conn.execute("SELECT COUNT(*) FROM papers WHERE category = ?;", (category,)).fetchone()[0]
        return dois, titles, cat_count
    finally:
        conn.close()


def fetch_from_openalex(
    category: str,
    year_from: int,
    limit: int,
    top_venues_only: bool,
    custom_query: str | None = None,
    min_abstract_chars: int = MIN_ABSTRACT_CHARS,
    existing_dois: set[str] | None = None,
    existing_titles: set[str] | None = None,
    max_pages_per_query: int = 2,
    delay_s: float = DEFAULT_DELAY_S,
    use_cache: bool = True,
    breaker: SourceCircuitBreaker | None = None,
    status_out: dict[str, str] | None = None,
) -> list[dict]:
    allowed_lower = {j.lower().replace(" & ", " and ") for j in TOP_PIC_JOURNALS}
    queries = [custom_query] if custom_query else CATEGORY_PROFILES[category]["title_queries"]
    cb = breaker if breaker is not None else SourceCircuitBreaker()
    mailto = os.environ.get("OPENALEX_MAILTO", "").strip()

    results: list[dict] = []
    seen_dois: set[str] = set(existing_dois or set())
    seen_titles: set[str] = set(existing_titles or set())
    last_status = "ok"

    # Pass 1: relevance_score:desc (broad high-purity coverage)
    # Pass 2 (only if still below limit): cited_by_count:desc (captures landmark classics from 2018+)
    sort_passes = ["relevance_score:desc"]
    if limit >= 60 and not custom_query:
        sort_passes.append("cited_by_count:desc")

    for sort_order in sort_passes:
        if len(results) >= limit or cb.is_open("openalex"):
            break
        pages_this_pass = max_pages_per_query if sort_order == "relevance_score:desc" else 1
        for q in queries:
            if len(results) >= limit or cb.is_open("openalex"):
                break
            for page in range(1, pages_this_pass + 1):
                if len(results) >= limit or cb.is_open("openalex"):
                    break
                flt = f"title.search:{q},from_publication_date:{year_from}-01-01,type:article,has_abstract:true"
                params = {
                    "filter": flt,
                    "sort": sort_order,
                    "per-page": "200",
                    "page": str(page),
                }
                if mailto:
                    params["mailto"] = mailto
                url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
                try:
                    raw_bytes, st = _http_get(url, source="openalex", breaker=cb, use_cache=use_cache)
                    payload = json.loads(raw_bytes.decode("utf-8"))
                    if st == "cached" and last_status == "ok":
                        last_status = "cached"
                    elif st == "ok":
                        last_status = "ok"
                except FetchSourceError as exc:
                    last_status = exc.status
                    print(f"[WARN] OpenAlex query '{q}' ({sort_order}, p{page}) [{exc.status}]: {exc.detail}", file=sys.stderr)
                    break
                except Exception as exc:
                    last_status = "error"
                    print(f"[WARN] OpenAlex query '{q}' ({sort_order}, p{page}) failed: {exc}", file=sys.stderr)
                    break
                items = payload.get("results", [])
                if not items:
                    break

                for item in items:
                    venue = ((item.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
                    venue_norm = venue.lower().replace(" & ", " and ").strip()
                    if top_venues_only and venue_norm not in allowed_lower:
                        continue

                    title = " ".join((item.get("title") or "").split())
                    if not title:
                        continue
                    abstract = reconstruct_openalex_abstract(item.get("abstract_inverted_index"))
                    if len(abstract) < min_abstract_chars:
                        continue

                    if not custom_query and not _passes_category_purity(title, abstract, category):
                        continue

                    doi_raw = (item.get("doi") or "").strip()
                    doi = doi_raw.replace("https://doi.org/", "").replace("http://doi.org/", "") if doi_raw else None
                    tkey = _norm_title_key(title)
                    if (doi and doi.lower() in seen_dois) or (tkey in seen_titles):
                        continue
                    if doi:
                        seen_dois.add(doi.lower())
                    seen_titles.add(tkey)

                    cited, is_oa, oa_url, arxiv_id = extract_oa_metadata(item)
                    results.append({
                        "doi": doi,
                        "arxiv_id": arxiv_id,
                        "title": title,
                        "year": item.get("publication_year"),
                        "venue": venue or "OpenAlex",
                        "category": category,
                        "platform": _infer_platform(f"{title} {abstract}"),
                        "band_nm": _infer_band(f"{title} {abstract}"),
                        "fom_json": json.dumps({"cited_by_count": cited}),
                        "read_depth": "abstract",
                        "cited_by_count": cited,
                        "is_oa": is_oa,
                        "oa_url": oa_url,
                        "local_path": None,
                        "abstract": abstract,
                    })
                    if len(results) >= limit:
                        break
                if len(items) < 200:
                    break
                if delay_s > 0:
                    time.sleep(delay_s)

    if status_out is not None:
        status_out["openalex"] = "rate_limited" if cb.is_open("openalex") else last_status
    return results


def fetch_from_arxiv(
    category: str,
    year_from: int,
    limit: int,
    custom_query: str | None = None,
    use_cache: bool = True,
    breaker: SourceCircuitBreaker | None = None,
    status_out: dict[str, str] | None = None,
) -> list[dict]:
    q_str = custom_query or CATEGORY_PROFILES[category]["title_queries"][0]
    terms = [t for t in q_str.replace(" OR ", " ").split() if t.strip()][:5]
    expr = "cat:physics.optics AND (" + " OR ".join(f"ti:{t}" for t in terms) + ")"
    params = {
        "search_query": expr,
        "start": "0",
        "max_results": str(min(max(limit * 2, 20), 60)),
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    cb = breaker if breaker is not None else SourceCircuitBreaker()
    try:
        raw_bytes, st = _http_get(url, source="arxiv", breaker=cb, use_cache=use_cache)
        root = ET.fromstring(raw_bytes)
        if status_out is not None:
            status_out["arxiv"] = st
    except FetchSourceError as exc:
        if status_out is not None:
            status_out["arxiv"] = exc.status
        print(f"[WARN] arXiv query failed [{exc.status}]: {exc.detail}", file=sys.stderr)
        return []
    except Exception as exc:
        if status_out is not None:
            status_out["arxiv"] = "error"
        print(f"[WARN] arXiv query failed: {exc}", file=sys.stderr)
        return []
    ns = {"a": "http://www.w3.org/2005/Atom"}

    results: list[dict] = []
    for entry in root.findall("a:entry", ns):
        pub = (entry.findtext("a:published", "", ns) or "").strip()
        yr = int(pub[:4]) if len(pub) >= 4 and pub[:4].isdigit() else None
        if yr is not None and yr < year_from:
            continue
        title = " ".join((entry.findtext("a:title", "", ns) or "").split())
        abstract = " ".join((entry.findtext("a:summary", "", ns) or "").split())
        if len(abstract) < MIN_ABSTRACT_CHARS:
            continue
        if not custom_query and not _passes_category_purity(title, abstract, category):
            continue
        aid_url = (entry.findtext("a:id", "", ns) or "").strip()
        arxiv_id = aid_url.rsplit("/", 1)[-1] if "/" in aid_url else aid_url
        oa_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else None
        results.append({
            "doi": f"10.48550/arXiv.{arxiv_id.split('v')[0]}" if arxiv_id else None,
            "arxiv_id": arxiv_id,
            "title": title,
            "year": yr,
            "venue": "arXiv (physics.optics)",
            "category": category,
            "platform": _infer_platform(f"{title} {abstract}"),
            "band_nm": _infer_band(f"{title} {abstract}"),
            "fom_json": None,
            "read_depth": "abstract",
            "cited_by_count": 0,
            "is_oa": 1,
            "oa_url": oa_url,
            "local_path": None,
            "abstract": abstract,
        })
        if len(results) >= limit:
            break
    return results


def backfill_oa_and_citations(db_path: Path) -> tuple[int, int]:
    """Batch-query OpenAlex by DOI to populate cited_by_count, is_oa, oa_url, arxiv_id on existing DB rows."""
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")
    conn = sqlite3.connect(str(db_path))
    rows = conn.execute(
        """
        SELECT id, doi, fom_json FROM papers
        WHERE doi IS NOT NULL AND doi != ''
          AND (oa_url IS NULL OR cited_by_count = 0 OR is_oa = 0);
        """
    ).fetchall()
    total = len(rows)
    if total == 0:
        conn.close()
        return 0, 0

    doi_to_id: dict[str, int] = {}
    for pid, doi, _ in rows:
        doi_norm = doi.strip().lower().replace("https://doi.org/", "").replace("http://doi.org/", "")
        if doi_norm:
            doi_to_id[doi_norm] = pid

    doi_list = list(doi_to_id.keys())
    updated = 0
    chunk_size = 45
    cb = SourceCircuitBreaker()
    mailto = os.environ.get("OPENALEX_MAILTO", "").strip()
    for idx in range(0, len(doi_list), chunk_size):
        if cb.is_open("openalex"):
            print("[WARN] OpenAlex circuit breaker open; stopping backfill early.", file=sys.stderr)
            break
        chunk = doi_list[idx:idx + chunk_size]
        filter_str = "doi:" + "|".join(f"https://doi.org/{d}" for d in chunk)
        params = {
            "filter": filter_str,
            "per-page": "100",
            "select": "doi,cited_by_count,open_access,best_oa_location,locations",
        }
        if mailto:
            params["mailto"] = mailto
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
        try:
            raw_bytes, _ = _http_get(url, source="openalex", breaker=cb, use_cache=False)
            payload = json.loads(raw_bytes.decode("utf-8"))
        except Exception as exc:
            print(f"[WARN] Backfill batch {idx // chunk_size + 1} failed: {exc}", file=sys.stderr)
            continue
        for item in payload.get("results", []):
            d_raw = (item.get("doi") or "").strip().lower()
            d_norm = d_raw.replace("https://doi.org/", "").replace("http://doi.org/", "")
            pid = doi_to_id.get(d_norm)
            if pid is None:
                continue
            cited, is_oa, oa_url, arxiv_id = extract_oa_metadata(item)
            conn.execute(
                """
                UPDATE papers
                SET cited_by_count = ?,
                    is_oa = ?,
                    oa_url = COALESCE(?, oa_url),
                    arxiv_id = COALESCE(arxiv_id, ?)
                WHERE id = ?;
                """,
                (cited, is_oa, oa_url, arxiv_id, pid),
            )
            updated += 1
        conn.commit()
        time.sleep(0.45)

    # Fallback: copy cited_by_count from fom_json for any paper still at 0
    for pid, _, fom_raw in rows:
        if not fom_raw:
            continue
        try:
            d = json.loads(fom_raw)
            if isinstance(d, dict) and isinstance(d.get("cited_by_count"), int) and d["cited_by_count"] > 0:
                conn.execute(
                    "UPDATE papers SET cited_by_count = ? WHERE id = ? AND cited_by_count = 0;",
                    (d["cited_by_count"], pid),
                )
        except Exception:
            pass
    conn.commit()
    conn.close()
    return total, updated


def insert_papers(db_path: Path, papers: list[dict]) -> tuple[int, int]:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}. Run init_db.py first.")
    conn = sqlite3.connect(str(db_path))
    inserted, skipped = 0, 0
    try:
        for p in papers:
            dup = None
            if p["doi"]:
                dup = conn.execute("SELECT id FROM papers WHERE lower(doi) = lower(?);", (p["doi"],)).fetchone()
            if dup is None:
                dup = conn.execute("SELECT id FROM papers WHERE lower(title) = lower(?);", (p["title"],)).fetchone()
            if dup is not None:
                # Enrich existing paper's citation/OA metadata if missing
                conn.execute(
                    """
                    UPDATE papers
                    SET cited_by_count = CASE WHEN ? > coalesce(cited_by_count, 0) THEN ? ELSE cited_by_count END,
                        is_oa = CASE WHEN ? = 1 THEN 1 ELSE coalesce(is_oa, 0) END,
                        oa_url = COALESCE(oa_url, ?),
                        arxiv_id = COALESCE(arxiv_id, ?)
                    WHERE id = ?;
                    """,
                    (p["cited_by_count"], p["cited_by_count"], p["is_oa"], p["oa_url"], p["arxiv_id"], dup[0]),
                )
                skipped += 1
                continue
            conn.execute(
                """
                INSERT INTO papers (
                    doi, arxiv_id, title, year, venue, category, platform,
                    band_nm, fom_json, read_depth, cited_by_count, is_oa, oa_url,
                    local_path, abstract
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    p["doi"], p["arxiv_id"], p["title"], p["year"], p["venue"],
                    p["category"], p["platform"], p["band_nm"], p["fom_json"],
                    p["read_depth"], p["cited_by_count"], p["is_oa"], p["oa_url"],
                    p["local_path"], p["abstract"],
                ),
            )
            inserted += 1
        conn.commit()
    finally:
        conn.close()
    return inserted, skipped


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch high-purity public PIC metadata, OA links, and abstracts from OpenAlex / arXiv into pic_insight.db."
    )
    parser.add_argument(
        "--category", "-c", choices=list(CATEGORY_PROFILES.keys()),
        help="Target PIC category (all 6 categories treated equally)",
    )
    parser.add_argument("--query", "-q", type=str, default=None, help="Optional custom title keywords")
    parser.add_argument("--source", choices=["openalex", "arxiv", "both"], default="openalex", help="Metadata source (default: openalex)")
    parser.add_argument("--year-from", type=int, default=2018, help="Minimum publication year (default: 2018)")
    parser.add_argument("--limit", "-n", type=int, default=40, help="Max NEW papers to fetch per source (default: 40)")
    parser.add_argument("--fill-to", type=int, default=None, help="Top up target category until total papers in DB reaches this number")
    parser.add_argument("--max-pages", type=int, default=2, help="Max OpenAlex pages (200/page) per query (default: 2)")
    parser.add_argument("--all-venues", action="store_true", help="Do not restrict OpenAlex results to the top-10 PIC journal list")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY_S, help=f"Pacing delay in seconds between API requests (default: {DEFAULT_DELAY_S})")
    parser.add_argument("--no-cache", action="store_true", help="Bypass local TTL response cache under cache/openalex/")
    parser.add_argument("--backfill-oa", action="store_true", help="Backfill cited_by_count, is_oa, oa_url on existing DB papers and exit")
    parser.add_argument("--dry-run", action="store_true", help="Print fetched titles without writing to SQLite")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB path (default: {DEFAULT_DB})")
    args = parser.parse_args()

    if args.backfill_oa:
        total, updated = backfill_oa_and_citations(args.db)
        print(f"[OK] Backfill complete: checked={total}, updated={updated} ({args.db})")
        return

    if not args.category:
        parser.error("Provide --category <cat> (or use --backfill-oa).")

    existing_dois, existing_titles, existing_cat_cnt = _load_existing_keys(args.db, args.category)
    target_new = args.limit
    if args.fill_to is not None:
        target_new = max(0, args.fill_to - existing_cat_cnt)
        if target_new == 0:
            print(f"[OK] [{args.category}] Already has {existing_cat_cnt} papers (target={args.fill_to}); nothing to fetch.")
            return

    collected: list[dict] = []
    source_status: dict[str, str] = {}
    breaker = SourceCircuitBreaker()
    if args.source in ("openalex", "both"):
        collected.extend(
            fetch_from_openalex(
                category=args.category,
                year_from=args.year_from,
                limit=target_new,
                top_venues_only=not args.all_venues,
                custom_query=args.query,
                existing_dois=existing_dois,
                existing_titles=existing_titles,
                max_pages_per_query=args.max_pages,
                delay_s=max(0.0, args.delay),
                use_cache=not args.no_cache,
                breaker=breaker,
                status_out=source_status,
            )
        )
    if args.source in ("arxiv", "both"):
        collected.extend(
            fetch_from_arxiv(
                category=args.category,
                year_from=args.year_from,
                limit=target_new,
                custom_query=args.query,
                use_cache=not args.no_cache,
                breaker=breaker,
                status_out=source_status,
            )
        )

    status_summary = ", ".join(f"{k}={v}" for k, v in source_status.items()) or "none"
    if args.dry_run:
        print(f"[DRY-RUN] Fetched {len(collected)} new papers for category={args.category} | sources: {status_summary}")
        for i, p in enumerate(collected, 1):
            print(f"  [{i}] ({p['year']}) {p['venue']} [{p['platform']}] cited={p['cited_by_count']} oa={p['is_oa']}: {p['title']}")
        return

    ins, skp = insert_papers(args.db, collected)
    oa_cnt = sum(1 for p in collected if p["is_oa"] == 1)
    print(
        f"[OK] [{args.category}] Fetched {len(collected)} (OA={oa_cnt}) -> +{ins} inserted, "
        f"{skp} dup-updated | total_in_cat={existing_cat_cnt + ins} | sources: {status_summary} ({args.db})"
    )


if __name__ == "__main__":
    main()
