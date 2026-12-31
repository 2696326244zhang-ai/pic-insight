"""Optional incremental lightweight PDF extractor for pic-insight.

Not triggered by default; only runs when the user explicitly provides `--source <dir>`.
Recursively scans the specified folder, skips PDFs already cached or indexed in
pic_insight.db, and extracts ONLY the first 2 pages plus the detected conclusion/body-end
page into cache/user_extracts/. Never dumps PDF content to stdout.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CACHE = ROOT_DIR / "cache" / "user_extracts"
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"

CONCLUSION_PATTERNS = [
    re.compile(r"\b(?:conclusions?|concluding\s+remarks?|summary\s+and\s+outlook|summary|discussion\s+and\s+conclusion)\b", re.I),
    re.compile(r"(?:^|\n)\s*(?:\d+\.?\s*)?(?:结论|总结|结语|讨论与结论)"),
]
REF_ONLY_PATTERN = re.compile(r"^\s*(?:references|bibliography|acknowledg(?:e)?ments?|参考文献)\b", re.I)
REF_ENTRY_LINE_PATTERN = re.compile(r"^\s*(?:\[\d{1,4}\]|\d{1,4}\.)\s+\S")
REF_YEAR_CITE_PATTERN = re.compile(r"\((?:19|20)\d{2}[a-z]?\)|\b(?:19|20)\d{2}\b[;,.]")


def _load_pdf_backend():
    try:
        import pymupdf  # type: ignore
        return ("pymupdf", pymupdf)
    except ImportError:
        pass
    try:
        import fitz  # type: ignore
        return ("pymupdf", fitz)
    except ImportError:
        pass
    try:
        import pypdf  # type: ignore
        return ("pypdf", pypdf)
    except ImportError:
        pass
    return (None, None)


def clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _is_reference_page(text: str) -> bool:
    """Detect whether a page is predominantly a references/bibliography list (English or Chinese)."""
    stripped = text.strip()
    if not stripped:
        return True
    head = stripped[:160]
    if REF_ONLY_PATTERN.match(head):
        return True
    lines = [ln.strip() for ln in stripped.splitlines() if ln.strip()]
    if not lines:
        return True
    # Check numbered reference entries (e.g. '42. Author...' or '[12] Author...' or '163.D.Buterakos...')
    num_ref_hits = sum(1 for ln in lines if REF_ENTRY_LINE_PATTERN.match(ln))
    # Also handle compact translated citations like '163.D.Buterakos...' (no space after dot)
    compact_ref_hits = sum(1 for ln in lines if re.match(r"^\d{1,4}\.[A-Z\u4e00-\u9fff]", ln))
    year_hits = len(REF_YEAR_CITE_PATTERN.findall(stripped))
    doi_or_journal_hits = len(re.findall(r"\b(?:Phys\.|Opt\.|Nat\.|Appl\.|IEEE|ACS|Adv\.|Rev\.|Lett\.|doi:|arXiv|Vol\.|pp\.)\b", stripped))
    if (num_ref_hits + compact_ref_hits) >= 4:
        return True
    if year_hits >= 8 and doi_or_journal_hits >= 6:
        return True
    return False


def pick_conclusion_page(page_texts: list[str]) -> int | None:
    """Return 0-based index of the most likely conclusion/body-ending page (skipping reference pages)."""
    n = len(page_texts)
    if n <= 2:
        return None
    # 1. Search backwards for an explicit conclusion/summary heading on a non-reference page
    for idx in range(n - 1, 1, -1):
        txt = page_texts[idx]
        if any(pat.search(txt) for pat in CONCLUSION_PATTERNS) and not _is_reference_page(txt):
            return idx
    # 2. Fallback: walk backwards from the last page, skipping reference/bibliography pages
    for idx in range(n - 1, 1, -1):
        txt = page_texts[idx]
        if not _is_reference_page(txt):
            return idx
    # 3. Last resort: step back 1-2 pages from the end if all trailing pages looked citation-heavy
    return max(2, n - 2)


def extract_pdf_lightweight(pdf_path: Path, backend_name: str, backend_mod) -> tuple[int, list[int], str]:
    """Extract first 2 pages + conclusion page from a single PDF."""
    if backend_name == "pymupdf":
        doc = backend_mod.open(str(pdf_path))
        try:
            n_pages = len(doc)
            if n_pages == 0:
                return 0, [], ""
            # Read all page texts locally in memory only to locate the conclusion page
            # (never exposed to LLM context; only selected pages are written to cache)
            all_texts = [doc[i].get_text("text") or "" for i in range(n_pages)]
        finally:
            doc.close()
    elif backend_name == "pypdf":
        reader = backend_mod.PdfReader(str(pdf_path))
        n_pages = len(reader.pages)
        if n_pages == 0:
            return 0, [], ""
        all_texts = [(p.extract_text() or "") for p in reader.pages]
    else:
        raise RuntimeError("No PDF parser installed. Install `pymupdf` or `pypdf`.")

    selected = list(range(min(2, n_pages)))
    conc_idx = pick_conclusion_page(all_texts)
    if conc_idx is not None and conc_idx not in selected:
        selected.append(conc_idx)

    chunks = [
        f"SOURCE_FILE: {pdf_path.name}",
        f"SOURCE_PATH: {pdf_path}",
        f"TOTAL_PAGES: {n_pages}",
        f"EXTRACTED_PAGES_1BASED: {[i + 1 for i in selected]}",
        "=" * 72,
    ]
    for idx in selected:
        role = "FRONT_PAGE" if idx < 2 else "CONCLUSION_PAGE"
        chunks.append(f"\n--- PAGE {idx + 1} / {n_pages} ({role}) ---\n")
        chunks.append(clean_text(all_texts[idx]))

    return n_pages, [i + 1 for i in selected], "\n".join(chunks).strip() + "\n"


def get_indexed_local_paths(db_path: Path) -> set[str]:
    if not db_path.exists():
        return set()
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.execute("SELECT local_path FROM papers WHERE local_path IS NOT NULL AND local_path != '';")
        return {str(Path(r[0]).resolve()).lower() for r in cur.fetchall()}
    except sqlite3.Error:
        return set()
    finally:
        conn.close()


def safe_cache_filename(pdf_path: Path, seen_stems: set[str]) -> str:
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", pdf_path.stem).strip().rstrip(".")
    if not stem:
        stem = "unnamed_pdf"
    key = stem.lower()
    if key not in seen_stems:
        seen_stems.add(key)
        return f"{stem}.txt"
    short_hash = hashlib.sha1(str(pdf_path.resolve()).encode("utf-8")).hexdigest()[:6]
    return f"{stem}__{short_hash}.txt"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Optional utility: scan an explicitly specified PDF folder and extract first 2 pages + conclusion page into cache."
    )
    parser.add_argument("--source", type=Path, required=True, help="Explicitly provided PDF folder to scan (optional tool; no personal default path)")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE, help=f"Cache output directory (default: {DEFAULT_CACHE})")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB for incremental skip check (default: {DEFAULT_DB})")
    parser.add_argument("--force", action="store_true", help="Re-extract even if cache file already exists")
    args = parser.parse_args()

    backend_name, backend_mod = _load_pdf_backend()
    if backend_name is None:
        print("[ERROR] Neither `pymupdf` nor `pypdf` is installed. Please install one first.", file=sys.stderr)
        sys.exit(1)

    if not args.source.exists():
        print(f"[ERROR] Local literature directory does not exist: {args.source}", file=sys.stderr)
        sys.exit(1)

    args.cache_dir.mkdir(parents=True, exist_ok=True)
    indexed_paths = get_indexed_local_paths(args.db)

    pdf_files = sorted(
        [p for p in args.source.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf"],
        key=lambda p: str(p).lower(),
    )

    subdir_counts: Counter[str] = Counter()
    seen_stems: set[str] = set()
    extracted = 0
    skipped_cached = 0
    skipped_db = 0
    failed: list[tuple[str, str]] = []

    for pdf in pdf_files:
        rel_parent = pdf.parent.relative_to(args.source)
        bucket = "(root)" if str(rel_parent) == "." else str(rel_parent)
        subdir_counts[bucket] += 1

        out_name = safe_cache_filename(pdf, seen_stems)
        out_path = args.cache_dir / out_name
        norm_pdf = str(pdf.resolve()).lower()

        if not args.force and norm_pdf in indexed_paths:
            skipped_db += 1
            continue
        if not args.force and out_path.exists() and out_path.stat().st_size > 0:
            skipped_cached += 1
            continue

        try:
            _, _, content = extract_pdf_lightweight(pdf, backend_name, backend_mod)
            out_path.write_text(content, encoding="utf-8")
            extracted += 1
        except Exception as exc:
            failed.append((str(pdf.relative_to(args.source)), str(exc)))

    print(f"=== pic-insight Local PDF Lightweight Ingest Summary ===")
    print(f"PDF backend      : {backend_name}")
    print(f"Source directory : {args.source}")
    print(f"Cache directory  : {args.cache_dir}")
    print(f"Total PDFs found : {len(pdf_files)}")
    print(f"Newly extracted  : {extracted}")
    print(f"Skipped (cached) : {skipped_cached}")
    print(f"Skipped (in DB)  : {skipped_db}")
    print(f"Failed           : {len(failed)}")
    print("\nSubdirectory distribution:")
    if subdir_counts:
        for sub, cnt in sorted(subdir_counts.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"  - {sub}: {cnt}")
    else:
        print("  (no PDF files found)")

    if failed:
        print("\nFailed files:")
        for rel, err in failed:
            print(f"  [FAIL] {rel}: {err}")


if __name__ == "__main__":
    main()
