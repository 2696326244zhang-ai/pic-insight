# Mechanism & Conflict Atlas — `passive` (Waveguides, Couplers, AWGs, Switches & Filters)

> Synthesized strictly from 41 verified `passive` insights in `data/starter_seed.json.gz`. Every `[#id]` anchor maps directly to `insights.id`. Conflicts are preserved explicitly rather than averaged.

---

## `PAS-01`: Fiber-to-Chip Edge, Grating, Polymer-ORDL & Extreme Mode Couplers

- **Core Physics & Design Lever**: Bridge the >100× mode-area mismatch between sub-micron high-contrast PIC waveguides and optical fibers or free-space beams via (i) bilayer inverse tapers embedded in inorganic cladding waveguides (`[#62]`) or photolithography-only multilayer SiN SSCs (`[#18]`), (ii) phase-matched adiabatic SiN-to-polymer ORDL tapers (`[#205]`), (iii) reflection-suppressed vertical grating couplers (backside metal mirrors `[#202]`, dual-layer TFLN/SiN `[#12]`, single-etch Si-SWG on LN `[#13]`, adaptive elliptical teeth `[#15]`, or dual-DBR quasi-BIC `[#17]`), or (iv) two-stage slab-to-grating extreme expanders (`[#110]`) and 3D-printed fiber-end PCF micro-optics (`[#109]`).
- **Valid Regime**: O-band (`1310 nm` `[#205]`), C/L-band (`1527–1600 nm` `[#15]`, `[#18]`, `[#62]`, `[#109]`, `[#202]`), and NIR (`780/934 nm` `[#17]`, `[#110]`); achieves `0.54–1.2 dB/facet` edge coupling (`[#18]`, `[#62]`), `0.56–1.04 dB` SiN–ORDL coupling (`[#205]`), and `1.8–3.3 dB` grating coupling (`[#12]`, `[#13]`, `[#202]`).
- **Failure Modes & Hard Bottlenecks**:
  - PECVD SiON cladding waveguides (`[#62]`) suffer **N–H bond absorption blow-up below `1527 nm`** (near 1510 nm) and `0.41 dB` TE loss increase at `30 dBm` high power;
  - Polymer ORDL flip-chip assembly (`[#205]`) suffers poor reproducibility on 2–3 cm dies due to CTE-mismatch warpage (`~87 vs. 4 ppm/K` → up to `3 μm` bow), where just **`0.3–0.4 μm` vertical gap error adds `3 dB` loss** (lateral tolerance is looser: `1 dB` at `1.2 μm`);
  - 800-nm thick SiN grating couplers (`[#15]`) remain sensitive to top/bottom cladding thickness (`−8.8 dB` measured);
  - Extreme free-space expanders (`[#110]`) incur `−4.5 dB` loss and beam-waist shift from 20-nm EBL truncation.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Bilayer LN + PECVD SiON CLDWG to UHNAF** (`[#62]` 0.54/0.59 dB/facet, <0.01 dB drift −35 to 75 °C) | **Photolithography-Only Multilayer SiN-on-TFLN SSC** (`[#18]` 1.2 dB/facet, ±3 μm alignment, ±200 nm width tol., no EBL) | Inorganic SiON CLDWG minimizes loss (`0.54 dB`) but requires UHNA fiber, polished facets, and breaks below `1527 nm` (N–H absorption); multilayer SiN SSC trades ~0.65 dB loss for full DUV manufacturability and wide ±3 μm fiber alignment tolerance. |
| **Lithographic SiN-to-Polymer ORDL** (`[#205]` 0.56±0.37 dB TE / 1.04±0.42 dB TM @ 1310 nm, 1-mm taper) | **Flip-Chip Bonded Polymer ORDL** (`[#205]` poor reproducibility on 2–3 cm PICs) | Identical phase-matching taper physics behaves starkly differently under assembly: direct lithography locks vertical SiN–ORDL spacing (`<0.1 μm`), whereas flip-chip warpage breaches the tight `0.3–0.4 μm` (3-dB penalty) vertical tolerance unless dies are diced small. |
| **Backside-Mirror 2D SOI GC** (`[#202]` −1.8 dB, 32 nm 1-dB BW, backside process) | **Front-Side Dual-Layer TFLN/SiN (`[#12]` −3.09 dB, 62 nm) & Single-Etch Si-SWG on LN (`[#13]` −3.3/−3.9 dB, −14 dB BR)** | Backside metal mirrors recover ~2.2 dB downward substrate leakage but require non-standard backside processing; front-side dual-layer or SWG GCs retain standard front-side processing with ~1.3–2.1 dB higher loss. |

- **Cross-Domain Transfer Hooks**: `compute_interconnect` (sub-2 dB CPO polymer ORDL optical packaging `[#205]`); `source` (DUV-tolerant laser-to-TFLN coupling `[#18]`); `detector_sensor` (free-space atomic/optical-trap beam collimators `[#110]`).
- **Evidence Anchors**: `[#12]`, `[#13]`, `[#15]`, `[#17]`, `[#18]`, `[#62]`, `[#109]`, `[#110]`, `[#202]`, `[#205]`.

---

## `PAS-02`: Ultralow-Loss Waveguides, Compact Multimode/Slot Bends, Crossings & TFLN Surface Passivation

- **Core Physics & Design Lever**: Break the loss-vs-density trade-off in high-density routing via (i) multistep annealed thick subtractive SiN (`[#69]`), (ii) broadened multimode spirals paired with tapered Euler bends (`[#114]`) or analytical N-adjustable width-modulated SiN bends (`[#165]`), (iii) asymmetric-rail inverse-designed slot bends (`[#203]`), (iv) SPINS inverse-designed mode-selective cavity reflectors replacing long adiabatic tapers (`[#159]`), (v) single-step MMI (`[#208]`), inverse-designed dual-pol (`[#209]`), SWG 4-mode (`[#67]`), or 200-nm-DUV SiN crossings (`[#65]`), and (vi) BOE oxide strip + 500 °C N₂ anneal to eliminate TFLN photorefractive distortion (`[#158]`).
- **Valid Regime**: `3 dB/m` thick 800-nm SiN (`Q ~ 10⁷` `[#69]`), `0.28 dB/cm` across `100 cm` 220-nm SOI spirals (`[#114]`), `Q = 2.03M` compact SOI FP (`[#159]`), `0.04–0.08 dB` SiN bends (`16–21 μm` `[#165]`), `1.5-μm` SOI slot bends (`0.29 dB/turn` `[#203]`), and `0.043–0.25 dB` crossings (`[#65]`, `[#208]`, `[#209]`).
- **Failure Modes & Hard Bottlenecks**:
  - Compact `6×6 μm²` SiN bends (`[#165]`) still incur `1.19 dB/90°`, and `1.5-μm` SOI slot bends (`[#203]`) incur `0.29 dB/turn` (prohibitive over deep cascades);
  - **TFLN cladding vs. photorefraction trap (`[#158]`)**: PECVD SiO₂ top cladding triggers severe PR distortion and BOE stripping alone worsens it; 500 °C N₂ annealing suppresses PR completely only on **uncladded** rings (incompatible with standard cladded RF electrodes without low-damage cladding);
  - Single-step MMI crossings (`[#208]`) achieve `0.043 dB` and `−55 dB` backscatter only for single polarization over `10 nm`.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Single-Pol MMI SOI Crossing** (`[#208]` 0.043 dB, <-50 dB XT, −55 dB backscatter, 10 nm) | **Inverse-Designed Dual-Pol (`[#209]` 0.1–0.25 dB, 200 nm, 250-nm SOI) & 4-Mode SWG (`[#67]` <1 dB, 350 nm)** | Single-pol self-imaging MMI optimizes per-crossing loss for >100-crossing cascades; broadband dual-pol and 4-mode crossings sacrifice 2–10× per-crossing loss and require non-standard 250-nm SOI or nano-hole EBL. |
| **Broadened Spiral + Euler Bends** (`[#114]` 0.28 dB/cm, 100 cm SOI; `[#66]` 45-μm 4-TM bend) | **Analytical NA SiN Bend (`[#165]` 0.08 dB @ 16×16 μm²) vs. Slot Bend (`[#203]` 0.29 dB @ 1.5 μm)** | Smooth curvature/width modulation eliminates EBL subwavelength features (`[#165]`) with a practical sweet spot ≥16 μm on SiN; extreme 1.5-μm slot bends (`[#203]`) trade 3.6× higher per-turn loss for dense local routing. |
| **PECVD-Cladded TFLN Ring** (`[#158]` severe PR distortion, RF-electrode compatible) | **BOE-Stripped + 500 °C N₂-Annealed Uncladded TFLN** (`[#158]` zero observable PR across −35.5 to −5.5 dBm) | PECVD deposition and wet BOE leave surface donor/vacancy traps; thermal passivation requires uncladded LN surfaces, creating a direct integration conflict with standard SiO₂-cladded EO electrodes. |

- **Cross-Domain Transfer Hooks**: `nonlinear_quantum` (thick 800-nm annealed SiN microcombs `[#69]`; compact inverse-designed dispersion cavities `[#159]`); `modulator` (TFLN surface-trap anneal protocols `[#158]`); `compute_interconnect` (low-backscatter crossing arrays `[#208]` and compact SOI delay lines `[#114]`).
- **Evidence Anchors**: `[#65]`, `[#66]`, `[#67]`, `[#69]`, `[#114]`, `[#158]`, `[#159]`, `[#165]`, `[#203]`, `[#208]`, `[#209]`.

---

## `PAS-03`: Anisotropy-Tolerant Ferroelectric & Low-Phase-Error SiN/SOI Arrayed Waveguide Gratings (AWGs)

- **Core Physics & Design Lever**: Preserve phase accuracy across tens-to-hundreds of arrayed waveguides despite uniaxial crystal birefringence (X-cut TFLN) or lithography width noise via (i) **45° crystal-axis symmetry alignment** cancelling X-cut TFLN birefringence identically (`[#204]`), (ii) anisotropy-aware path-length models (`[#164]`), (iii) switching to low-birefringence **wafer-scale TFLT** (`[#207]`), (iv) **Euler-broadened or TM-mode SiN arrays** (`[#160]`, `[#161]`, `[#210]`), or (v) post-fabrication **bidirectional AMZI trimming** (`[#162]`).
- **Valid Regime**: C-band WDM routers on X-cut TFLN (`50–400 GHz` spacing, `2.4–5.7 dB` IL, `−20 to −24.1 dB` XT `[#164]`, `[#204]`) and 4-inch TFLT (`100 GHz`, `3.53 dB` Rowland IL `[#207]`); 842–850 nm SiN wavemeters/OCT (`<0.5 pm` accuracy `[#160]`, `256-ch` clinical OCT `[#161]`); 65-ch TM SiN AWG-OPA (`0.06°` vertical res `[#210]`).
- **Failure Modes & Hard Bottlenecks**:
  - Scaling X-cut TFLN AWGs from 400 GHz (`0.8×0.9 mm`, `2.4 dB` IL) to 200 GHz (`1.7×1.8 mm`) amplifies random phase errors, degrading IL to **`4.8–5.7 dB`** and adjacent XT to **`−22.8 dB`** (`[#204]`);
  - Wafer-scale TFLT AWGs (`[#207]`) currently show higher crosstalk (`−14.27 ± 2.13 dB` Rowland; `−12.98 ± 3.39 dB` Confocal) and field-to-field variance than mature SOI/SiN AWGs, plus IBE sidewall redeposition requiring chemical cleaning;
  - Bidirectional AMZI trimming (`[#162]`) adds `29 mW` active tuning overhead.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **45°-Aligned X-cut TFLN AWG** (`[#204]` 400 GHz: 2.4 dB IL, −24.1 dB XT; 200 GHz: 4.8–5.7 dB IL) | **Wafer-Scale Low-Birefringence TFLT AWG** (`[#207]` 100 GHz: 3.53±0.69 dB IL, −14.27±2.13 dB XT, no 45° rotation) | 45° alignment yields cleaner crosstalk (`−24 dB`) on TFLN via isotropic symmetry cancellation but restricts chip floorplanning to 45° crystal axes; TFLT frees wafer-scale DUV layout without rotation but currently trails in adjacent-channel crosstalk by ~8–10 dB. |
| **Rowland Star Coupler TFLT AWG** (`[#207]` 3.53±0.69 dB IL, −14.27±2.13 dB XT) | **Confocal Star Coupler TFLT AWG** (`[#207]` 5.02±1.06 dB IL, −12.98±3.39 dB XT) | On identical 4-inch TFLT wafers, Rowland geometry consistently outperforms Confocal in both insertion loss (−1.5 dB) and crosstalk variance. |
| **Passive SiN TM-Mode / Broadened AWG** (`[#160]` <-28 dB XT, 11.1 pm/°C; `[#210]` 0.06° vertical res) | **Active AMZI-Trimmed SOI BiAWG** (`[#162]` fixes +0.17 nm fab offset to 0.01 nm @ 29 mW) | SiN's lower index contrast and TM-mode sidewall insensitivity achieve passive sub-pm accuracy without heaters; high-contrast SOI AWGs require active interferometric trimming to hit strict DWDM grids. |

- **Cross-Domain Transfer Hooks**: `detector_sensor` (256-ch chip-scale retinal OCT `[#161]`, sub-pm wavemeters `[#160]`, and 0.06° AWG-assisted passive LiDAR OPAs `[#210]`); `modulator` (monolithic TFLN/TFLT WDM mux + EO modulator transceivers `[#204]`, `[#207]`).
- **Evidence Anchors**: `[#160]`, `[#161]`, `[#162]`, `[#164]`, `[#204]`, `[#207]`, `[#210]`.

---

## `PAS-04`: Low-Power Optical Switches, Non-Volatile PCM, Zero-Change MEMS & Polarization Control

- **Core Physics & Design Lever**: Overcome the power, speed, and endurance limits of conventional thermo-optic switches via (i) embedding a thin silicon thermo-optic core inside low-loss SiN (`[#68]`), (ii) zero-change foundry SOI MEMS crossbar actuation reusing BEOL Metal-2 (`[#111]`), (iii) ITO-heated non-volatile `Sb₂Se₃` PCM on SiN (`[#63]`), (iv) monolithic push-pull Pockels TFLN polarization controllers (`[#64]`), or (v) ultra-broadband 3-layer Si–SiN PSRs (`[#14]`) and O-band SiN MZI steering trees (`[#70]`).
- **Valid Regime**: `1.31 mW` Si-in-SiN TO switch (`44.7 dB` ER `[#68]`), `nW` holding power SOI MEMS (`>30 dB` ER, `<1.5 dB` IL `[#111]`), `1.4×10⁸`-cycle `Sb₂Se₃` PCM (`29 dB` ER, `>6-bit` `[#63]`), `<5 ns` TFLN polarization control (`0.92 dB` IL, `2.4 V` `[#64]`), and `190-nm` 1-dB BW PSR (`[#14]`).
- **Failure Modes & Hard Bottlenecks**:
  - **PCM endurance vs. phase efficiency & speed (`[#63]`)**: achieving `1.4×10⁸` cycles forces a conservative `0.004 rad/μm` window, slowing switching to `20/600 μs` (`3.6/630 μJ`), reducing 284 optical levels to 65 repeatable states (`SER = 1.2×10⁻²`), and terminating at ITO heater thermal failure;
  - **Foundry MEMS release & voltage (`[#111]`)**: requires `~32 V`, suffers timed wet-release anchor over-etch (PECVD vs. thermal oxide etch rate mismatch), and BEOL metals block dry DRIE+vapor-HF rules;
  - **3-layer Si–SiN PSR (`[#14]`)**: explicitly sensitive to Si slab thickness variation;
  - **Cascaded MZI steering tree (`[#70]`)**: discrete angles only and `9.5–11.3 dB` fiber-to-fiber loss.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Embedded Si-in-SiN Thermo-Optic Switch** (`[#68]` 1.31 mW, 44.7 dB ER, CMOS-standard, volatile) | **Zero-Change Foundry SOI MEMS (`[#111]` nW hold, ~32 V, >30 dB ER) vs. ITO-Sb₂Se₃ PCM (`[#63]` 0 W hold, 1.4×10⁸ cycles, 20/600 μs)** | Embedded Si cuts SiN TO power 85% without fragile undercuts (`[#68]`) but still burns mW static hold power; MEMS eliminates hold power at `32 V` and wet-release yield risk (`[#111]`); non-volatile PCM eliminates hold power completely but trades away speed (`600 μs`) and phase-shifter compactness (`0.004 rad/μm`). |
| **Pockels TFLN Polarization Controller** (`[#64]` <5 ns, 2.4 V, 0.92 dB IL, 1.2-cm arms) | **Si/InP Carrier or TO Polarization Controller** (`[#64]` 5–5.5 dB activation loss or >50 μs speed) | Pure Pockels modulation eliminates voltage-dependent free-carrier loss and μs thermal lag at the cost of centimeter-scale arm length per stage. |

- **Cross-Domain Transfer Hooks**: `compute_interconnect` (non-volatile 6-bit PCM optical weights `[#63]`, nW-hold MEMS reconfigurable switch fabrics `[#111]`, and 1.3-mW SiN weight banks `[#68]`); `detector_sensor` (discrete optical-wireless steering `[#70]`).
- **Evidence Anchors**: `[#14]`, `[#63]`, `[#64]`, `[#68]`, `[#70]`, `[#111]`.

---

## `PAS-05`: High-Rejection Waveguide Bragg Gratings, SWG Filters, Etchless LN Cavities & Dispersion Control

- **Core Physics & Design Lever**: Tailor narrowband spectral reflection, dispersion, or weak radiation without fragile sub-20-nm corrugations or LN dry etching by (i) folding Bragg gratings into a **Z-shaped geometry** blocking forward-scattered stray light (`[#112]`), (ii) placing loading segments in the evanescent field of an **SWG metamaterial waveguide** (`[#163]`), (iii) cascading binary-weighted **chirped multimode waveguide gratings (CMWGs)** (`[#116]`), (iv) patterning **SiN strips/PhCRs atop unetched LNOI** (`[#16]`, `[#115]`, `[#206]`), or (v) using weak-perturbation 3-μm SOI grating antennas (`[#113]`).
- **Valid Regime**: `83 dB` single-filter pump rejection (`[#112]`), `0–49.72 ps/nm` digital dispersion tuning with `1.14%` ripple (`[#116]`), `<1 nm` SWG Bragg filters with `≥100 nm` features (`[#163]`), etchless SiN-on-LNOI cavities (`Q_i = 1.3–1.85×10⁵` `[#16]`, `[#115]`, `[#206]`), and dual-pol 80–85% OPA antennas (`>250 nm` features `[#113]`).
- **Failure Modes & Hard Bottlenecks**:
  - Etchless SiN-on-LNOI cavities (`[#16]`, `[#115]`) cap EO tunability at `0.85–1.78 pm/V` due to mode sharing in SiN;
  - Straight-section X-cut TFLN racetracks (`[#206]`) eliminate bend EO cancellation and gain `+10 dB` only at integer multiples of the optical FSR (`25 GHz`, narrowband);
  - SWG narrowband Bragg (`[#163]`) and 3-μm dual-pol grating antennas (`[#113]`) are simulation-only without experimental loss verification.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Straight Waveguide Bragg Grating** (stray slab scatter caps ER well below 80 dB) | **Z-Folded Waveguide Bragg Grating** (`[#112]` 83 dB experimental pump rejection) | Spatial folding decouples forward-scattered cladding/slab stray light from the output port, unlocking quantum-grade >80 dB rejection in a single compact filter. |
| **Etchless SiN-Loaded LNOI Ring / PhCR** (`[#115]` 1.78 pm/V; `[#16]` 0.85 pm/V, no LN etch) | **Straight-Section Hybrid Racetrack @ FSR** (`[#206]` 2.9 pm/V DC, +10 dB @ 25 GHz FSR) | Circular X-cut rings suffer partial EO cancellation around bends; confining electrodes to straight racetrack sections (`[#206]`) boosts DC tuning (`2.9 pm/V`) and adds `10 dB` resonant sideband enhancement strictly at FSR harmonics. |
| **Continuous Thermal Dispersion Tuning** (high group-delay ripple, narrow BW) | **5-Bit Binary-Weighted SiN CMWG Cascade** (`[#116]` 0–49.72 ps/nm, 26 nm BW, 1.14% ripple) | Digitally switched chirped multimode gratings suppress ripple to `1.14%` across 26 nm, trading continuous resolution for discrete `1.60 ps/nm` steps and cumulative 31-grating + 6-MZI insertion loss. |

- **Cross-Domain Transfer Hooks**: `nonlinear_quantum` (`83 dB` on-chip pump rejection for SPDC/SFWM photon-pair chips `[#112]`; etchless PhCR mode-splitting control `[#16]`); `detector_sensor` (dual-pol 3-μm SOI OPA grating antennas `[#113]`); `modulator` (X-cut straight-arm racetrack electrodes `[#206]` and evanescent SWG Bragg perturbations `[#163]`).
- **Evidence Anchors**: `[#16]`, `[#112]`, `[#113]`, `[#115]`, `[#116]`, `[#163]`, `[#206]`.
