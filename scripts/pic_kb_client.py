"""Local SQLite + FTS5 query and equal-category coverage client for pic-insight (0-Token)."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT_DIR / "db" / "pic_insight.db"
ATLAS_DIR = ROOT_DIR / "data" / "atlas"

CATEGORIES = [
    ("source", "片上光源"),
    ("modulator", "光调制器"),
    ("passive", "无源波导与光路调控"),
    ("detector_sensor", "光电探测与片上传感"),
    ("nonlinear_quantum", "非线性与量子光子学"),
    ("compute_interconnect", "光计算、光互连与封装"),
]
VALID_CAT_KEYS = [c[0] for c in CATEGORIES]

# Integrated photonics domain synonym groups for automatic FTS5 query expansion.
# Every alias in a group is treated as equivalent when expanding user queries.
PIC_SYNONYM_GROUPS: tuple[tuple[str, ...], ...] = (
    ("TFLN", "LNOI", "lithium niobate", "LiNbO3"),
    ("TFLT", "lithium tantalate", "LiTaO3"),
    ("SiN", "Si3N4", "silicon nitride"),
    ("SOI", "silicon-on-insulator", "silicon photonics"),
    ("MRR", "microring", "micro-ring"),
    ("DFB", "distributed feedback"),
    ("PS-DFB", "phase-shifted DFB", "phase-shifted distributed feedback"),
    ("MZM", "Mach-Zehnder", "MZI"),
    ("PIC", "photonic integrated circuit"),
    ("III-V", "InP", "GaAs"),
    ("EO", "electro-optic", "Pockels"),
    ("TO", "thermo-optic"),
    ("DBR", "Bragg grating"),
    ("AWG", "arrayed waveguide grating"),
    ("SWG", "subwavelength grating"),
    ("OPA", "optical phased array"),
    ("Vernier", "vernier ring"),
    # Emerging solution-processed gain media: strictly isolated from epitaxial III-V QD (InAs/GaAs)
    ("CQD", "colloidal quantum dot", "PbS quantum dot"),
    ("perovskite", "halide perovskite"),
)

# Pre-build normalized lookup table: lowercase phrase/token -> full synonym tuple
_SYNONYM_LOOKUP: dict[str, tuple[str, ...]] = {}
_MULTIWORD_KEYS: list[tuple[tuple[str, ...], tuple[str, ...]]] = []

for _grp in PIC_SYNONYM_GROUPS:
    for _term in _grp:
        _norm = " ".join(_term.lower().split())
        _SYNONYM_LOOKUP[_norm] = _grp
        _parts = tuple(_norm.split())
        if len(_parts) > 1:
            _MULTIWORD_KEYS.append((_parts, _grp))
# Longest multi-word phrases matched first
_MULTIWORD_KEYS.sort(key=lambda item: -len(item[0]))

_FTS_OPERATORS = {"AND", "OR", "NOT"}
_QUERY_TOKEN_RE = re.compile(r'"([^"]+)"|(\S+)')


def _word_match(text: str | None, term: str) -> int:
    """Case-insensitive whole-token/phrase match so short PIC acronyms (SiN, EO, TO, PIC) avoid substring noise."""
    if not text or not term:
        return 0
    return 1 if re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", text, re.I) else 0


def _connect(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}. Run init_db.py first.")
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.create_function("word_match", 2, _word_match)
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


def _quote_fts_term(term: str) -> str:
    """Safely wrap a literal term or phrase for SQLite FTS5 (protects hyphens and spaces)."""
    cleaned = term.replace('"', "").strip()
    return f'"{cleaned}"' if cleaned else ""


def _tokenize_raw_query(raw_q: str) -> list[tuple[str, bool]]:
    """Return list of (token_text, was_quoted) preserving user-quoted phrases."""
    tokens: list[tuple[str, bool]] = []
    for m in _QUERY_TOKEN_RE.finditer(raw_q.strip()):
        quoted, bare = m.group(1), m.group(2)
        if quoted is not None:
            t = " ".join(quoted.split())
            if t:
                tokens.append((t, True))
        elif bare is not None:
            t = bare.strip()
            if t:
                tokens.append((t, False))
    return tokens


def _parse_query_units(raw_q: str, expand_synonyms: bool = True) -> list[tuple[str, list[str]]]:
    """Parse raw query into a sequence of ('OP', ['OR'|'AND'|'NOT']) or ('GROUP', [terms...])."""
    tokens = _tokenize_raw_query(raw_q)
    if not tokens:
        return []

    units: list[tuple[str, list[str]]] = []
    i = 0
    n = len(tokens)
    while i < n:
        tok, was_quoted = tokens[i]
        upper = tok.upper()

        # Preserve explicit boolean operators (not inside quotes)
        if not was_quoted and upper in _FTS_OPERATORS:
            # Avoid leading or duplicated operators
            if units and units[-1][0] != "OP":
                units.append(("OP", [upper]))
            i += 1
            continue

        if not expand_synonyms:
            units.append(("GROUP", [tok]))
            i += 1
            continue

        # 1. Try longest multi-word synonym phrase match across consecutive unquoted tokens
        matched_multi: tuple[int, tuple[str, ...]] | None = None
        if not was_quoted:
            for phrase_parts, syn_grp in _MULTIWORD_KEYS:
                plen = len(phrase_parts)
                if i + plen <= n:
                    window = tokens[i:i + plen]
                    if all(not q for _, q in window):
                        win_low = tuple(t.lower() for t, _ in window)
                        if win_low == phrase_parts:
                            matched_multi = (plen, syn_grp)
                            break

        if matched_multi is not None:
            plen, syn_grp = matched_multi
            units.append(("GROUP", list(syn_grp)))
            i += plen
            continue

        # 2. Try single token / quoted phrase lookup in synonym dictionary
        norm_key = " ".join(tok.lower().split())
        if norm_key in _SYNONYM_LOOKUP:
            units.append(("GROUP", list(_SYNONYM_LOOKUP[norm_key])))
        else:
            units.append(("GROUP", [tok]))
        i += 1

    # Trim trailing dangling operator if any
    while units and units[-1][0] == "OP":
        units.pop()
    return units


def build_fts_query(raw_q: str, expand_synonyms: bool = True) -> tuple[str, bool]:
    """Build a syntax-safe FTS5 MATCH expression. Returns (fts_query_str, did_expand)."""
    units = _parse_query_units(raw_q, expand_synonyms=expand_synonyms)
    if not units:
        return "", False

    did_expand = False
    expr_parts: list[str] = []
    for idx, (kind, vals) in enumerate(units):
        if kind == "OP":
            expr_parts.append(vals[0])
            continue

        # Insert implicit AND between adjacent term groups if no explicit operator was given
        if idx > 0 and units[idx - 1][0] == "GROUP":
            expr_parts.append("AND")

        quoted = [_quote_fts_term(v) for v in vals if _quote_fts_term(v)]
        if not quoted:
            continue
        if len(quoted) > 1:
            did_expand = True
            expr_parts.append("(" + " OR ".join(quoted) + ")")
        else:
            expr_parts.append(quoted[0])

    return " ".join(expr_parts), did_expand


def _build_like_condition(raw_q: str, columns: list[str], expand_synonyms: bool) -> tuple[str, list[str]]:
    """Build SQL LIKE clause honoring synonym expansion for non-FTS tables (e.g. problems)."""
    units = _parse_query_units(raw_q, expand_synonyms=expand_synonyms)
    if not units:
        return "", []

    sql_parts: list[str] = []
    params: list[str] = []
    for idx, (kind, vals) in enumerate(units):
        if kind == "OP":
            op = vals[0]
            if op == "NOT":
                sql_parts.append("AND NOT")
            else:
                sql_parts.append(op)
            continue

        if idx > 0 and units[idx - 1][0] == "GROUP":
            sql_parts.append("AND")

        term_clauses: list[str] = []
        for v in vals:
            col_or = " OR ".join(f"word_match({col}, ?)" for col in columns)
            term_clauses.append(f"({col_or})")
            params.extend([v] * len(columns))
        sql_parts.append("(" + " OR ".join(term_clauses) + ")")

    return "(" + " ".join(sql_parts) + ")", params


def query_table(
    conn: sqlite3.Connection,
    table: str,
    query: str | None,
    category: str | None,
    platform: str | None,
    limit: int,
    expand_synonyms: bool = True,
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
            fts_q, _ = build_fts_query(query, expand_synonyms=expand_synonyms)
            if fts_q:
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
            like_sql, like_params = _build_like_condition(query, ["t.title", "t.abstract", "t.platform"], expand_synonyms)
            if like_sql:
                where_clauses.append(like_sql)
                params.extend(like_params)
        sql = "SELECT t.* FROM papers t"
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        sql += " ORDER BY coalesce(t.cited_by_count, 0) DESC, t.year DESC, t.id DESC LIMIT ?;"
        params.append(limit)
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

    if table == "insights":
        if query:
            fts_q, _ = build_fts_query(query, expand_synonyms=expand_synonyms)
            if fts_q:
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
            like_sql, like_params = _build_like_condition(
                query, ["t.conflict", "t.mechanism", "t.quant_gain", "t.boundary", "t.platform"], expand_synonyms
            )
            if like_sql:
                where_clauses.append(like_sql)
                params.extend(like_params)
        sql = "SELECT t.* FROM insights t"
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        sql += " ORDER BY t.id DESC LIMIT ?;"
        params.append(limit)
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

    if table == "problems":
        if query:
            like_sql, like_params = _build_like_condition(
                query, ["t.title", "t.trigger_cond", "t.platform"], expand_synonyms
            )
            if like_sql:
                where_clauses.append(like_sql)
                params.extend(like_params)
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


def load_atlas_files(target: str) -> tuple[list[tuple[str, str]], int]:
    """Load Mechanism & Conflict Atlas markdown files relative to repository root."""
    raw = target.strip().lower()
    if not raw:
        raise ValueError("Empty --atlas target. Use 'index', 'all', or comma-separated category names.")

    if raw == "index":
        file_names = ["INDEX.md"]
    elif raw == "all":
        file_names = [f"{k}.md" for k in VALID_CAT_KEYS]
    else:
        tokens = [t.strip() for t in raw.split(",") if t.strip()]
        if not tokens:
            raise ValueError("Empty --atlas target. Use 'index', 'all', or comma-separated category names.")
        file_names = []
        seen: set[str] = set()
        for tok in tokens:
            if tok == "index":
                fname = "INDEX.md"
            elif tok in VALID_CAT_KEYS:
                fname = f"{tok}.md"
            else:
                valid_opts = ", ".join(["index", "all"] + VALID_CAT_KEYS)
                raise ValueError(f"Unknown --atlas target '{tok}'. Valid options: {valid_opts}")
            if fname not in seen:
                seen.add(fname)
                file_names.append(fname)

    loaded: list[tuple[str, str]] = []
    total_chars = 0
    for fname in file_names:
        fpath = ATLAS_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Atlas file not found: {fpath}")
        text = fpath.read_text(encoding="utf-8")
        loaded.append((fname, text))
        total_chars += len(text)
    return loaded, total_chars


def export_category_insights(
    conn: sqlite3.Connection,
    category: str,
    since_id: int = 0,
) -> list[dict]:
    """Export single-paper insights for one category ordered by id ASC for incremental atlas consolidation."""
    sql = (
        "SELECT i.id, i.paper_id, i.problem_id, i.category, i.platform, "
        "i.conflict, i.mechanism, i.quant_gain, i.boundary, "
        "p.year, p.venue, p.read_depth, p.band_nm, p.title, p.doi "
        "FROM insights i "
        "LEFT JOIN papers p ON i.paper_id = p.id "
        "WHERE i.category = ? AND i.id > ? "
        "ORDER BY i.id ASC;"
    )
    rows = conn.execute(sql, (category, since_id)).fetchall()
    return [dict(r) for r in rows]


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
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(
        description=(
            "Query pic-insight local SQLite + FTS5 database (with PIC synonym auto-expansion), "
            "load Mechanism & Conflict Atlas manuals, export category insights, or view coverage stats."
        )
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"SQLite DB path (default: {DEFAULT_DB})")
    parser.add_argument(
        "--atlas", type=str, default=None,
        help="Load Mechanism & Conflict Atlas: 'index', 'all', '<category>', or comma-separated categories (e.g. 'source,modulator')",
    )
    parser.add_argument(
        "--export-category", type=str, default=None,
        choices=VALID_CAT_KEYS,
        help="Export structured single-paper insights for one category to stdout for incremental atlas consolidation",
    )
    parser.add_argument(
        "--since-id", type=int, default=0,
        help="Only export insights with id > N when using --export-category (default: 0)",
    )
    parser.add_argument("--stats", action="store_true", help="Show coverage statistics, OA share, citations, and blind spots")
    parser.add_argument("--unextracted", action="store_true", help="Export pending papers that have no insights yet")
    parser.add_argument(
        "--sort", choices=["balanced", "cited", "recent"], default="balanced",
        help="Sorting strategy for --unextracted (default: balanced = half high-cited + half 2024-2026 recent)",
    )
    parser.add_argument("--oa-only", action="store_true", help="Filter --unextracted to legal OA papers with oa_url/arxiv_id")
    parser.add_argument("--query", "-q", type=str, default=None, help="Full-text search keyword(s)")
    parser.add_argument(
        "--no-expand", action="store_true",
        help="Disable PIC domain synonym auto-expansion for exact literal matching",
    )
    parser.add_argument(
        "--category", "-c", type=str, default=None,
        choices=VALID_CAT_KEYS,
        help="Filter by one of the 6 equal PIC categories",
    )
    parser.add_argument("--platform", "-p", type=str, default=None, help="Filter by material platform (e.g. SOI, SiN, TFLN, InP)")
    parser.add_argument("--table", "-t", type=str, default="all", choices=["all", "papers", "problems", "insights"], help="Target table(s)")
    parser.add_argument("--limit", "-n", type=int, default=10, help="Max results per table (default: 10)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")
    args = parser.parse_args()

    if args.atlas is not None:
        try:
            loaded, total_chars = load_atlas_files(args.atlas)
        except Exception as exc:
            print(f"[ERROR] {exc}", file=sys.stderr)
            sys.exit(1)
        if args.as_json:
            payload = {
                "target": args.atlas,
                "files": [{"name": name, "chars": len(text), "content": text} for name, text in loaded],
                "total_chars": total_chars,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return
        for idx, (fname, text) in enumerate(loaded):
            if idx > 0:
                print("\n" + "=" * 80 + "\n")
            print(text.rstrip())
        if args.atlas.strip().lower() == "all":
            print(f"\n[INFO] Total atlas size: {total_chars} chars across {len(loaded)} category manuals.")
        return

    try:
        conn = _connect(args.db)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        if args.export_category:
            rows = export_category_insights(conn, args.export_category, since_id=args.since_id)
            if args.as_json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                print(
                    f"=== EXPORT CATEGORY INSIGHTS: {args.export_category} "
                    f"(since_id={args.since_id}, count={len(rows)}) ==="
                )
                if not rows:
                    print("  (no matching insights)")
                for r in rows:
                    print(
                        f"\n[#{r['id']}] ({r.get('year') or '?'} | {r.get('venue') or '-'} | "
                        f"{r.get('platform') or '-'} | {r.get('read_depth') or '-'}) {r.get('title') or '(untitled)'}"
                    )
                    print(f"  DOI       : {r.get('doi') or '-'} | Band: {r.get('band_nm') or '-'}")
                    print(f"  Conflict  : {r['conflict']}")
                    print(f"  Mechanism : {r['mechanism']}")
                    print(f"  QuantGain : {r['quant_gain']}")
                    print(f"  Boundary  : {r['boundary']}")
            return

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

        expand_synonyms = not args.no_expand
        targets = ["papers", "problems", "insights"] if args.table == "all" else [args.table]
        result = {
            t: query_table(
                conn, t, args.query, args.category, args.platform, args.limit,
                expand_synonyms=expand_synonyms,
            )
            for t in targets
        }

        if args.as_json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return

        if args.query:
            fts_q, did_expand = build_fts_query(args.query, expand_synonyms=expand_synonyms)
            if did_expand:
                print(f"[INFO] PIC synonym expansion ON  -> FTS5: {fts_q}\n")
            elif args.no_expand:
                print(f"[INFO] PIC synonym expansion OFF -> FTS5: {fts_q}\n")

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
