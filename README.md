# pic-insight

English | [简体中文](README_ZH.md)

> **Integrated Photonics (PIC) Research Ideation, Mechanism & Conflict Atlas, Structured Literature Engine & Desensitized Prior-Art Checker**  
> An open-source Agent Skill and local SQLite + FTS5 knowledge base for integrated photonics research. Ships with a public starter seed of **1,371 peer-reviewed journal articles (1994–2026)**, **228 structured four-element insights (85 open-access section extracts + 143 abstracts)** consolidated into a **30-card conflict-preserving Mechanism & Conflict Atlas (`data/atlas/`)** across **6 balanced PIC subfields**, foundry physical baselines, a deterministic calculator, and a venue-unrestricted prior-art verification pipeline.

[![Release](https://img.shields.io/badge/release-v1.4.1-blue.svg)](CHANGELOG.md)
[![CI](https://github.com/2696326244zhang-ai/pic-insight/actions/workflows/ci.yml/badge.svg)](https://github.com/2696326244zhang-ai/pic-insight/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B%20(stdlib%20core)-brightgreen.svg)](#quick-start)
[![Corpus](https://img.shields.io/badge/corpus-1%2C371%20papers%20%7C%20228%20insights%20%7C%2030%20atlas%20cards-orange.svg)](#six-balanced-pic-subfields-starter-seed)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Overview & Architecture

General-purpose LLM workflows in photonic integrated circuits (PIC) frequently suffer from three limitations: qualitative summaries lacking quantitative evidence, incomplete novelty checks that miss conference proceedings or specialized journals, and idealized device proposals that overlook foundry tolerances or coupled physical trade-offs.

`pic-insight` addresses these gaps by pairing a local zero-token SQLite + FTS5 literature insight engine with domain-specific physical baselines and structured agent protocols.

```mermaid
flowchart TD
    subgraph KB["1. Public Knowledge Base (0-Token Local Query)"]
        A1["data/starter_seed.json.gz (1,371 Papers / 228 Insights)"]
        A2["scripts/fetch_openalex.py & fetch_oa_sections.py"]
        A1 --> DB[("db/pic_insight.db (SQLite + FTS5)")]
        A2 --> DB
        DB --> KBC["scripts/pic_kb_client.py (FTS5 + Synonym Expansion + --export-category)"]
        DB -->|"Batch Incremental Consolidation"| ATLAS["data/atlas/ (30-Card Mechanism & Conflict Atlas, Conflict-Preserving)"]
    end

    subgraph TWOSTAGE["2. Macro-First Two-Stage Workflow (SKILL.md)"]
        S1["Stage 1: Cross-Domain Ideation (--atlas index + Transfer Hooks + G01-G06)"]
        S2["Stage 2: Hard-Physics Vetting (Conflict Matrix + pic_calc + Baselines + Kill-Switch)"]
        S1 --> S2
    end

    ATLAS -->|"Macro-First Retrieval"| S1
    ATLAS -->|"Condition Divergence Check"| S2
    KBC -->|"Fine-Grained Single-Paper Precedents"| S1
    KBC -->|"Mode A Survey & Export"| ATLAS
    CALC["scripts/pic_calc.py (Deterministic Bragg / EO / Gain / Cavity)"] --> S2
    FB["data/foundry_baselines.md (SOI / SiN / TFLN / InP + Active Gain)"] --> S2
    WS["scripts/pic_web_search.py (--years 0 All-Venues + TTL Cache + 429 Breaker)"] --> S2
    S2 --> OUT["outputs/ideas_backlog.md (Scored Proposals, Baseline Audits & Kill-Switches)"]
```

### Key Capabilities

- **Mechanism & Conflict Atlas (`v1.4`)**: [`data/atlas/`](data/atlas/INDEX.md) consolidates all 228 grounded seed insights into 1 lightweight global index (`INDEX.md`) and 6 category manuals (30 Mechanism Cards total, 5 per subfield). Every card explicitly preserves conflicting literature results in a structured **Conflict & Divergence Matrix** (rather than averaging contradictions), exposes **Cross-Domain Transfer Hooks**, and cites machine-verified database anchors (`[#id]`) audited offline in CI (`0` dangling IDs).
- **Macro-First Two-Stage Workflow (`v1.4`)**: Mode B and the implicit natural-language design pipeline retrieve the global Atlas (`--atlas index` and target + adjacent category manuals) before narrow single-paper FTS5 queries, and explicitly decouple **Stage 1 (Cross-Domain Ideation)** from **Stage 2 (Hard-Physics Vetting)** via Conflict Matrices, `pic_calc.py`, `foundry_baselines.md`, and monotonicity-checked Kill-Switches. Mode A follows a three-layer incremental evolution rule using `--export-category --since-id` to avoid per-paper protocol churn.
- **Six Balanced PIC Subfields**: Balanced coverage across `source`, `modulator`, `passive`, `detector_sensor`, `nonlinear_quantum`, and `compute_interconnect` (222–241 peer-reviewed journal papers and 36–41 structured insights per subfield, spanning 2018–2026 core PIC journals plus 171 seminal & flagship multidisciplinary articles from *Nature*, *Science*, *Nature Communications*, *Nature Photonics*, *Science Advances*, *PRL*, etc.). Research blind spots are identified dynamically from database statistics.
- **Zero-Dependency Local Search & PIC Synonym Expansion (`v1.1`)**: Core indexing, search, and prior-art scripts require only the Python 3.9+ standard library. Built-in PIC synonym groups (`TFLN / LNOI / lithium niobate / LiNbO3`, `SiN / Si3N4 / silicon nitride`, `MRR / microring / micro-ring`, `MZM / Mach-Zehnder / MZI`, etc.) expand automatically into syntax-safe FTS5 `OR` queries (disable with `--no-expand`).
- **Deterministic Photonics Calculator (`v1.3`)**: [`scripts/pic_calc.py`](scripts/pic_calc.py) (Python stdlib only, `--json` supported) removes LLM arithmetic and unit-conversion errors across four subcommands: `bragg` (explicitly separating full vs. half stopband width and local dilution η<sub>local</sub> ≤ 1), `eo`, `gain` (exact `1 cm⁻¹ = 4.342945 dB/cm` conversion and net modal gain PASS/FAIL), and `cavity` (FSR, Q, linewidth, and loss consistency).
- **Rate-Limit Governance & Degraded-Source Disclosure (`v1.3`)**: External academic API scripts (`pic_web_search.py`, `fetch_openalex.py`, `fetch_oa_sections.py`) enforce compliant `User-Agent` headers, optional environment variables (`OPENALEX_MAILTO`, `CROSSREF_MAILTO`, `S2_API_KEY`), `--delay` pacing, bounded `Retry-After` backoff, consecutive-429 circuit breaking, local TTL caching under `cache/`, and explicit per-source status reporting (`ok` / `cached` / `rate_limited` / `timeout` / `error`).
- **Foundry & Active Gain Media Baselines (`v1.1` / `v1.3`)**: [`data/foundry_baselines.md`](data/foundry_baselines.md) compiles physical and process baselines for SOI, SiN, TFLN, and InP alongside hybrid/active gain media (III-V epitaxial MQW/QD, rare-earth doped waveguides, colloidal quantum dots, and halide perovskites, explicitly enforcing PL ≠ net optical gain). Mode C and the implicit natural-language design pipeline benchmark proposals against these baselines and audit multiphysics parasitic coupling.
- **Venue-Unrestricted All-Time Prior-Art Check**: While the local corpus focuses on top-10 PIC journals for insight density, `scripts/pic_web_search.py` searches OpenAlex across **all journals and conferences** (including *Optics Communications*, *Applied Optics*, *IEEE PTL/PJ*, *MDPI*, *CLEO/OFC/ECOC*) plus arXiv `physics.optics` (and optional Crossref / Semantic Scholar), supporting `--years 0` all-time queries with desensitized technical keywords only.

### Six Balanced PIC Subfields (Starter Seed)

The 1,371-paper starter seed combines **1,200 core articles (2018–2026)** from 10 major integrated photonics journals (*Nature Photonics*, *Optica*, *Light: Science & Applications*, *Laser & Photonics Reviews*, *ACS Photonics*, *Photonics Research*, *Optics Express*, *Optics Letters*, *Journal of Lightwave Technology*, and *Nanophotonics*) with **171 seminal & flagship multidisciplinary/PIC journal articles (1994–2025, avg. 291.5 citations, 80.7% OA)** across *Nature*, *Science*, *Nature Communications*, *Nature Photonics*, *Nature Electronics*, *Science Advances*, *Optica*, and *PRL* (verified via Crossref and OpenAIRE Graph):

| Category (`category`) | Scope | Papers | OA Share | Avg. Citations | OA Extracts Read | Problems | Insights | Pending |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`source`** | On-chip lasers & amplifiers (III-V hybrid, rare-earth, DFB/DBR, ECL) | 228 | 70% | 53.9 | 14 | 37 | 37 | 178 |
| **`modulator`** | Electro-optic, thermo-optic, acousto-optic, and slow-light modulators | 223 | 60% | 69.2 | 12 | 38 | 38 | 173 |
| **`passive`** | Waveguides, couplers, AWGs, SWGs, bends, crossings, switches | 241 | 58% | 59.3 | 12 | 41 | 41 | 191 |
| **`detector_sensor`** | Waveguide PDs, on-chip spectrometers, OPAs, LiDAR, biosensors | 226 | 58% | 59.0 | 8 | 37 | 37 | 176 |
| **`nonlinear_quantum`** | Kerr/EO microcombs, SHG/OPO, integrated quantum photonics | 222 | 69% | 75.9 | 24 | 39 | 39 | 172 |
| **`compute_interconnect`** | Optical neural networks, reservoir computing, CPO, packaging | 231 | 73% | 84.2 | 15 | 36 | 36 | 181 |
| **Total** | **6 Balanced Subfields** | **1,371** | **64.6%** | **66.8** | **85** | **228** | **228** | **1,071** |

> **Corpus Coverage Note**: The 1,371-paper starter seed reflects mainstream PIC and flagship multidisciplinary journal publication volume and therefore has relatively sparse local coverage of emerging solution-processed gain media (e.g., colloidal quantum dots or halide perovskites). When investigating these material systems, combine local search with `scripts/fetch_openalex.py` and `scripts/pic_web_search.py --years 0`.

---

## Quality Control & Anti-Hallucination Safeguards

1. **Four-Element Structured Insight Validation**: `scripts/import_insights.py` rejects any insight missing `conflict`, `mechanism`, `quant_gain` (exact figure vs. baseline, or `qualitative`; reviews require explicit hard ceilings marked `(Review)`), or `boundary` (platform, wavelength, and failure limits).
2. **Legal OA 3-Slice Extraction with Automatic Abstract Fallback**: `scripts/fetch_oa_sections.py` fetches full text only for legally open-access links (`is_oa = 1`) and strips references to retain three compact sections (`[SOURCE: OA_FULLTEXT]`). Closed-access or restricted URLs never bypass paywalls; they automatically fall back to the stored abstract (`[FALLBACK: ABSTRACT_ONLY]`, recorded as `read_depth = "abstract"` with explicit `Abstract-only limit`).
3. **Desensitized Multi-Synonym Prior-Art Verification**: Mode B final review and Mode C audits require at least two distinct synonym/mechanism queries using `--years 0`. Claims of "first-ever / unpublished" are prohibited; every report documents search scope, query strings, closest prior art, and copy-paste Google Scholar verification queries.
4. **Calibrated Scoring & Quantitative Kill-Switches**: Five-dimensional scores follow an anti-inflation scale (`2.5–3.0` standard publishable, `3.5–4.0` competitive top-journal candidate, `4.5–5.0` rare paradigm shift), paired with explicit first-pass simulation stop criteria.

---

## Quick Start

### 1. Clone and Initialize the Local Database

Only **Python 3.9+ standard library** is required for core indexing, search, and prior-art checking:

```bash
git clone https://github.com/2696326244zhang-ai/pic-insight.git
cd pic-insight

# Create tables, load 1,371 papers + 228 structured insights, and rebuild FTS5 indexes
python scripts/init_db.py --seed data/starter_seed.json.gz
```

> Install optional PDF parsing support (`pymupdf`) only if you run `fetch_oa_sections.py` on OA PDFs or the optional `ingest_local.py` utility: `pip install -r requirements.txt`.

### 2. Load the Mechanism & Conflict Atlas & Query the Local KB (0-Token)

```bash
# Macro-First: inspect the global 30-card Mechanism Index and cross-domain transfer map (works even before DB init)
python scripts/pic_kb_client.py --atlas index

# Load target + adjacent category manuals for Stage 1 cross-domain ideation & conflict checks
python scripts/pic_kb_client.py --atlas source,modulator

# Load all 6 category manuals with total character count summary
python scripts/pic_kb_client.py --atlas all

# View coverage statistics across all 6 PIC categories
python scripts/pic_kb_client.py --stats

# Search insights with automatic PIC synonym expansion (e.g., LNOI -> TFLN / lithium niobate / LiNbO3)
python scripts/pic_kb_client.py -t insights -c modulator -q "LNOI" -n 5

# Disable synonym expansion for exact literal matching
python scripts/pic_kb_client.py -t insights -q "LNOI" --no-expand -n 5

# Export single-paper insights incrementally (id > N) for batch atlas updates after Mode A ingestion
python scripts/pic_kb_client.py --export-category source --since-id 180

# Export pending papers (balanced: half high-cited classics + half 2024-2026 articles)
python scripts/pic_kb_client.py --unextracted -c source --sort balanced -n 10
```

### 3. Deterministic Photonics Calculations, Incremental Expansion & Prior-Art Check

```bash
# Deterministic calculations (Bragg stopband & dilution, EO tuning, gain threshold, cavity FSR/Q)
python scripts/pic_calc.py bragg --lambda-nm 1550 --neff 1.9 --ng 2.2 --kappa-cm 40 --lg-um 500 --le-um 500
python scripts/pic_calc.py gain --gamma-gain 0.08 --alpha-db-cm 10 --g-film-cm 40

# Optional polite-pool / API-key environment variables (never hardcoded)
# export OPENALEX_MAILTO="your-email@institution.edu"
# export CROSSREF_MAILTO="your-email@institution.edu"
# export S2_API_KEY="your-semantic-scholar-key"

# Fetch recent top-10 journal metadata and legal OA links for a target category
python scripts/fetch_openalex.py --category passive --year-from 2024 --limit 20

# Fetch compact legal OA 3-slices on demand (auto-falls back to abstract when closed-access)
python scripts/fetch_oa_sections.py --category modulator --limit 5 --sort balanced

# Run venue-unrestricted, all-time desensitized prior-art search (local TTL cache + 429 breaker)
python scripts/pic_web_search.py "silicon nitride loaded lithium niobate slow light modulator" --years 0 --limit 8
```

---

## Quick Integration for AI Coding Agents

- **Claude Code**: Copy the repository (or symlink `SKILL.md`, `data/`, `db/`, `scripts/`) into `.claude/skills/pic-insight/` and initialize the DB once with `python scripts/init_db.py --seed data/starter_seed.json.gz`.
- **Cursor**: Add a short pointer to `SKILL.md` inside `.cursor/rules/pic-insight.mdc`, or tag `@SKILL.md` directly in chat to invoke Mode A, Mode B, or Mode C.
- **Windsurf / Cline / Google Antigravity**: Open the repository root as a workspace and reference `SKILL.md` in your prompt (e.g., *"Follow SKILL.md Mode C to audit this proposal against `data/foundry_baselines.md`"*).

---

## Example Output (Mode C Kill-Switch)

The collapsible example below shows how Mode C audits a candidate device concept (*unetched-LN SiN-loaded weak slow-light + thick-BOX CL-TWE TFLN modulator*) against physical constraints and foundry baselines, catching net-efficiency dilution and establishing quantitative first-pass simulation stop criteria.

<details>
<summary><strong>Click to expand Mode C Quantitative Audit &amp; Kill-Switch Example</strong></summary>

#### 1. Key Physical &amp; Process Risks Identified
1. **Electro-Optic Net-Gain Dilution (Γ<sub>LN</sub> · S)**: At 1550 nm, SiN (n ≈ 2.00) has a lower refractive index than X-cut TFLN (n<sub>e</sub> ≈ 2.14). Opening a slow-light band edge purely via upper SiN corrugations pulls 45%–55% of modal energy into electro-optically inactive SiN (dropping Γ<sub>LN</sub> from ~75% to 35%–45%). A 0.55× confinement reduction paired with 1.6× slow-light enhancement yields a net factor of `0.55 × 1.6 = 0.88 < 1.0`, underperforming a conventional etched straight TFLN waveguide (~`1.25 V·cm`).
2. **Slow-Light Backscattering (∝ n<sub>g</sub>²) &amp; DUV Tolerance**: Band-edge field localization on etched SiN teeth amplifies sidewall scattering by (n<sub>g</sub> / n<sub>0</sub>)², while a `±10 nm` DUV linewidth variation shifts a 1D Bragg band edge by `5–8 nm`, pushing the operating wavelength into the stopband or outside the velocity-matched window.
3. **Impedance &amp; Substrate Loss on Unetched Thick BOX**: Raising C<sub>RF</sub> to match n<sub>RF</sub> ≈ 3.8–4.0 on an unetched Si handle lowers Z<sub>0</sub> = (L<sub>RF</sub> / C<sub>RF</sub>)<sup>1/2</sup> toward `30–38 Ω` (degrading S<sub>11</sub>) and incurs 40–67 GHz substrate loss unless HR-Si (≥ 3–5 kΩ·cm) is used.

#### 2. Quantitative Kill-Switch Criteria (First-Pass Simulation Gate)

| Gate | First-Pass Metric | Quantitative Kill-Switch (Abort or Redesign If Triggered) |
| :--- | :--- | :--- |
| **Kill-Switch #1 (EO Net Gain)** | 3D FDTD / MODE M<sub>EO</sub> &amp; push-pull V<sub>π</sub>L | Γ<sub>LN</sub> · (n<sub>g</sub> / 2.2) &lt; 1.15 **or** push-pull V<sub>π</sub>L &gt; 1.0 V·cm |
| **Kill-Switch #2 (Bandwidth &amp; Loss)** | Flat window Δλ<sub>flat</sub> (n<sub>g</sub> ripple ≤ ±10%) &amp; loss | Δλ<sub>flat</sub> &lt; 15 nm **or** roughness-adjusted loss &gt; 3.0 dB/cm |
| **Kill-Switch #3 (RF Matching)** | HFSS / FEEM CL-TWE on HR-Si + thick BOX | For n<sub>RF</sub> ∈ [3.6, 4.0] and Z<sub>0</sub> ∈ [45, 55] Ω: α<sub>RF</sub>(50 GHz) &gt; 0.8 dB/mm **or** S<sub>11</sub> &gt; −12 dB |

#### 3. Recalibrated Score &amp; Actionable Mitigations
- **Score Calibration**: Adjusted from an uncalibrated `4.5 / 5.0` to **`3.7 / 5.0`** (Novelty `3.8` / Simulation Feasibility `4.2` / Metric Competitiveness `3.5` / Process Tolerance `3.2` / ROI `3.8`).
- **Mitigations**: (i) Replace thick SiN with a thin high-index loading layer (60–90 nm a-Si / TiO<sub>2</sub>) or lateral dual-strip loading to retain Γ<sub>LN</sub> &gt; 60%; (ii) use apodized/coupled dispersion-engineered slow light for `>30 nm` flat bandwidth; (iii) co-increase L<sub>RF</sub> and C<sub>RF</sub> via segmented inductive bridges on HR-Si (≥ 5 kΩ·cm) to lock Z<sub>0</sub> at `48–52 Ω`.

</details>

---

## Repository Structure

```text
pic-insight/
├── SKILL.md                    # Agent Skill protocol (6 categories, 4-element rules, G01-G06, Mode A/B/C)
├── README.md                   # English documentation (default)
├── README_ZH.md                # Simplified Chinese documentation
├── CHANGELOG.md                # Version history (Keep a Changelog)
├── LICENSE                     # MIT License
├── requirements.txt            # Optional PDF parser dependency (core uses Python 3.9+ stdlib only)
├── .gitignore                  # Ignores local SQLite runtime DBs, temporary caches, PDFs, and private outputs
├── .github/
│   └── workflows/
│       └── ci.yml              # Offline GitHub Actions CI (syntax, seed rebuild, pic_calc, synonyms, atlas anchors)
├── data/
│   ├── atlas/                  # Modular Mechanism & Conflict Atlas (INDEX.md + 6 category manuals, 30 cards)
│   │   ├── INDEX.md            # Global mechanism directory & cross-domain transfer map
│   │   ├── source.md           # SRC-01..SRC-05 mechanism & conflict cards
│   │   ├── modulator.md        # MOD-01..MOD-05 mechanism & conflict cards
│   │   ├── passive.md          # PAS-01..PAS-05 mechanism & conflict cards
│   │   ├── detector_sensor.md  # DET-01..DET-05 mechanism & conflict cards
│   │   ├── nonlinear_quantum.md    # NLQ-01..NLQ-05 mechanism & conflict cards
│   │   └── compute_interconnect.md # CMP-01..CMP-05 mechanism & conflict cards
│   ├── foundry_baselines.md    # SOI / SiN / TFLN / InP + Active Gain physical & process baselines
│   └── starter_seed.json.gz    # Public starter seed (1,371 papers, 228 problems, 228 insights)
├── db/
│   └── schema.sql              # SQLite + FTS5 schema and synchronization triggers
└── scripts/
    ├── init_db.py              # Initialize DB, load .json/.json.gz seed, and rebuild FTS5 indexes
    ├── pic_calc.py             # Deterministic PIC calculator (bragg, eo, gain, cavity; zero dependencies)
    ├── pic_kb_client.py        # Local FTS5 search (with PIC synonym expansion), stats, and balanced sampling
    ├── fetch_openalex.py       # Fetch top-10 PIC journal metadata, citations, and legal OA URLs (cached + 429 breaker)
    ├── fetch_oa_sections.py    # On-demand legal OA 3-slice fetcher with automatic abstract fallback
    ├── import_insights.py      # 4-element schema validator and deduplicating importer (.json / .json.gz)
    ├── pic_web_search.py       # Venue-unrestricted all-time (--years 0) prior-art checker (cached + 429 breaker)
    └── ingest_local.py         # Optional user-triggered PDF extractor (first 2 pages + conclusion page)
```

---

## Copyright & Compliance

- This repository and [`data/starter_seed.json.gz`](data/starter_seed.json.gz) store **only public bibliographic metadata (DOI, title, year, venue, citation count, legal OA links), public abstracts, and condensed structured four-element insights**. No copyrighted full-text papers or PDFs are stored or redistributed.
- `scripts/fetch_oa_sections.py` respects publisher access controls and never bypasses paywalls; closed-access or restricted URLs automatically fall back to abstract-only mode (`read_depth = "abstract"`).
- Maintained by **hudks** ([2696326244zhang-ai/pic-insight](https://github.com/2696326244zhang-ai/pic-insight)) with `v1.4.1` corpus contributions by **HORSSITE** ([@Horssite](https://github.com/Horssite)), released under the [MIT License](LICENSE).
