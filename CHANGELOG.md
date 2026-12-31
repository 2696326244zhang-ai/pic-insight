# Changelog

All notable changes to `pic-insight` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-12-31

### Added
- Bilingual documentation layout: English [`README.md`](README.md) as the default landing page paired with academic Simplified Chinese [`README_ZH.md`](README_ZH.md) and top-level language navigation links.
- Mermaid system architecture flowchart illustrating the end-to-end closed loop from public literature ingestion and FTS5 synonym search to Modes A, B, and C.
- Quick integration guides for major AI coding agents (Claude Code, Cursor, Windsurf, Cline, and Google Antigravity).
- Collapsible `<details>` Mode C quantitative audit and Kill-Switch example in both `README.md` and `README_ZH.md`.
- [`CHANGELOG.md`](CHANGELOG.md) following Keep a Changelog conventions.

### Changed
- Standardized all inline scientific notation across `README.md`, `README_ZH.md`, and `data/foundry_baselines.md` to GitHub-safe Unicode and HTML sub/superscripts (`raw $ = 0`) for reliable rendering across all Markdown viewers.
- Refined documentation wording into a formal academic and technical register.

## [1.1.0] - 2026-12-31

### Added
- **PIC Domain Synonym Auto-Expansion** in [`scripts/pic_kb_client.py`](scripts/pic_kb_client.py): built-in 15-group integrated photonics synonym dictionary (covering `TFLN/LNOI/LiNbO3`, `SiN/Si3N4/silicon nitride`, `SOI`, `MRR/microring`, `DFB`, `MZM/MZI`, `PIC`, `III-V/InP/GaAs`, `EO/Pockels`, `TO`, `DBR`, `TFLT`, `AWG`, `SWG`, `OPA`) with syntax-safe FTS5 `OR` grouping, `--no-expand` exact-match override, and whole-token `word_match` filtering on the `problems` table.
- **Foundry & Physical Baselines Reference** ([`data/foundry_baselines.md`](data/foundry_baselines.md)): quantitative engineering ranges for SOI, SiN, TFLN, and InP covering propagation loss, feature size, sidewall profile, thermo-optic/electro-optic tuning (`P_pi`, `V_pi*L`), 3-dB bandwidth, coupling loss, and thermal/heterogeneous integration bottlenecks.
- **Mode C Hard-Constraint Protocol** in [`SKILL.md`](SKILL.md): mandatory baseline alignment against `data/foundry_baselines.md` with automatic high-risk warnings and Kill-Switch triggers for unsubstantiated deviations ≥ 1 order of magnitude.
- **GitHub Actions CI** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)): automated verification on `push` and `pull_request` to `main` covering dependency installation, `py_compile`, clean seed database rebuild, `--stats` verification, and `LNOI` synonym query assertion.

## [1.0.0] - 2026-12-31

### Added
- Initial public release of `pic-insight` with zero-dependency Python 3.9+ core scripts (`init_db.py`, `pic_kb_client.py`, `fetch_openalex.py`, `fetch_oa_sections.py`, `import_insights.py`, `pic_web_search.py`, `ingest_local.py`).
- Curated public starter seed ([`data/starter_seed.json.gz`](data/starter_seed.json.gz)): 1,200 top-10 PIC journal articles (2018–2026, 200 per category across 6 equal subfields), 228 structured problems, and 228 four-element insights (85 legal OA section extracts + 143 abstracts).
- Venue-unrestricted all-time (`--years 0`) desensitized prior-art checker (`pic_web_search.py`) covering OpenAlex (all journals and conference proceedings) and arXiv `physics.optics`.
- SQLite + FTS5 schema ([`db/schema.sql`](db/schema.sql)) and three-mode Agent Skill protocol ([`SKILL.md`](SKILL.md)).
