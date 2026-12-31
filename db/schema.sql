PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS papers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    doi             TEXT UNIQUE,
    arxiv_id        TEXT,
    title           TEXT NOT NULL,
    year            INTEGER,
    venue           TEXT,
    category        TEXT NOT NULL,   -- source | modulator | passive | detector_sensor | nonlinear_quantum | compute_interconnect
    platform        TEXT,            -- SOI | SiN | TFLN | TFLT | InP | AlN | Hybrid | ...
    band_nm         TEXT,            -- e.g. "1310" / "1550" / "visible" / "NIR" / "2000"
    fom_json        TEXT,            -- JSON-formatted key figures of merit
    read_depth      TEXT NOT NULL CHECK (read_depth IN ('user_pdf', 'oa_fulltext', 'abstract')),
    insight_status  TEXT NOT NULL DEFAULT 'pending' CHECK (insight_status IN ('pending', 'extracted', 'skipped')),
    cited_by_count  INTEGER DEFAULT 0,
    is_oa           INTEGER DEFAULT 0,
    oa_url          TEXT,
    local_path      TEXT,
    abstract        TEXT,
    created_at      TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS problems (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id        INTEGER REFERENCES papers(id) ON DELETE SET NULL,
    category        TEXT NOT NULL,
    platform        TEXT,
    title           TEXT NOT NULL,
    trigger_cond    TEXT NOT NULL,
    severity        INTEGER DEFAULT 3 CHECK (severity BETWEEN 1 AND 5)
);

CREATE TABLE IF NOT EXISTS insights (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id        INTEGER REFERENCES papers(id) ON DELETE SET NULL,
    problem_id      INTEGER REFERENCES problems(id) ON DELETE SET NULL,
    category        TEXT NOT NULL,
    platform        TEXT,
    conflict        TEXT NOT NULL,   -- Element 1: physical conflict / paradox
    mechanism       TEXT NOT NULL,   -- Element 2: physical mechanism / structure / formula
    quant_gain      TEXT NOT NULL,   -- Element 3: quantitative gain vs. baseline
    boundary        TEXT NOT NULL,   -- Element 4: applicability & failure boundary
    created_at      TEXT DEFAULT (datetime('now'))
);

CREATE VIRTUAL TABLE IF NOT EXISTS insights_fts USING fts5(
    conflict, mechanism, quant_gain, boundary, platform, category,
    content='insights', content_rowid='id'
);

CREATE TRIGGER IF NOT EXISTS insights_ai AFTER INSERT ON insights BEGIN
    INSERT INTO insights_fts(rowid, conflict, mechanism, quant_gain, boundary, platform, category)
    VALUES (new.id, new.conflict, new.mechanism, new.quant_gain, new.boundary, new.platform, new.category);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS papers_fts USING fts5(
    title, abstract, venue, platform, category,
    content='papers', content_rowid='id'
);

CREATE TRIGGER IF NOT EXISTS papers_ai AFTER INSERT ON papers BEGIN
    INSERT INTO papers_fts(rowid, title, abstract, venue, platform, category)
    VALUES (new.id, new.title, new.abstract, new.venue, new.platform, new.category);
END;
