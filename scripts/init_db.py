"""Initialize the pic-insight SQLite + FTS5 database and optionally load a starter seed (.json or .json.gz)."""

from __future__ import annotations

import argparse
import gzip
import json
import sqlite3
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"
DEFAULT_SCHEMA = ROOT_DIR / "db" / "schema.sql"
DEFAULT_BACKLOG = ROOT_DIR / "outputs" / "ideas_backlog.md"
DEFAULT_CACHE = ROOT_DIR / "cache" / "oa_sections"

BACKLOG_HEADER = """# Integrated Photonics (PIC) Ideas Backlog

> Generated and maintained by `pic-insight`.
> All six PIC categories (`source`, `modulator`, `passive`, `detector_sensor`, `nonlinear_quantum`, `compute_interconnect`) are tracked equally.

---

"""


def _load_json_maybe_gz(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Seed file not found: {path}")
    if path.suffix.lower() == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    return json.loads(path.read_text(encoding="utf-8"))


def init_database(
    db_path: Path,
    schema_path: Path,
    backlog_path: Path,
    cache_dir: Path,
    force: bool = False,
) -> list[str]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)
    backlog_path.parent.mkdir(parents=True, exist_ok=True)

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")

    if force:
        for p in (db_path, Path(f"{db_path}-wal"), Path(f"{db_path}-shm")):
            if p.exists():
                p.unlink()

    schema_sql = schema_path.read_text(encoding="utf-8")
    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(schema_sql)
        conn.commit()
        cur = conn.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table', 'trigger') "
            "AND name NOT LIKE 'sqlite_%' ORDER BY type, name;"
        )
        objects = [row[0] for row in cur.fetchall()]
    finally:
        conn.close()

    if not backlog_path.exists():
        backlog_path.write_text(BACKLOG_HEADER, encoding="utf-8")

    return objects


def seed_database(db_path: Path, seed_path: Path) -> dict[str, int]:
    """Load starter seed (.json or .json.gz) preserving exact IDs, foreign keys, and FTS5 indexes."""
    payload = _load_json_maybe_gz(seed_path)
    papers = payload.get("papers", [])
    problems = payload.get("problems", [])
    insights = payload.get("insights", [])

    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = OFF;")
    try:
        existing_papers = conn.execute("SELECT COUNT(*) FROM papers;").fetchone()[0]
        if existing_papers > 0:
            raise RuntimeError(
                f"Database already contains {existing_papers} papers. "
                "Re-run with --force to rebuild from seed cleanly."
            )

        with conn:
            for p in papers:
                fom_val = p.get("fom_json")
                if isinstance(fom_val, (dict, list)):
                    fom_str = json.dumps(fom_val, ensure_ascii=False)
                else:
                    fom_str = fom_val
                conn.execute(
                    """
                    INSERT INTO papers (
                        id, doi, arxiv_id, title, year, venue, category, platform,
                        band_nm, fom_json, read_depth, insight_status,
                        cited_by_count, is_oa, oa_url, local_path, abstract, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, COALESCE(?, datetime('now')));
                    """,
                    (
                        p.get("id"),
                        p.get("doi"),
                        p.get("arxiv_id"),
                        p["title"],
                        p.get("year"),
                        p.get("venue"),
                        p["category"],
                        p.get("platform"),
                        p.get("band_nm"),
                        fom_str,
                        p["read_depth"],
                        p.get("insight_status", "pending"),
                        int(p.get("cited_by_count") or 0),
                        int(p.get("is_oa") or 0),
                        p.get("oa_url"),
                        None,
                        p.get("abstract"),
                        p.get("created_at"),
                    ),
                )

            for pr in problems:
                conn.execute(
                    """
                    INSERT INTO problems (
                        id, paper_id, category, platform, title, trigger_cond, severity
                    ) VALUES (?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        pr.get("id"),
                        pr.get("paper_id"),
                        pr["category"],
                        pr.get("platform"),
                        pr["title"],
                        pr["trigger_cond"],
                        int(pr.get("severity", 3)),
                    ),
                )

            for ins in insights:
                conn.execute(
                    """
                    INSERT INTO insights (
                        id, paper_id, problem_id, category, platform,
                        conflict, mechanism, quant_gain, boundary, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, COALESCE(?, datetime('now')));
                    """,
                    (
                        ins.get("id"),
                        ins.get("paper_id"),
                        ins.get("problem_id"),
                        ins["category"],
                        ins.get("platform"),
                        ins["conflict"],
                        ins["mechanism"],
                        ins["quant_gain"],
                        ins["boundary"],
                        ins.get("created_at"),
                    ),
                )

            # Explicitly rebuild FTS5 indexes for clean, consistent full-text search
            conn.execute("INSERT INTO papers_fts(papers_fts) VALUES('rebuild');")
            conn.execute("INSERT INTO insights_fts(insights_fts) VALUES('rebuild');")

        conn.execute("PRAGMA foreign_keys = ON;")
        fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_errors:
            raise RuntimeError(f"Foreign key check failed after seeding ({len(fk_errors)} errors).")

        return {
            "papers": conn.execute("SELECT COUNT(*) FROM papers;").fetchone()[0],
            "problems": conn.execute("SELECT COUNT(*) FROM problems;").fetchone()[0],
            "insights": conn.execute("SELECT COUNT(*) FROM insights;").fetchone()[0],
            "oa_fulltext": conn.execute("SELECT COUNT(*) FROM papers WHERE read_depth='oa_fulltext';").fetchone()[0],
        }
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Initialize pic-insight SQLite + FTS5 database and optionally seed from starter_seed.json(.gz)."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB path (default: {DEFAULT_DB})")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA, help=f"SQL schema path (default: {DEFAULT_SCHEMA})")
    parser.add_argument("--backlog", type=Path, default=DEFAULT_BACKLOG, help=f"Ideas backlog path (default: {DEFAULT_BACKLOG})")
    parser.add_argument("--seed", type=Path, default=None, help="Optional starter seed file (.json or .json.gz)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing SQLite DB before initializing/seeding")
    args = parser.parse_args()

    try:
        objects = init_database(args.db, args.schema, args.backlog, DEFAULT_CACHE, force=args.force)
        print(f"[OK] Database initialized: {args.db}")
        print(f"[OK] Backlog ready      : {args.backlog}")
        print(f"[OK] Cache dir ready    : {DEFAULT_CACHE}")
        print(f"[OK] Schema objects ({len(objects)}): {', '.join(objects)}")

        if args.seed:
            seed_stats = seed_database(args.db, args.seed)
            print(
                f"[OK] Seed loaded from   : {args.seed}\n"
                f"     papers={seed_stats['papers']} (oa_fulltext={seed_stats['oa_fulltext']}) | "
                f"problems={seed_stats['problems']} | insights={seed_stats['insights']} | FTS5 rebuilt"
            )
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
