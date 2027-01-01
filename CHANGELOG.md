# Changelog

All notable changes to `pic-insight` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.4.1] - 2027-01-01

### Added
- **Seed Corpus Expansion (`1,200 → 1,371` papers)** in [`data/starter_seed.json.gz`](data/starter_seed.json.gz): appended **171 verified, peer-reviewed flagship & foundational PIC journal articles (1994–2025, avg. 291.5 citations, 80.7% legal OA)** across all 6 balanced categories (`source` +28, `modulator` +23, `passive` +41, `detector_sensor` +26, `nonlinear_quantum` +22, `compute_interconnect` +31). Bridges prior starter-seed gaps in multidisciplinary top journals (*Nature*, *Science*, *Nature Communications*, *Nature Photonics*, *Nature Electronics*, *Science Advances*, *PRL*) and pre-2018 landmark papers, raising overall starter-seed average citations from `34.8` to `66.8` and OA share from `62.3%` to `64.6%`. All records were verified via Crossref and OpenAIRE Graph with canonical DOIs, complete abstracts (`>=120` chars), and zero duplicate entries; all existing `papers.id`, `problems.id`, and `insights.id` (`#6`–`#233`) remain strictly preserved so all 228 Atlas anchors stay intact.

### Changed
- Updated [`README.md`](README.md) and [`README_ZH.md`](README_ZH.md) to `v1.4.1` with updated starter-seed statistics, corpus badges, and Mermaid node counts.
- Updated [`.github/workflows/ci.yml`](.github/workflows/ci.yml) to assert the expanded seed corpus size (`>= 1,371` papers) alongside zero-dangling Atlas anchor checks (`228/228` unique IDs verified).

### Contributors
- **hudks** ([@2696326244zhang-ai](https://github.com/2696326244zhang-ai)) & **HORSSITE** ([@Horssite](https://github.com/Horssite)) — `v1.4.1` seed corpus curation & release co-authors.

## [1.4.0] - 2026-12-31

### Added
- **Mechanism & Conflict Atlas** ([`data/atlas/`](data/atlas/INDEX.md)): modular cross-paper synthesis consolidating all 228 grounded seed insights into 1 global index (`INDEX.md`, with high-frequency cross-domain transfer map) and 6 category manuals (`source.md`, `modulator.md`, `passive.md`, `detector_sensor.md`, `nonlinear_quantum.md`, `compute_interconnect.md`; 30 Mechanism Cards total, 5 per subfield). Each card preserves divergent literature regimes in a structured **Conflict & Divergence Matrix**, lists **Cross-Domain Transfer Hooks**, and cites machine-verified `[#id]` database anchors.
- **Atlas Loader & Incremental Export CLI** in [`scripts/pic_kb_client.py`](scripts/pic_kb_client.py): added `--atlas <index|all|cat1,cat2>` (resolved relative to repository root, usable from any working directory without requiring an initialized SQLite DB) and `--export-category <category>` with `--since-id <N>` for low-cost batch atlas consolidation after Mode A ingestion.
- **Offline CI Atlas Integrity & Zero-Dangling-Anchor Verification** in [`.github/workflows/ci.yml`](.github/workflows/ci.yml): verifies existence/non-emptiness of `INDEX.md` and all 6 category manuals, checks `--atlas index` and `--atlas source` CLI exit codes, and asserts that every `[#id]` anchor referenced in `data/atlas/*.md` exists in the seeded `insights` table (`0` invalid IDs).

### Changed
- Upgraded [`SKILL.md`](SKILL.md) to the **Macro-First + Two-Stage Decoupled Workflow**: mandatory `--atlas index` and target + adjacent atlas retrieval before single-paper FTS5 queries, explicit separation of Stage 1 (cross-domain divergent ideation via Transfer Hooks without premature manufacturing vetoes) from Stage 2 (hard-physics vetting via Conflict Matrices, `pic_calc.py`, `foundry_baselines.md`, and monotonicity-checked Kill-Switches), and a three-layer incremental consolidation rule for Mode A.
- Updated [`README.md`](README.md) and [`README_ZH.md`](README_ZH.md) to `v1.4` with the updated Mermaid workflow diagram, Mechanism & Conflict Atlas overview, `--atlas` / `--export-category` CLI examples, and repository tree.

## [1.3.0] - 2026-12-31

### Added
- **Deterministic Photonics Calculator** ([`scripts/pic_calc.py`](scripts/pic_calc.py)): zero-dependency Python stdlib CLI with `--json` output across four subcommands (`bragg` with explicit full vs. half stopband width and local dilution `eta_local <= 1`, `eo`, `gain` with exact `1 cm^-1 = 4.342945 dB/cm` conversion and PASS/FAIL margin, and `cavity`).
- **API Rate-Limit Governance & Local TTL Caching** across [`scripts/pic_web_search.py`](scripts/pic_web_search.py), [`scripts/fetch_openalex.py`](scripts/fetch_openalex.py), and [`scripts/fetch_oa_sections.py`](scripts/fetch_oa_sections.py): compliant `pic-insight/1.3` User-Agent, optional environment variables (`OPENALEX_MAILTO`, `CROSSREF_MAILTO`, `S2_API_KEY`) with zero hardcoded emails or keys, `--delay` pacing, bounded `Retry-After` backoff, consecutive-429 circuit breaking, local TTL caches under `cache/` (`--no-cache`), and explicit per-source status reporting (`ok` / `cached` / `rate_limited` / `timeout` / `error`).
- **Hybrid & Active Gain Media Baselines** in [`data/foundry_baselines.md`](data/foundry_baselines.md): neutral comparison of III-V epitaxial MQW/QD, rare-earth doped waveguides, colloidal quantum dots (CQD), and halide perovskites, codifying the baseline principle that photoluminescence (PL) does not equal net optical gain.
- **Emerging Light-Source Synonyms** in [`scripts/pic_kb_client.py`](scripts/pic_kb_client.py): added `CQD` / `colloidal quantum dot` / `PbS quantum dot`, `perovskite` / `halide perovskite`, `Vernier` / `vernier ring`, and `PS-DFB` / `phase-shifted DFB` / `phase-shifted distributed feedback`, with strict isolation preventing CQD conflation with epitaxial III-V QDs (`InAs`/`GaAs`/`epitaxial`).

### Changed
- Upgraded [`SKILL.md`](SKILL.md) with an Implicit Design Pipeline for natural-language requests, Tool-Verified Numerics via `scripts/pic_calc.py`, Kill-Switch physical upper-bound and monotonicity checks, Mode C multiphysics parasitic coupling audits, mandatory baseline audit tables, and degraded-source disclosure rules.
- Strengthened [`.github/workflows/ci.yml`](.github/workflows/ci.yml) with fully offline golden assertions for `scripts/pic_calc.py` and `CQD` / `PS-DFB` / `Vernier` synonym expansion and anti-conflation verification.
- Updated [`README.md`](README.md) and [`README_ZH.md`](README_ZH.md) to `v1.3` with updated architecture diagrams, calculator examples, optional API env-var guidance, and a transparent note on sparse starter-seed coverage for emerging solution-processed gain media.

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
