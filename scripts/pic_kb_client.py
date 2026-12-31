"""Local SQLite + FTS5 query and equal-category coverage client for pic-insight (0-Token)."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"

CATEGORIES = [
    ("source", "片上光源"),
    ("modulator", "光调制器"),
    ("passive", "无源波导与光路调控"),
    ("detector_sensor", "光电探测与片上传感"),
    ("nonlinear_quantum", "非线性与量子光子学"),
    ("compute_interconnect", "光计算、光互连与封装"),
]


def _connect(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}. Run init_db.py first.")
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def get_stats(conn: sqlite3.Connection) -> dict:
    per_cat = {}
    for cat_key, cat_zh in CATEGORIES:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS p_cnt,
                SUM(CASE WHEN coalesce(is_oa, 0) = 1 THEN 1 ELSE 0 END) AS oa_cnt,
                MIN(year) AS min_year,
                MAX(year) AS max_year,
                AVG(coalesce(cited_by_count, 0)) AS avg_cited
            FROM papers WHERE category = ?;
            """,
            (cat_key,),
        ).fetchone()
        p_cnt = int(row["p_cnt"] or 0)
        oa_cnt = int(row["oa_cnt"] or 0)
        pr_cnt = conn.execute("SELECT COUNT(*) FROM problems WHERE category = ?;", (cat_key,)).fetchone()[0]
        in_cnt = conn.execute("SELECT COUNT(*) FROM insights WHERE category = ?;", (cat_key,)).fetchone()[0]
        per_cat[cat_key] = {
            "label": cat_zh,
            "papers": p_cnt,
            "oa_papers": oa_cnt,
            "oa_pct": round(100.0 * oa_cnt / p_cnt, 1) if p_cnt else 0.0,
            "min_year": row["min_year"],
            "max_year": row["max_year"],
            "avg_cited": round(float(row["avg_cited"] or 0.0), 1),
            "problems": pr_cnt,
            "insights": in_cnt,
            "total_records": p_cnt + pr_cnt + in_cnt,
        }

    blind_spots = [
        k for k, v in per_cat.items()
        if v["papers"] == 0 or v["insights"] == 0
    ]

    platforms = [
        {"platform": r[0] or "(unspecified)", "count": r[1]}
        for r in conn.execute("SELECT platform, COUNT(*) AS c FROM papers GROUP BY platform ORDER BY c DESC;").fetchall()
    ]
    depths = [
        {"read_depth": r[0], "count": r[1]}
        for r in conn.execute("SELECT read_depth, COUNT(*) AS c FROM papers GROUP BY read_depth ORDER BY c DESC;").fetchall()
    ]
    statuses = [
        {"insight_status": r[0], "count": r[1]}
        for r in conn.execute("SELECT insight_status, COUNT(*) AS c FROM papers GROUP BY insight_status ORDER BY c DESC;").fetchall()
    ]

    tot_papers = sum(v["papers"] for v in per_cat.values())
    tot_oa = sum(v["oa_papers"] for v in per_cat.values())
    tot_avg_cited = conn.execute("SELECT AVG(coalesce(cited_by_count, 0)) FROM papers;").fetchone()[0] or 0.0

    return {
        "totals": {
            "papers": tot_papers,
            "oa_papers": tot_oa,
            "oa_pct": round(100.0 * tot_oa / tot_papers, 1) if tot_papers else 0.0,
            "avg_cited": round(float(tot_avg_cited), 1),
            "problems": sum(v["problems"] for v in per_cat.values()),
            "insights": sum(v["insights"] for v in per_cat.values()),
        },
        "by_category": per_cat,
        "blind_spot_categories": blind_spots,
        "by_platform": platforms,
        "by_read_depth": depths,
        "by_insight_status": statuses,
    }


def _safe_fts_query(raw_q: str) -> str:
    tokens = [t.strip().strip('"') for t in raw_q.split() if t.strip()]
    return " ".join(f'"{t}"' for t in tokens) if tokens else ""


def query_table(
    conn: sqlite3.Connection,
    table: str,
    query: str | None,
    category: str | None,
    platform: str | None,
    limit: int,
) -> list[dict]:
    where_clauses: list[str] = []
    params: list = []

    if category:
        where_clauses.append("t.category = ?")
        params.append(category)
    if platform:
        where_clauses.append("lower(coalesce(t.platform, '')) LIKE lower(?)")
        params.append(f"%{platform}%")

    if table == "papers":
        if query:
            fts_q = _safe_fts_query(query)
            sql = (
                "SELECT t.* FROM papers t JOIN papers_fts f ON t.id = f.rowid "
                "WHERE papers_fts MATCH ?"
            )
            q_params = [fts_q] + params
            if where_clauses:
                sql += " AND " + " AND ".join(where_clauses)
            sql += " ORDER BY bm25(papers_fts) LIMIT ?;"
            q_params.append(limit)
            try:
                rows = conn.execute(sql, q_params).fetchall()
                if rows:
                    return [dict(r) for r in rows]
            except sqlite3.OperationalError:
                pass
            where_clauses.append("(lower(t.title) LIKE lower(?) OR lower(coalesce(t.abstract,'')) LIKE lower(?))")
            params.extend([f"%{query}%", f"%{query}%"])
        sql = "SELECT t.* FROM papers t"
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        sql += " ORDER BY coalesce(t.cited_by_count, 0) DESC, t.year DESC, t.id DESC LIMIT ?;"
        params.append(limit)
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

    if table == "insights":
        if query:
            fts_q = _safe_fts_query(query)
            sql = (
                "SELECT t.* FROM insights t JOIN insights_fts f ON t.id = f.rowid "
                "WHERE insights_fts MATCH ?"
            )
            q_params = [fts_q] + params
            if where_clauses:
                sql += " AND " + " AND ".join(where_clauses)
            sql += " ORDER BY bm25(insights_fts) LIMIT ?;"
            q_params.append(limit)
            try:
                rows = conn.execute(sql, q_params).fetchall()
                if rows:
                    return [dict(r) for r in rows]
            except sqlite3.OperationalError:
                pass
            where_clauses.append(
                "(lower(t.conflict) LIKE lower(?) OR lower(t.mechanism) LIKE lower(?) "
                "OR lower(t.quant_gain) LIKE lower(?) OR lower(t.boundary) LIKE lower(?))"
            )
            params.extend([f"%{query}%"] * 4)
        sql = "SELECT t.* FROM insights t"
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        sql += " ORDER BY t.id DESC LIMIT ?;"
        params.append(limit)
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

    if table == "problems":
        if query:
            where_clauses.append("(lower(t.title) LIKE lower(?) OR lower(t.trigger_cond) LIKE lower(?))")
            params.extend([f"%{query}%", f"%{query}%"])
        sql = "SELECT t.* FROM problems t"
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        sql += " ORDER BY t.severity DESC, t.id DESC LIMIT ?;"
        params.append(limit)
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

    raise ValueError(f"Unsupported table: {table}")


def query_unextracted_papers(
    conn: sqlite3.Connection,
    category: str | None,
    platform: str | None,
    limit: int,
    sort_mode: str = "balanced",
    oa_only: bool = False,
) -> list[dict]:
    where_clauses = ["p.insight_status = 'pending'"]
    params: list = []
    if category:
        where_clauses.append("p.category = ?")
        params.append(category)
    if platform:
        where_clauses.append("lower(coalesce(p.platform, '')) LIKE lower(?)")
        params.append(f"%{platform}%")
    if oa_only:
        where_clauses.append("coalesce(p.is_oa, 0) = 1 AND (coalesce(p.oa_url, '') != '' OR coalesce(p.arxiv_id, '') != '')")

    base_select = (
        "SELECT p.id, p.doi, p.arxiv_id, p.title, p.year, p.venue, p.category, "
        "p.platform, p.band_nm, p.read_depth, p.insight_status, "
        "coalesce(p.cited_by_count, 0) AS cited_by_count, coalesce(p.is_oa, 0) AS is_oa, "
        "p.oa_url, p.fom_json, p.abstract "
        "FROM papers p WHERE " + " AND ".join(where_clauses)
    )

    if sort_mode == "cited":
        sql = base_select + " ORDER BY coalesce(p.cited_by_count, 0) DESC, p.year DESC, p.id ASC LIMIT ?;"
        return [dict(r) for r in conn.execute(sql, params + [limit]).fetchall()]

    if sort_mode == "recent":
        sql = base_select + " ORDER BY p.year DESC, coalesce(p.cited_by_count, 0) DESC, p.id ASC LIMIT ?;"
        return [dict(r) for r in conn.execute(sql, params + [limit]).fetchall()]

    # balanced: half high-cited classics + half 2024-2026 recent top papers (interleaved, deduplicated)
    half_cited = (limit + 1) // 2
    half_recent = limit - half_cited

    recent_sql = base_select + " AND p.year >= 2024 ORDER BY p.year DESC, coalesce(p.cited_by_count, 0) DESC, p.id ASC LIMIT ?;"
    recent_pool = [dict(r) for r in conn.execute(recent_sql, params + [max(limit, 10)]).fetchall()]

    cited_sql = base_select + " ORDER BY coalesce(p.cited_by_count, 0) DESC, p.year DESC, p.id ASC LIMIT ?;"
    cited_pool = [dict(r) for r in conn.execute(cited_sql, params + [max(limit * 2, 20)]).fetchall()]

    picked_cited: list[dict] = []
    picked_recent: list[dict] = []
    seen_ids: set[int] = set()

    for r in cited_pool:
        if len(picked_cited) >= half_cited:
            break
        if r["id"] not in seen_ids:
            seen_ids.add(r["id"])
            picked_cited.append(r)

    for r in recent_pool:
        if len(picked_recent) >= half_recent:
            break
        if r["id"] not in seen_ids:
            seen_ids.add(r["id"])
            picked_recent.append(r)

    # Interleave classic + recent cleanly
    merged: list[dict] = []
    for i in range(max(len(picked_cited), len(picked_recent))):
        if i < len(picked_cited):
            merged.append(picked_cited[i])
        if i < len(picked_recent):
            merged.append(picked_recent[i])

    # Top up if either pool was shorter than requested
    if len(merged) < limit:
        for r in cited_pool + recent_pool:
            if len(merged) >= limit:
                break
            if r["id"] not in seen_ids:
                seen_ids.add(r["id"])
                merged.append(r)

    return merged[:limit]


def print_stats_table(st: dict) -> None:
    tot = st["totals"]
    print("=== pic-insight Knowledge Base Coverage (6 Equal Categories) ===")
    print(
        f"Totals: papers={tot['papers']} (OA={tot['oa_papers']}, {tot['oa_pct']}%, avg_cited={tot['avg_cited']}) "
        f"| problems={tot['problems']} | insights={tot['insights']}\n"
    )
    print(
        f"{'Category':<21} {'Papers':>6} {'OA(%)':>11} {'Years':>9} {'AvgCit':>7} "
        f"{'Probs':>6} {'Ins':>5}  Status"
    )
    print("-" * 86)
    blinds = set(st["blind_spot_categories"])
    for key, info in st["by_category"].items():
        flag = "<- BLIND SPOT" if key in blinds else "OK"
        yr_str = f"{info['min_year'] or '-'}-{info['max_year'] or '-'}"
        oa_str = f"{info['oa_papers']}({info['oa_pct']:.0f}%)"
        print(
            f"{key:<21} {info['papers']:>6} {oa_str:>11} {yr_str:>9} {info['avg_cited']:>7.1f} "
            f"{info['problems']:>6} {info['insights']:>5}  {flag}"
        )
    if st["by_platform"]:
        print("\nBy platform:", ", ".join(f"{x['platform']}={x['count']}" for x in st["by_platform"]))
    if st["by_read_depth"]:
        print("By read_depth:", ", ".join(f"{x['read_depth']}={x['count']}" for x in st["by_read_depth"]))
    if st.get("by_insight_status"):
        print("By insight_status:", ", ".join(f"{x['insight_status']}={x['count']}" for x in st["by_insight_status"]))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Query pic-insight local SQLite + FTS5 database or view equal-category coverage stats."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB path (default: {DEFAULT_DB})")
    parser.add_argument("--stats", action="store_true", help="Show coverage statistics, OA share, citations, and blind spots")
    parser.add_argument("--unextracted", action="store_true", help="Export pending papers that have no insights yet")
    parser.add_argument(
        "--sort", choices=["balanced", "cited", "recent"], default="balanced",
        help="Sorting strategy for --unextracted (default: balanced = half high-cited + half 2024-2026 recent)",
    )
    parser.add_argument("--oa-only", action="store_true", help="Filter --unextracted to legal OA papers with oa_url/arxiv_id")
    parser.add_argument("--query", "-q", type=str, default=None, help="Full-text search keyword(s)")
    parser.add_argument(
        "--category", "-c", type=str, default=None,
        choices=[c[0] for c in CATEGORIES],
        help="Filter by one of the 6 equal PIC categories",
    )
    parser.add_argument("--platform", "-p", type=str, default=None, help="Filter by material platform (e.g. SOI, SiN, TFLN, InP)")
    parser.add_argument("--table", "-t", type=str, default="all", choices=["all", "papers", "problems", "insights"], help="Target table(s)")
    parser.add_argument("--limit", "-n", type=int, default=10, help="Max results per table (default: 10)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")
    args = parser.parse_args()

    try:
        conn = _connect(args.db)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        if args.stats:
            st = get_stats(conn)
            if args.as_json:
                print(json.dumps(st, ensure_ascii=False, indent=2))
            else:
                print_stats_table(st)
            return

        if args.unextracted:
            rows = query_unextracted_papers(
                conn, args.category, args.platform, args.limit,
                sort_mode=args.sort, oa_only=args.oa_only,
            )
            if args.as_json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                print(
                    f"=== UNEXTRACTED PAPERS ({len(rows)} rows, category={args.category or 'all'}, "
                    f"sort={args.sort}, oa_only={args.oa_only}) ==="
                )
                for r in rows:
                    oa_tag = "OA" if r.get("is_oa") else "Closed"
                    print(
                        f"\n[paper_id={r['id']}] ({r.get('year') or '?'}) [{r['category']}/{r.get('platform') or '-'}] "
                        f"cited={r.get('cited_by_count', 0)} | {oa_tag} | {r['title']}"
                    )
                    print(
                        f"  venue={r.get('venue') or '-'} | doi={r.get('doi') or '-'} | "
                        f"read_depth={r['read_depth']} | oa_url={r.get('oa_url') or '-'}"
                    )
                    print(f"  abstract: {r.get('abstract') or '(empty)'}")
            return

        targets = ["papers", "problems", "insights"] if args.table == "all" else [args.table]
        result = {t: query_table(conn, t, args.query, args.category, args.platform, args.limit) for t in targets}

        if args.as_json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return

        for tbl, rows in result.items():
            print(f"=== {tbl.upper()} ({len(rows)} hits) ===")
            if not rows:
                print("  (no matching records)\n")
                continue
            for r in rows:
                if tbl == "papers":
                    oa_tag = "OA" if r.get("is_oa") else "Closed"
                    print(
                        f"  [#{r['id']}] ({r.get('year') or '?'}) [{r['category']}/{r.get('platform') or '-'}] "
                        f"cited={r.get('cited_by_count', 0)} | {oa_tag} | {r['title']}"
                    )
                    print(f"       venue={r.get('venue') or '-'} | doi={r.get('doi') or '-'} | depth={r['read_depth']}")
                elif tbl == "problems":
                    print(f"  [#{r['id']}] (sev={r['severity']}) [{r['category']}/{r.get('platform') or '-'}] {r['title']}")
                    print(f"       trigger: {r['trigger_cond']}")
                elif tbl == "insights":
                    print(f"  [#{r['id']}] [{r['category']}/{r.get('platform') or '-'}] Conflict: {r['conflict']}")
                    print(f"       Mechanism : {r['mechanism']}")
                    print(f"       QuantGain : {r['quant_gain']}")
                    print(f"       Boundary  : {r['boundary']}")
            print()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
