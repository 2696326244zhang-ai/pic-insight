"""Legal OA half-fulltext 3-slice fetcher with automatic abstract fallback for pic-insight.

Compliance & Design Guarantees:
  - Strictly copyright-compliant: NEVER bypasses paywalls, CAPTCHAs, or anti-bot gates.
  - Only attempts fulltext download for papers where `is_oa = 1` and a legal `oa_url` or `arxiv_id` exists.
  - Automatic Fallback (No Broken Pipeline):
      * Closed-access papers (`is_oa = 0`) OR OA papers whose download/parse fails (403, timeout,
        anti-bot, broken link, short text) are NEVER dropped.
      * They are written to `cache/oa_sections/<paper_id>.txt` using the DB abstract with header:
          `[FALLBACK: ABSTRACT_ONLY] reason=<...>`
        so downstream extraction marks `read_depth = 'abstract'` honestly.
      * Successful legal OA extractions begin with:
          `[SOURCE: OA_FULLTEXT] source_url=<...>`
        so downstream extraction marks `read_depth = 'oa_fulltext'`.
  - Strips References / Acknowledgements / Disclosures and extracts ONLY 3 compact, high-value slices:
      1) Introduction ending (pain points & trade-offs)
      2) Design / Method / Fabrication (geometry, materials & process parameters)
      3) Discussion / Limitations / Conclusion (failure boundaries & trade-offs)
  - On-demand only: requires `--paper-ids` OR `--category ... --limit N` (never bulk-downloads the full DB).
"""

from __future__ import annotations

import argparse
import html as html_lib
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"
DEFAULT_OUT_DIR = ROOT_DIR / "cache" / "oa_sections"

# Import shared selection helpers from pic_kb_client
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pic_kb_client import CATEGORIES, query_unextracted_papers  # noqa: E402

USER_AGENT = "pic-insight/1.3 (+https://github.com/2696326244zhang-ai/pic-insight)"
DEFAULT_DELAY_S = 0.5
HOST_429_BREAKER_THRESHOLD = 2

# Tail markers where body text ends (only matched after the first 35% of document)
TAIL_CUT_RE = re.compile(
    r"(?:^|\n)\s*(?:\d+(?:\.\d+)?\.?\s+)?"
    r"(?:references|bibliography|acknowledg(?:e)?ments?|funding|disclosures?|"
    r"competing\s+interests?|conflict\s+of\s+interest|author\s+contributions?|"
    r"data\s+availability|code\s+availability|ethics\s+declarations?|"
    r"additional\s+information|supplementary\s+information|peer\s+review|"
    r"backmatter|notes\s+and\s+references)\b\s*[:.]?\s*(?:\n|$)",
    re.I,
)

# Section heading detector (works on both PDF-extracted lines and HTML headings)
SECTION_HEADING_RE = re.compile(
    r"^(?:(?:\d+(?:\.\d+)?|[IVX]+)\.?\s+)?"
    r"(introduction|background|overview|"
    r"results(?:\s+and\s+discussion)?|"
    r"design(?:\s+and\s+\w+)?|device\s+(?:design|structure|fabrication|architecture)|"
    r"working\s+principle|operating\s+principle|principle\s+and\s+\w+|theory(?:\s+and\s+\w+)?|architecture|"
    r"materials?\s+and\s+methods?|methods?|fabrication(?:\s+and\s+\w+)?|"
    r"experimental(?:\s+setup|\s+results|\s+section)?|simulation(?:\s+and\s+\w+)?|modeling|"
    r"discussion(?:\s+and\s+conclusions?|\s+and\s+outlook)?|"
    r"limitations?|"
    r"conclusions?(?:\s+and\s+outlook)?|summary(?:\s+and\s+outlook)?|outlook)"
    r"\s*[:.]?$",
    re.I,
)

# Anti-bot / paywall markers in HTML responses
BLOCK_MARKERS = (
    "verify you are human",
    "just a moment...",
    "cf-browser-verification",
    "enable javascript and cookies to continue",
    "captcha",
    "access denied",
    "subscribe to read",
    "purchase this article",
    "get access to this article",
    "institutional login",
    "shibboleth",
)

QUANT_DESIGN_RE = re.compile(
    r"\b(?:\d+(?:\.\d+)?\s*(?:nm|um|μm|µm|mm|cm|db|db/cm|ghz|mhz|thz|khz|hz|v|mv|mw|w|pj|fj|fs|ps|ns|k|°c|%)"
    r"|etch(?:ed|ing)?|sidewall|thickness|width|gap|cladding|lithography|ebl|duv|"
    r"deposit(?:ed|ion)?|anneal(?:ed|ing)?|waveguide|resonator|electrode|grating|"
    r"coupling|confinement|bandwidth|loss|q[- ]?factor|footprint|tolerance|fabrication|"
    r"v\s*pi|half-wave|extinction|responsivity|linewidth|threshold)\b",
    re.I,
)

LIMITATION_RE = re.compile(
    r"\b(?:limit(?:ed|ation|s|ing)?|trade-?off|bottleneck|challenge|drawback|disadvantage|"
    r"loss(?:es)?|roughness|tolerance|mismatch|thermal|drift|dispersion|crosstalk|"
    r"nonlinear|absorption|scattering|breakdown|scalability|footprint|power consumption|"
    r"in conclusion|in summary|however|although|whereas|future work|further improv|remain)\b",
    re.I,
)

NUMBERED_REF_LINE_RE = re.compile(r"^\s*(?:\[\d{1,4}\]|\d{1,4}\.)\s+[A-Z]")


class _ArticleHTMLParser(HTMLParser):
    """Lightweight stdlib HTML-to-text extractor that ignores navigation/scripts/references."""

    SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "header", "footer", "aside", "form", "button"}
    BLOCK_TAGS = {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "li", "br", "tr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.in_article = False
        self.has_article_tag = False
        self.article_chunks: list[str] = []
        self.all_chunks: list[str] = []
        self.citation_pdf_urls: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "meta":
            name = attr_map.get("name", "").lower()
            content = attr_map.get("content", "").strip()
            if name in ("citation_pdf_url", "bepress_citation_pdf_url") and content:
                if content not in self.citation_pdf_urls:
                    self.citation_pdf_urls.append(content)
            return

        # Skip known reference/bibliography sections in HTML
        cls_id = f"{attr_map.get('class', '')} {attr_map.get('id', '')} {attr_map.get('data-title', '')}".lower()
        if t in self.SKIP_TAGS or any(
            bad in cls_id for bad in ("reference", "bibliography", "citation-list", "c-article-references", "ref-list", "nav", "sidebar", "cookie")
        ):
            self.skip_depth += 1
            return

        if t in ("article", "main"):
            self.has_article_tag = True
            self.in_article = True

        if self.skip_depth == 0 and t in self.BLOCK_TAGS:
            sep = "\n\n" if t in ("p", "section", "h1", "h2", "h3", "h4", "article") else "\n"
            self.all_chunks.append(sep)
            if self.in_article:
                self.article_chunks.append(sep)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("article", "main"):
            self.in_article = False
        if self.skip_depth > 0 and t in self.SKIP_TAGS | {"section", "div", "ol", "ul"}:
            self.skip_depth = max(0, self.skip_depth - 1)
        if self.skip_depth == 0 and t in ("h1", "h2", "h3", "h4", "p"):
            self.all_chunks.append("\n")
            if self.in_article:
                self.article_chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if not data or not data.strip():
            return
        self.all_chunks.append(data)
        if self.in_article:
            self.article_chunks.append(data)

    def get_text(self) -> str:
        raw = "".join(self.article_chunks) if (self.has_article_tag and len("".join(self.article_chunks)) > 1500) else "".join(self.all_chunks)
        return html_lib.unescape(raw)


def _clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _strip_references_and_tail(text: str) -> str:
    """Cut off References / Acknowledgements / Disclosures and trailing numbered citations."""
    n = len(text)
    if n < 500:
        return text
    search_start = int(n * 0.35)
    m = TAIL_CUT_RE.search(text, pos=search_start)
    if m:
        text = text[:m.start()].rstrip()

    # Also trim trailing lines if the end still looks like a numbered reference list
    lines = text.splitlines()
    ref_run = 0
    cut_idx = len(lines)
    for i in range(len(lines) - 1, max(0, int(len(lines) * 0.5)), -1):
        ln = lines[i].strip()
        if not ln:
            continue
        if NUMBERED_REF_LINE_RE.match(ln) or re.search(r"\b(?:19|20)\d{2}\b.*\b(?:Opt\.|Nat\.|Phys\.|IEEE|ACS|pp\.|doi)\b", ln):
            ref_run += 1
            cut_idx = i
        else:
            if ref_run >= 4:
                lines = lines[:cut_idx]
            break
    else:
        if ref_run >= 4:
            lines = lines[:cut_idx]

    return "\n".join(lines).strip()


def _split_paragraphs(text: str) -> list[str]:
    # Merge wrapped PDF lines inside paragraphs while keeping blank-line paragraph breaks
    raw_blocks = re.split(r"\n\s*\n", text)
    paras: list[str] = []
    for blk in raw_blocks:
        cleaned = " ".join(ln.strip() for ln in blk.splitlines() if ln.strip())
        if len(cleaned) >= 40:
            paras.append(cleaned)
    return paras


def _parse_sections(text: str) -> list[tuple[str, str]]:
    """Split reference-stripped text into [(heading_name, body_text), ...]."""
    # Merge orphan section numerals like "II.\nFABRICATION" -> "II. FABRICATION"
    text = re.sub(r"(?:^|\n)\s*([IVX]{1,4}\.|\d+(?:\.\d+)?\.)\s*\n\s*([A-Za-z])", r"\n\1 \2", text)
    sections: list[tuple[str, list[str]]] = [("__preamble__", [])]
    for ln in text.splitlines():
        s = ln.strip()
        if 3 <= len(s) <= 80 and SECTION_HEADING_RE.match(s):
            sections.append((s, []))
        else:
            sections[-1][1].append(ln)
    return [(h, "\n".join(body).strip()) for h, body in sections if "\n".join(body).strip()]


def _take_tail_compact(text: str, budget: int) -> str:
    paras = _split_paragraphs(text)
    if not paras:
        return text[-budget:].strip()
    picked: list[str] = []
    total = 0
    for p in reversed(paras):
        if total + len(p) + 2 > budget and picked:
            break
        picked.append(p)
        total += len(p) + 2
    out = "\n\n".join(reversed(picked))
    if len(out) > budget:
        out = "..." + out[-(budget - 3):].lstrip()
    return out


def _select_scored_paragraphs(
    paras: list[str],
    pattern: re.Pattern[str],
    budget: int,
    exclude_set: set[str],
) -> str:
    scored: list[tuple[float, int, str]] = []
    for idx, p in enumerate(paras):
        if p in exclude_set or len(p) < 70:
            continue
        hits = len(pattern.findall(p))
        # Reward compact, information-dense paragraphs with numbers/units/mechanisms
        score = hits * 2.0 + min(len(re.findall(r"\b\d+(?:\.\d+)?\b", p)), 6) * 0.5
        scored.append((score, idx, p))

    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen_indices: list[int] = []
    total = 0
    for _, idx, p in scored:
        if total + len(p) + 2 > budget and chosen_indices:
            continue
        chosen_indices.append(idx)
        total += len(p) + 2
        if total >= int(budget * 0.88):
            break

    chosen_indices.sort()
    picked = [paras[i] for i in chosen_indices]
    for p in picked:
        exclude_set.add(p)
    out = "\n\n".join(picked)
    if len(out) > budget:
        out = out[:budget - 3].rstrip() + "..."
    return out


def extract_three_slices(raw_text: str, max_chars: int = 6200) -> dict[str, str]:
    """Extract the 3 high-value PIC research slices from cleaned, reference-stripped fulltext."""
    body = _strip_references_and_tail(_clean_text(raw_text))
    sections = _parse_sections(body)

    b1 = int(max_chars * 0.27)  # ~1670 chars: Intro ending
    b2 = int(max_chars * 0.42)  # ~2600 chars: Design/Method/Fabrication
    b3 = int(max_chars * 0.31)  # ~1930 chars: Discussion/Limitations/Conclusion

    intro_texts: list[str] = []
    design_texts: list[str] = []
    disc_texts: list[str] = []

    for heading, sec_body in sections:
        h_low = heading.lower()
        if any(k in h_low for k in ("introduction", "background", "overview")):
            intro_texts.append(f"[{heading}]\n{sec_body}")
        elif any(k in h_low for k in ("design", "principle", "theory", "device", "architecture", "method", "fabrication", "experiment", "simulation", "modeling")):
            design_texts.append(f"[{heading}]\n{sec_body}")
        elif any(k in h_low for k in ("discussion", "limitation", "conclusion", "summary", "outlook")):
            disc_texts.append(f"[{heading}]\n{sec_body}")

    all_paras = _split_paragraphs(body)
    used_paras: set[str] = set()

    # Slice 1: Introduction ending (pain points & trade-off framing)
    if intro_texts:
        s1_label = "Detected Introduction Section (Tail)"
        s1_text = _take_tail_compact("\n\n".join(intro_texts), b1)
    else:
        s1_label = "Structural Slice (Opening Problem Framing)"
        # Skip likely title/author/abstract header lines (first 1-2 short blocks), take early body paragraphs
        front_paras = all_paras[1:min(len(all_paras), 7)] if len(all_paras) > 3 else all_paras
        picked: list[str] = []
        tot = 0
        for p in front_paras:
            if tot + len(p) + 2 > b1 and picked:
                break
            picked.append(p)
            tot += len(p) + 2
        s1_text = "\n\n".join(picked)[:b1].strip()
    for p in _split_paragraphs(s1_text):
        used_paras.add(p)

    # Slice 2: Design / Method / Fabrication (core geometry & process numbers)
    if design_texts:
        s2_label = "Detected Design / Method / Fabrication Section"
        s2_paras = _split_paragraphs("\n\n".join(design_texts))
        s2_text = _select_scored_paragraphs(s2_paras, QUANT_DESIGN_RE, b2, used_paras)
        # Supplement with high-density quantitative design/device paragraphs if section was brief
        if len(s2_text) < int(b2 * 0.5):
            mid_start = max(1, int(len(all_paras) * 0.12))
            mid_end = max(mid_start + 1, int(len(all_paras) * 0.88))
            extra = _select_scored_paragraphs(
                all_paras[mid_start:mid_end], QUANT_DESIGN_RE, b2 - len(s2_text) - 4, used_paras
            )
            if extra:
                s2_text = (s2_text + "\n\n" + extra).strip() if s2_text else extra
                s2_label += " + Quantitative Device Supplement"
    else:
        s2_label = "Structural Slice (Highest Quantitative Design/Process Density)"
        mid_start = max(1, int(len(all_paras) * 0.15))
        mid_end = max(mid_start + 1, int(len(all_paras) * 0.85))
        s2_text = _select_scored_paragraphs(all_paras[mid_start:mid_end], QUANT_DESIGN_RE, b2, used_paras)

    # Slice 3: Discussion / Limitations / Conclusion (failure boundaries)
    if disc_texts:
        s3_label = "Detected Discussion / Limitations / Conclusion Section"
        s3_paras = _split_paragraphs("\n\n".join(disc_texts))
        s3_text = _select_scored_paragraphs(s3_paras, LIMITATION_RE, b3, used_paras)
        if len(s3_text) < 300:
            s3_text = _take_tail_compact("\n\n".join(disc_texts), b3)
    else:
        s3_label = "Structural Slice (Body Ending / Limitations & Outlook)"
        tail_start = max(0, int(len(all_paras) * 0.65))
        tail_paras = [p for p in all_paras[tail_start:] if p not in used_paras]
        s3_text = _take_tail_compact("\n\n".join(tail_paras or all_paras[-4:]), b3)

    return {
        "slice1_label": s1_label,
        "slice1": s1_text.strip(),
        "slice2_label": s2_label,
        "slice2": s2_text.strip(),
        "slice3_label": s3_label,
        "slice3": s3_text.strip(),
        "body_chars_after_ref_strip": str(len(body)),
    }


def _extract_pdf_bytes(data: bytes) -> str:
    try:
        import pymupdf  # type: ignore
    except ImportError:
        import fitz as pymupdf  # type: ignore
    doc = pymupdf.open(stream=data, filetype="pdf")
    try:
        return "\n\n".join((doc[i].get_text("text") or "") for i in range(len(doc)))
    finally:
        doc.close()


def _download_url(url: str, timeout: int = 12, max_wall_seconds: float = 20.0) -> tuple[bytes, str, str]:
    """Return (bytes, content_type, final_url) with strict socket and total wall-clock caps."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/pdf, text/html;q=0.9, */*;q=0.5",
        },
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        ctype = (resp.headers.get("Content-Type") or "").lower()
        final_url = resp.geturl()
        chunks: list[bytes] = []
        total = 0
        max_bytes = 20 * 1024 * 1024
        while total < max_bytes:
            if time.monotonic() - t0 > max_wall_seconds:
                raise TimeoutError(f"wall_timeout_{int(max_wall_seconds)}s")
            buf = resp.read(65536)
            if not buf:
                break
            chunks.append(buf)
            total += len(buf)
        return b"".join(chunks), ctype, final_url


def _try_fetch_legal_oa_text(
    paper: dict,
    host_429_counts: dict[str, int] | None = None,
) -> tuple[str | None, str | None, str]:
    """Attempt strictly legal OA retrieval with per-host 429 fast circuit breaking.

    Returns (fulltext_or_None, used_url_or_None, status_reason).
    """
    if int(paper.get("is_oa") or 0) != 1:
        return None, None, "closed_access (is_oa=0)"

    candidates: list[str] = []
    oa_url = (paper.get("oa_url") or "").strip()
    arxiv_id = (paper.get("arxiv_id") or "").strip()

    if oa_url:
        candidates.append(oa_url)
    if arxiv_id:
        arxiv_pdf = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
        if arxiv_pdf not in candidates:
            candidates.append(arxiv_pdf)

    if not candidates:
        return None, None, "no_legal_oa_url"

    reasons: list[str] = []
    visited: set[str] = set()
    idx = 0
    while idx < len(candidates) and idx < 4:
        url = candidates[idx]
        idx += 1
        if url in visited:
            continue
        visited.add(url)
        host = urllib.parse.urlparse(url).netloc.lower()
        if host_429_counts is not None and host_429_counts.get(host, 0) >= HOST_429_BREAKER_THRESHOLD:
            reasons.append(f"rate_limited_circuit_open({host})")
            continue

        try:
            data, ctype, final_url = _download_url(url)
            if host_429_counts is not None:
                host_429_counts[host] = 0
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and host_429_counts is not None:
                host_429_counts[host] = host_429_counts.get(host, 0) + 1
                reasons.append(f"rate_limited_429({host})")
            else:
                reasons.append(f"http_{exc.code}({host})")
            continue
        except TimeoutError:
            reasons.append(f"timeout({host})")
            continue
        except Exception as exc:
            reasons.append(f"net_err({type(exc).__name__})")
            continue

        # Case A: PDF payload
        if data[:5] == b"%PDF-" or "application/pdf" in ctype:
            try:
                text = _extract_pdf_bytes(data)
            except Exception as exc:
                reasons.append(f"pdf_parse_err({type(exc).__name__})")
                continue
            if len(text.strip()) >= 1800:
                return text, final_url, "ok_pdf"
            reasons.append(f"pdf_too_short({len(text.strip())}ch)")
            continue

        # Case B: HTML payload (check anti-bot/paywall first; never bypass)
        html_str = data.decode("utf-8", errors="ignore")
        low_head = html_str[:15000].lower()
        if any(m in low_head for m in BLOCK_MARKERS):
            reasons.append(f"blocked_or_paywall({urllib.parse.urlparse(final_url).netloc})")
            continue

        parser = _ArticleHTMLParser()
        try:
            parser.feed(html_str)
        except Exception as exc:
            reasons.append(f"html_parse_err({type(exc).__name__})")
            continue

        # Queue citation_pdf_url if present on this legal OA page and not yet visited
        for pdf_u in parser.citation_pdf_urls:
            abs_pdf = urllib.parse.urljoin(final_url, pdf_u)
            if abs_pdf not in visited and abs_pdf not in candidates:
                candidates.append(abs_pdf)

        txt = _clean_text(parser.get_text())
        if len(txt) >= 2500:
            return txt, final_url, "ok_html"
        reasons.append(f"html_too_short({len(txt)}ch)")

    return None, None, "; ".join(reasons) if reasons else "oa_fetch_failed"


def _write_cache_file(
    out_path: Path,
    paper: dict,
    source_tag: str,
    detail_note: str,
    slices: dict[str, str] | None,
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    header_lines = [
        f"{source_tag} {detail_note}".strip(),
        f"PAPER_ID: {paper['id']}",
        f"CATEGORY: {paper['category']} | PLATFORM: {paper.get('platform') or '-'} | YEAR: {paper.get('year') or '-'} | CITED: {paper.get('cited_by_count', 0)}",
        f"VENUE: {paper.get('venue') or '-'} | DOI: {paper.get('doi') or '-'} | IS_OA: {paper.get('is_oa', 0)}",
        f"TITLE: {paper['title']}",
        "=" * 78,
    ]
    if slices is not None:
        body_lines = [
            f"READ_DEPTH_FOR_IMPORT: oa_fulltext",
            f"BODY_CHARS_AFTER_REF_STRIP: {slices['body_chars_after_ref_strip']}",
            "",
            f"=== SLICE 1: INTRODUCTION ENDING ({slices['slice1_label']}) ===",
            slices["slice1"] or "(not detected)",
            "",
            f"=== SLICE 2: DESIGN / METHOD / FABRICATION ({slices['slice2_label']}) ===",
            slices["slice2"] or "(not detected)",
            "",
            f"=== SLICE 3: DISCUSSION / LIMITATIONS / CONCLUSION ({slices['slice3_label']}) ===",
            slices["slice3"] or "(not detected)",
        ]
    else:
        body_lines = [
            "READ_DEPTH_FOR_IMPORT: abstract",
            "",
            "=== ABSTRACT (AUTO-FALLBACK) ===",
            (paper.get("abstract") or "(empty)").strip(),
        ]
    content = "\n".join(header_lines + body_lines).strip() + "\n"
    out_path.write_text(content, encoding="utf-8")
    return len(content)


def _fetch_papers_by_ids(conn: sqlite3.Connection, ids: list[int]) -> list[dict]:
    if not ids:
        return []
    ph = ",".join("?" for _ in ids)
    rows = conn.execute(
        f"""
        SELECT id, doi, arxiv_id, title, year, venue, category, platform,
               band_nm, read_depth, insight_status,
               coalesce(cited_by_count, 0) AS cited_by_count,
               coalesce(is_oa, 0) AS is_oa, oa_url, abstract
        FROM papers WHERE id IN ({ph});
        """,
        ids,
    ).fetchall()
    by_id = {int(r["id"]): dict(r) for r in rows}
    return [by_id[i] for i in ids if i in by_id]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="On-demand legal OA 3-slice extractor with automatic abstract fallback (never drops a paper)."
    )
    parser.add_argument("--paper-ids", type=str, default=None, help="Comma-separated paper IDs, e.g. 12,34,56")
    parser.add_argument(
        "--category", "-c", type=str, default=None,
        choices=[c[0] for c in CATEGORIES],
        help="Select pending papers from one PIC category (must pair with --limit)",
    )
    parser.add_argument("--limit", "-n", type=int, default=5, help="Max papers to fetch when using --category (default: 5)")
    parser.add_argument(
        "--sort", choices=["balanced", "cited", "recent"], default="balanced",
        help="Selection sort mode when using --category (default: balanced)",
    )
    parser.add_argument("--oa-only", action="store_true", help="Only select is_oa=1 papers when using --category")
    parser.add_argument("--max-chars", type=int, default=6200, help="Compact total character budget for 3 slices (default: 6200)")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY_S, help=f"Pacing delay in seconds between fetches (default: {DEFAULT_DELAY_S})")
    parser.add_argument("--force", action="store_true", help="Re-fetch even if cache file already exists")
    parser.add_argument("--no-cache", action="store_true", help="Alias for --force (bypass cached slice files)")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help=f"Cache output directory (default: {DEFAULT_OUT_DIR})")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB path (default: {DEFAULT_DB})")
    args = parser.parse_args()
    bypass_cache = args.force or args.no_cache

    if not args.paper_ids and not args.category:
        parser.error("On-demand safety rule: provide --paper-ids <id1,id2,...> OR --category <cat> --limit <N>.")

    if not args.db.exists():
        print(f"[ERROR] Database not found: {args.db}", file=sys.stderr)
        sys.exit(1)

    conn = sqlite3.connect(str(args.db))
    conn.row_factory = sqlite3.Row
    try:
        if args.paper_ids:
            ids = [int(x.strip()) for x in args.paper_ids.split(",") if x.strip().isdigit()]
            papers = _fetch_papers_by_ids(conn, ids)
        else:
            papers = query_unextracted_papers(
                conn,
                category=args.category,
                platform=None,
                limit=args.limit,
                sort_mode=args.sort,
                oa_only=args.oa_only,
            )
    finally:
        conn.close()

    if not papers:
        print("[INFO] No matching papers selected.")
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    ok_oa = 0
    fallback_cnt = 0
    cached_skip = 0
    host_429_counts: dict[str, int] = {}

    print(f"=== pic-insight OA Half-Fulltext Fetch ({len(papers)} papers) ===", flush=True)
    for p in papers:
        out_path = args.out_dir / f"{p['id']}.txt"
        if not bypass_cache and out_path.exists() and out_path.stat().st_size > 0:
            first_line = out_path.read_text(encoding="utf-8").splitlines()[0]
            print(f"  [CACHED] paper_id={p['id']} -> {first_line}", flush=True)
            cached_skip += 1
            continue

        fulltext, used_url, reason = _try_fetch_legal_oa_text(p, host_429_counts=host_429_counts)
        if fulltext is not None:
            slices = extract_three_slices(fulltext, max_chars=args.max_chars)
            chars = _write_cache_file(
                out_path, p, "[SOURCE: OA_FULLTEXT]", f"via={reason} url={used_url}", slices
            )
            ok_oa += 1
            print(
                f"  [OA_FULLTEXT] paper_id={p['id']} ({p['year']}, cited={p['cited_by_count']}) "
                f"-> {chars}ch | via={reason} | s1={len(slices['slice1'])} s2={len(slices['slice2'])} s3={len(slices['slice3'])}",
                flush=True,
            )
        else:
            chars = _write_cache_file(
                out_path, p, "[FALLBACK: ABSTRACT_ONLY]", f"reason={reason}", None
            )
            fallback_cnt += 1
            print(
                f"  [FALLBACK: ABSTRACT_ONLY] paper_id={p['id']} ({p['year']}, cited={p['cited_by_count']}) "
                f"-> {chars}ch | reason={reason}",
                flush=True,
            )
        if args.delay > 0:
            time.sleep(args.delay)

    print(
        f"\nSummary: OA_FULLTEXT={ok_oa} | FALLBACK_ABSTRACT={fallback_cnt} | "
        f"SKIPPED_CACHED={cached_skip} | out_dir={args.out_dir}"
    )


if __name__ == "__main__":
    main()
