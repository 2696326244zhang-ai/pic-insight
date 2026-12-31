"""Validate and batch-import structured papers, problems, and 4-element insights into pic_insight.db."""

from __future__ import annotations

import argparse
import gzip
import json
import sqlite3
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"
DEFAULT_TEMPLATE = ROOT_DIR / "cache" / "import_template.json"

VALID_CATEGORIES = {
    "source",
    "modulator",
    "passive",
    "detector_sensor",
    "nonlinear_quantum",
    "compute_interconnect",
}
VALID_READ_DEPTHS = {"user_pdf", "oa_fulltext", "abstract"}
FOUR_ELEMENTS = ("conflict", "mechanism", "quant_gain", "boundary")

TEMPLATE_DATA = {
    "papers": [
        {
            "ref_id": "P1",
            "doi": "10.0000/example.pic.0001",
            "arxiv_id": "",
            "title": "Example Generic Silicon Nitride Low-Loss Waveguide Study (Replace with real paper)",
            "year": 2024,
            "venue": "Optica",
            "category": "passive",
            "platform": "SiN",
            "band_nm": "1550",
            "fom_json": {"propagation_loss_dB_per_cm": 0.05, "Q_loaded": 10000000},
            "read_depth": "oa_fulltext",
            "local_path": "",
            "abstract": "Concise summary based strictly on actually read text."
        }
    ],
    "problems": [
        {
            "ref_id": "PR1",
            "paper_ref": "P1",
            "category": "passive",
            "platform": "SiN",
            "title": "Sidewall scattering loss vs. tight bend radius in high-confinement waveguides",
            "trigger_cond": "Sub-micron waveguide width with standard dry-etch sidewall roughness at 1550 nm",
            "severity": 4
        }
    ],
    "insights": [
        {
            "paper_ref": "P1",
            "problem_ref": "PR1",
            "category": "passive",
            "platform": "SiN",
            "conflict": "Narrow single-mode waveguides suffer strong optical overlap with rough etched sidewalls, limiting propagation loss.",
            "mechanism": "Use wide multimode straight sections adiabatic-tapered into Euler bends to keep the fundamental mode away from sidewalls without exciting higher-order modes.",
            "quant_gain": "Reduces propagation loss by >5x compared to standard single-mode strips (replace with paper's exact figure or 'qualitative').",
            "boundary": "Applies to passive SiN/SOI routing around 1550 nm; requires taper length overhead and breaks down if bend radius is too tight for Euler curvature."
        }
    ],
    "skipped_paper_ids": []
}


def generate_template(template_path: Path) -> None:
    template_path.parent.mkdir(parents=True, exist_ok=True)
    template_path.write_text(json.dumps(TEMPLATE_DATA, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _nonempty(val) -> str:
    return str(val).strip() if val is not None else ""


def validate_payload(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Top-level JSON must be an object containing optional 'papers', 'problems', 'insights' lists."]

    for key in ("papers", "problems", "insights", "skipped_paper_ids"):
        if key in data and not isinstance(data[key], list):
            errors.append(f"Field '{key}' must be a JSON array.")
    for idx, spid in enumerate(data.get("skipped_paper_ids", []), 1):
        if not isinstance(spid, int):
            errors.append(f"skipped_paper_ids[{idx}] must be an integer paper id, got {spid!r}.")

    for i, p in enumerate(data.get("papers", []), 1):
        if not isinstance(p, dict):
            errors.append(f"papers[{i}] must be an object.")
            continue
        if not _nonempty(p.get("title")):
            errors.append(f"papers[{i}] missing non-empty 'title'.")
        cat = _nonempty(p.get("category"))
        if cat not in VALID_CATEGORIES:
            errors.append(f"papers[{i}] invalid category '{cat}'; must be one of {sorted(VALID_CATEGORIES)}.")
        rd = _nonempty(p.get("read_depth"))
        if rd not in VALID_READ_DEPTHS:
            errors.append(f"papers[{i}] invalid read_depth '{rd}'; must be one of {sorted(VALID_READ_DEPTHS)}.")

    for i, pr in enumerate(data.get("problems", []), 1):
        if not isinstance(pr, dict):
            errors.append(f"problems[{i}] must be an object.")
            continue
        cat = _nonempty(pr.get("category"))
        if cat not in VALID_CATEGORIES:
            errors.append(f"problems[{i}] invalid category '{cat}'.")
        if not _nonempty(pr.get("title")):
            errors.append(f"problems[{i}] missing non-empty 'title'.")
        if not _nonempty(pr.get("trigger_cond")):
            errors.append(f"problems[{i}] missing non-empty 'trigger_cond'.")
        sev = pr.get("severity", 3)
        if not isinstance(sev, int) or not (1 <= sev <= 5):
            errors.append(f"problems[{i}] severity must be integer 1..5, got {sev!r}.")

    for i, ins in enumerate(data.get("insights", []), 1):
        if not isinstance(ins, dict):
            errors.append(f"insights[{i}] must be an object.")
            continue
        cat = _nonempty(ins.get("category"))
        if cat not in VALID_CATEGORIES:
            errors.append(f"insights[{i}] invalid category '{cat}'.")
        for elem in FOUR_ELEMENTS:
            if not _nonempty(ins.get(elem)):
                errors.append(f"insights[{i}] violates 4-element protocol: missing non-empty '{elem}'.")

    return errors


def _find_existing_paper(conn: sqlite3.Connection, p: dict) -> int | None:
    doi = _nonempty(p.get("doi"))
    if doi:
        row = conn.execute("SELECT id FROM papers WHERE lower(doi) = lower(?);", (doi,)).fetchone()
        if row:
            return int(row[0])
    local_path = _nonempty(p.get("local_path"))
    if local_path:
        row = conn.execute("SELECT id FROM papers WHERE lower(local_path) = lower(?);", (local_path,)).fetchone()
        if row:
            return int(row[0])
    title = _nonempty(p.get("title"))
    year = p.get("year")
    if title and year is not None:
        row = conn.execute("SELECT id FROM papers WHERE lower(title) = lower(?) AND year = ?;", (title, year)).fetchone()
        if row:
            return int(row[0])
    elif title:
        row = conn.execute("SELECT id FROM papers WHERE lower(title) = lower(?);", (title,)).fetchone()
        if row:
            return int(row[0])
    return None


def import_json_to_db(json_path: Path, db_path: Path) -> dict[str, int]:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}. Run init_db.py first.")
    if json_path.suffix.lower() == ".gz":
        with gzip.open(json_path, "rt", encoding="utf-8") as fh:
            data = json.load(fh)
    else:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    errors = validate_payload(data)
    if errors:
        raise ValueError("Validation failed:\n  - " + "\n  - ".join(errors))

    stats = {
        "papers_inserted": 0, "papers_skipped": 0, "papers_fom_updated": 0,
        "papers_marked_extracted": 0, "papers_marked_skipped": 0,
        "problems_inserted": 0, "problems_skipped": 0,
        "insights_inserted": 0, "insights_skipped": 0,
    }
    paper_ref_map: dict[str, int] = {}
    problem_ref_map: dict[str, int] = {}

    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        # 1. Papers (insert new, or merge-update fom_json/band_nm if existing paper is enriched)
        for p in data.get("papers", []):
            existing_id = p.get("id")
            if existing_id is not None:
                row_check = conn.execute("SELECT id FROM papers WHERE id = ?;", (int(existing_id),)).fetchone()
                existing_id = int(row_check[0]) if row_check else None
            if existing_id is None:
                existing_id = _find_existing_paper(conn, p)

            if existing_id is not None:
                pid = existing_id
                stats["papers_skipped"] += 1
                new_fom = p.get("fom_json")
                new_band = _nonempty(p.get("band_nm")) or None
                new_depth = _nonempty(p.get("read_depth")) or None
                if new_fom or new_band or new_depth:
                    row_cur = conn.execute("SELECT fom_json, band_nm, read_depth FROM papers WHERE id = ?;", (pid,)).fetchone()
                    cur_fom_raw, cur_band, cur_depth = row_cur[0], row_cur[1], row_cur[2]
                    merged_fom_str = cur_fom_raw
                    if isinstance(new_fom, dict) and new_fom:
                        base_dict = {}
                        if cur_fom_raw:
                            try:
                                parsed = json.loads(cur_fom_raw)
                                if isinstance(parsed, dict):
                                    base_dict.update(parsed)
                            except Exception:
                                pass
                        base_dict.update(new_fom)
                        merged_fom_str = json.dumps(base_dict, ensure_ascii=False)
                    elif isinstance(new_fom, str) and new_fom.strip():
                        merged_fom_str = new_fom.strip()
                    final_band = new_band or cur_band
                    # Allow honest depth upgrade from abstract -> oa_fulltext (never silently downgrade)
                    final_depth = "oa_fulltext" if (cur_depth == "abstract" and new_depth == "oa_fulltext") else cur_depth
                    if merged_fom_str != cur_fom_raw or final_band != cur_band or final_depth != cur_depth:
                        conn.execute(
                            "UPDATE papers SET fom_json = ?, band_nm = ?, read_depth = ? WHERE id = ?;",
                            (merged_fom_str, final_band, final_depth, pid),
                        )
                        stats["papers_fom_updated"] += 1
            else:
                fom_val = p.get("fom_json")
                if isinstance(fom_val, (dict, list)):
                    fom_str = json.dumps(fom_val, ensure_ascii=False)
                else:
                    fom_str = _nonempty(fom_val) or None
                doi = _nonempty(p.get("doi")) or None
                cur = conn.execute(
                    """
                    INSERT INTO papers (
                        doi, arxiv_id, title, year, venue, category, platform,
                        band_nm, fom_json, read_depth, local_path, abstract
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        doi,
                        _nonempty(p.get("arxiv_id")) or None,
                        _nonempty(p.get("title")),
                        p.get("year"),
                        _nonempty(p.get("venue")) or None,
                        _nonempty(p.get("category")),
                        _nonempty(p.get("platform")) or None,
                        _nonempty(p.get("band_nm")) or None,
                        fom_str,
                        _nonempty(p.get("read_depth")),
                        _nonempty(p.get("local_path")) or None,
                        _nonempty(p.get("abstract")) or None,
                    ),
                )
                pid = int(cur.lastrowid)
                stats["papers_inserted"] += 1

            for alias in (_nonempty(p.get("ref_id")), _nonempty(p.get("doi")), _nonempty(p.get("title"))):
                if alias:
                    paper_ref_map[alias] = pid

        # 2. Problems
        for pr in data.get("problems", []):
            pid = pr.get("paper_id")
            if pid is None:
                pref = _nonempty(pr.get("paper_ref"))
                pid = paper_ref_map.get(pref)
                if pid is None and pref:
                    row = conn.execute("SELECT id FROM papers WHERE lower(doi)=lower(?) OR lower(title)=lower(?);", (pref, pref)).fetchone()
                    if row:
                        pid = int(row[0])

            cat = _nonempty(pr.get("category"))
            title = _nonempty(pr.get("title"))
            existing = conn.execute(
                "SELECT id FROM problems WHERE category = ? AND lower(title) = lower(?);",
                (cat, title),
            ).fetchone()
            if existing:
                pr_id = int(existing[0])
                stats["problems_skipped"] += 1
            else:
                cur = conn.execute(
                    """
                    INSERT INTO problems (paper_id, category, platform, title, trigger_cond, severity)
                    VALUES (?, ?, ?, ?, ?, ?);
                    """,
                    (
                        pid,
                        cat,
                        _nonempty(pr.get("platform")) or None,
                        title,
                        _nonempty(pr.get("trigger_cond")),
                        int(pr.get("severity", 3)),
                    ),
                )
                pr_id = int(cur.lastrowid)
                stats["problems_inserted"] += 1

            for alias in (_nonempty(pr.get("ref_id")), title):
                if alias:
                    problem_ref_map[alias] = pr_id

        # 3. Insights (strictly 4-element validated)
        for ins in data.get("insights", []):
            pid = ins.get("paper_id")
            if pid is None:
                pref = _nonempty(ins.get("paper_ref"))
                pid = paper_ref_map.get(pref)
                if pid is None and pref:
                    row = conn.execute("SELECT id FROM papers WHERE lower(doi)=lower(?) OR lower(title)=lower(?);", (pref, pref)).fetchone()
                    if row:
                        pid = int(row[0])

            pr_id = ins.get("problem_id")
            if pr_id is None:
                pr_ref = _nonempty(ins.get("problem_ref"))
                pr_id = problem_ref_map.get(pr_ref)

            cat = _nonempty(ins.get("category"))
            conflict = _nonempty(ins.get("conflict"))
            mechanism = _nonempty(ins.get("mechanism"))
            quant_gain = _nonempty(ins.get("quant_gain"))
            boundary = _nonempty(ins.get("boundary"))

            existing = conn.execute(
                "SELECT id FROM insights WHERE category = ? AND lower(conflict) = lower(?) AND lower(mechanism) = lower(?);",
                (cat, conflict, mechanism),
            ).fetchone()
            if existing:
                stats["insights_skipped"] += 1
            else:
                conn.execute(
                    """
                    INSERT INTO insights (paper_id, problem_id, category, platform, conflict, mechanism, quant_gain, boundary)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        pid,
                        pr_id,
                        cat,
                        _nonempty(ins.get("platform")) or None,
                        conflict,
                        mechanism,
                        quant_gain,
                        boundary,
                    ),
                )
                stats["insights_inserted"] += 1

            if pid is not None:
                cur_up = conn.execute(
                    "UPDATE papers SET insight_status = 'extracted' WHERE id = ? AND insight_status != 'extracted';",
                    (pid,),
                )
                stats["papers_marked_extracted"] += cur_up.rowcount

        # 4. Mark explicitly skipped papers so --unextracted never re-exports them
        for spid in data.get("skipped_paper_ids", []):
            cur_sk = conn.execute(
                "UPDATE papers SET insight_status = 'skipped' WHERE id = ? AND insight_status != 'extracted';",
                (int(spid),),
            )
            stats["papers_marked_skipped"] += cur_sk.rowcount

        conn.commit()
    finally:
        conn.close()

    return stats


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate 4-element PIC insights JSON and batch-import into pic_insight.db."
    )
    parser.add_argument("--input", type=Path, help="Path to structured .json or .json.gz file to import")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB path (default: {DEFAULT_DB})")
    parser.add_argument("--generate-template", action="store_true", help=f"Write blank JSON template to {DEFAULT_TEMPLATE}")
    parser.add_argument("--template-out", type=Path, default=DEFAULT_TEMPLATE, help="Custom output path for template")
    args = parser.parse_args()

    if args.generate_template:
        generate_template(args.template_out)
        print(f"[OK] Generated import template: {args.template_out}")
        if not args.input:
            return

    if not args.input:
        parser.error("Provide --input <file.json> or --generate-template.")

    try:
        stats = import_json_to_db(args.input, args.db)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] Import complete -> {args.db}")
    print(f"  papers   : +{stats['papers_inserted']} inserted, {stats['papers_skipped']} existing matched ({stats['papers_fom_updated']} fom_json/band enriched)")
    print(f"  status   : {stats['papers_marked_extracted']} -> extracted, {stats['papers_marked_skipped']} -> skipped")
    print(f"  problems : +{stats['problems_inserted']} inserted, {stats['problems_skipped']} duplicates skipped")
    print(f"  insights : +{stats['insights_inserted']} inserted, {stats['insights_skipped']} duplicates skipped")


if __name__ == "__main__":
    main()
