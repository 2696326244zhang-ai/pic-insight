# Mechanism & Conflict Atlas — `detector_sensor` (Photodetectors, Spectrometers, OPAs & Sensors)

> Synthesized strictly from 37 verified `detector_sensor` insights in `data/starter_seed.json.gz`. Every `[#id]` anchor maps directly to `insights.id`. Conflicts are preserved explicitly rather than averaged.

---

## `DET-01`: Ultra-Fast & High-Power Ge / GeSn Waveguide Photodetectors (O-Band to 3.2 μm & Multiport Summing)

- **Core Physics & Design Lever**: Push CMOS-compatible Ge/GeSn waveguide PDs beyond conventional transit-time, space-charge screening, and bandgap limits via (i) narrow lateral Ge fins sandwiched between complementary in-situ-doped Si (`[#74]`), (ii) gradual distributed evanescent coupling via cantilevered top Si₃N₄ (`[#75]`) or symmetric double lateral Si₃N₄ waveguides (`[#213]`), (iii) dual-sidewall high-field sub-bandgap Ge detection (`[#19]`) or thick 13%-Sn GeSn epitaxy (`[#20]`, `[#23]`), and (iv) shared multiport Ge photocurrent-summing PDs (`[#24]`, `[#76]`).
- **Valid Regime**: O-band (`1310 nm` `[#20]`, `[#75]`), C-band (`1550 nm` `[#74]`, `[#76]`, `[#213]`), 2-μm (`[#19]`, `[#20]`), and 3-μm mid-IR (`3.2 μm` cutoff `[#23]`); reaches `265 GHz` 3-dB BW (`[#74]`), `>110 GHz` O-band (`280 Gb/s` PAM-4 `[#75]`), `60 GHz @ 4 mA` / `60 Gb/s @ 20 mA` (`[#213]`), `50.3 GHz @ 2 μm` (`[#19]`), and 61-port MVM summing at `16.4 GHz` (`[#76]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Speed vs. responsivity trade-off**: lateral Ge fin drops internal responsivity from `0.45 A/W` (240 GHz) to `0.30 A/W` (265 GHz) (`[#74]`); distributed double-lateral SiN coupling trades responsivity (`0.52 A/W`) for 20-mA power handling (`[#213]`);
  - **Multiport capacitance ceiling**: linear Ge-strip widening degrades 16-port `11.8 GHz` to `6.1 GHz` at 250 ports (`[#24]`); converging fan-shaped geometry restores `16.4 GHz` at 61 ports (`[#76]`), but remains intensity-only (no direct negative weights/phase without differential pairs);
  - Thick 13%-Sn GeSn (`[#23]`) faces strain-relaxation defect limits not quantified in abstracts.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Ultra-Narrow Lateral Ge Fin** (`[#74]` 265 GHz @ 1 mA, 0.30 A/W, 100–200 nA dark) | **Cantilevered Top SiN (`[#75]` >110 GHz, 280 Gb/s PAM4, 5 mA NRZ) & Double-Lateral SiN Ge PD (`[#213]` 60 GHz @ 4 mA, 36 GHz @ 12 mA, 60 Gb/s @ 20 mA)** | Ultra-narrow Ge fins minimize transit time at 1 mA (`[#74]`) but suffer front-facet space-charge screening under high optical power; distributed Si₃N₄ evanescent coupling (`[#75]`, `[#213]`) spreads photogeneration longitudinally to sustain high-current linearity at lower peak zero-load bandwidth. |
| **Dual-Sidewall High-Field Standard Ge @ 2 μm** (`[#19]` 1.9 A/W, 50.3 GHz, 200 Gb/s PAM4, CMOS-standard) | **Ge/GeSn Bandgap-Engineered PD** (`[#20]` 0.48 A/W @ 2 μm, ~44 GHz, 0.52 μA dark; `[#23]` 3.2-μm cutoff, 3.07×10⁷ Jones) | High-field Franz-Keldysh/avalanche enhancement in pure Ge (`[#19]`) avoids GeSn epitaxy at 2 μm with higher responsivity (potentially higher bias/dark current), whereas GeSn alloy epitaxy (`[#20]`, `[#23]`) is physically mandatory to push cutoff beyond 2.2 μm toward 3.2 μm. |
| **Linearly Widened Multiport Ge PD** (`[#24]` 16 ports @ 11.8 GHz → 250 ports @ 6.1 GHz) | **Fan-Shaped Converging 61-Port Ge PD** (`[#76]` 61 ports @ 16.4 GHz, 15.1 nA dark) | Converging waveguide fan-in decouples input port count from Ge junction capacitance, raising bandwidth 39% even at 3.8× more ports. |

- **Cross-Domain Transfer Hooks**: `compute_interconnect` (61-port fan-shaped photocurrent summing for WDM-free MVM `[#24]`, `[#76]`; 280-Gb/s CPO receivers `[#75]`); `modulator` (2-μm SOI optical link closure paired with `[#156]`).
- **Evidence Anchors**: `[#19]`, `[#20]`, `[#23]`, `[#24]`, `[#74]`, `[#75]`, `[#76]`, `[#213]`.

---

## `DET-02`: 2D-Material, Graphene-Plasmonic, Flexible & Mid-IR Waveguide Photodetectors

- **Core Physics & Design Lever**: Extend waveguide photodetection across visible, telecom, SWIR, and 4–5.5 μm mid-IR where standard Ge fails via (i) plasmonic-enhanced or PhC-slot split-gate graphene (`[#22]`, `[#71]`, `[#117]`, `[#166]`), (ii) van der Waals 2D semiconductors (`2D perovskite/InSe` `[#21]`, `PdSe₂` on planar proton-exchanged TFLN `[#78]`, `MoTe₂` `[#121]`, transfer-free PLD 2D `Bi` `[#79]`), (iii) uncooled CMOS `Ge-OI` FCA bolometers (`[#25]`), (iv) monolithic MBE `InAs/InAsSb` superlattice nBn on Si (`[#170]`), (v) flexible chalcogenide nanomembrane PDs (`[#211]`), or (vi) shared-MQW GaN-on-Si visible LED/PD links (`[#118]`).
- **Valid Regime**: `155 GHz` L-band graphene-plasmonic PD (`816 Gb/s` across 8 WDM channels `[#22]`), `>20 GHz` 2-μm graphene (`[#71]`), zero-bias `4.2-μm` suspended-SOI graphene PTE CO₂ sensor (`1.8 dB/cm` Si loss, `970 ppm` `[#117]`), uncooled `4.03–4.36 μm` Ge-OI bolometer (`[#25]`), `5.5-μm` InAsSb-on-Si (`200 K` `[#170]`), `2.6×10⁻¹³ A` self-powered visible biosensor (`[#21]`), and `1.4 GHz` sub-mm bendable PD (`[#211]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Speed vs. zero-bias sensitivity**: 2D perovskite/InSe (`~20 ms` `[#21]`), PdSe₂-on-TFLN (`~9.8 μs` `[#78]`), Ge-OI bolometer (`[#25]`), and mid-IR PTE graphene (`[#117]`) suit sensing/biosensing, not GHz datacom;
  - **Topography & transfer barriers**: transferring 2D flakes onto etched TFLN ridges collapses responsivity `38×` (`47.8 mA/W` vs. `1.83 A/W` on planar PE-TFLN `[#78]`); wet-transferred graphene incurs manual yield limits (`[#71]`) and PhC-slot coupling reflections (`R = 0.36`, `−10.65 dB` coupling loss `[#166]`);
  - **Mid-IR cooling / release overhead**: `InAs/InAsSb` nBn requires `200 K` cooling (`[#170]`), and suspended 4.2-μm SOI requires HF BOX undercut with 150-μm support pillars (`[#117]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Biased Plasmonic Graphene PD** (`[#22]` 155 GHz, >200 mA/W, 816 Gb/s; `[#71]` >20 GHz @ 2 μm, −0.3 V) | **Zero-Bias PTE Graphene PD** (`[#166]` 4.7 V/W, 18 GHz @ 1550 nm; `[#117]` 1.54 V/W, 27 nW/Hz<sup>1/2</sup> @ 4.2 μm) | Electrical biasing unlocks photoconductive/bolometric >100 GHz datacom speed at the expense of high dark current; zero-bias split-gate PTE eliminates dark-current shot noise for mid-IR gas sensing (`[#117]`) but sacrifices responsivity and GHz datacom link budget. |
| **2D Flake Transfer on Etched TFLN Ridge** (`[#78]` 47.8 mA/W) | **2D Flake on Planar PE-TFLN (`[#78]` 1.83 A/W, 38× boost) vs. Transfer-Free BEOL PLD 2D Bi on SOI (`[#79]` 185.3 mA/W @ 2.2 μm)** | Steep etched ridge sidewalls fracture 2D flake conformity; planar proton-exchanged waveguides restore contact (`[#78]`) while altering LN EO properties, whereas BEOL PLD growth (`[#79]`) solves wafer-scale transfer without mechanical exfoliation. |
| **Uncooled 4.2-μm CMOS Bolometer / Graphene PTE** (`[#25]` Ge-OI 403 nW/Hz<sup>1/2</sup>; `[#117]` suspended Si 27 nW/Hz<sup>1/2</sup>) | **Cooled 5.5-μm InAs/InAsSb nBn on Si** (`[#170]` 0.88 A/W, D* = 1.5×10¹⁰ Jones @ 200 K) | Uncooled CMOS thermal/PTE detectors eliminate cryocoolers for compact CO₂ sensors at lower D* and slow speed; III-V antimonide superlattices reach >5 μm high detectivity only with 200 K cooling and thick MBE GaSb/AlSb buffers. |

- **Cross-Domain Transfer Hooks**: `source` (monolithic GaN-on-Si LED+PD visible links `[#118]`); `passive` (suspended HF-undercut 4.2-μm SOI routing at `1.8 dB/cm` `[#117]`); `modulator` (graphene/2D-material split-gate electrostatics `[#71]`, `[#166]`).
- **Evidence Anchors**: `[#21]`, `[#22]`, `[#25]`, `[#71]`, `[#78]`, `[#79]`, `[#117]`, `[#118]`, `[#121]`, `[#166]`, `[#170]`, `[#211]`.

---

## `DET-03`: Computational, Diffractive-Speckle & Reconfigurable Microcavity Spectrometers

- **Core Physics & Design Lever**: Break the linear footprint-vs-resolution scaling of classical dispersive gratings via computational spectral encoding: (i) low-correlation reconfigurable SiN MZI+all-pass rings (`[#120]`), cascaded DBS micro-FP cavities (`[#171]`), single-heater 8-MRR+Bragg cascades (`[#122]`), or PSO-optimized SiN ring banks (`[#124]`); (ii) passive snapshot 16-MRR arrays (`[#172]`), 3-layer in-plane diffractive speckle metasurfaces (`[#215]`), or defect-immune topological waveguides (`[#119]`); (iii) hybrid tunable-MRR + coarse-AWG with on-chip Ge PDs (`[#214]`); or (iv) time-domain MEMS mid-IR couplers (`[#169]`).
- **Valid Regime**: `20 pm` resolution over `115 nm` on SiN (`±2 °C` passive stability `[#120]`), `50–80 pm` over `50–100 nm` (`[#124]`, `[#171]`, `[#172]`, `[#215]`), `88,000 ch/mm²` (`[#122]`) and `10,021 ch/mm²` (`[#215]`), `350 ch @ 31 kHz` monolithic O-band SD-OCT (`[#214]`), and `3.7–4.05 μm` mid-IR MEMS single-pixel (`3 nm` `[#169]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Snapshot speed vs. active channel scaling**: actively scanned meshes (`256` states `[#120]`, single-heater `[#122]`, `31 kHz` MRR `[#214]`, MEMS `[#169]`) cannot capture sub-μs single-shot transients;
  - **Calibration drift & broadband SNR**: random/speckle encoders (`[#215]`) require external 2D cameras and strict thermal/matrix calibration; passive 16-MRR snapshot inversion (`[#172]`) requires prior choice between broadband vs. narrow-line regularization models;
  - **Thermal sensitivity on SOI**: high `dn/dT` makes SOI designs (`[#122]`, `[#214]`) drift rapidly unless migrated to SiN (`[#120]`) or topologically protected waveguides (`[#119]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Actively Tuned Single-Output SiN/SOI** (`[#120]` 20 pm / 115 nm, 256 states; `[#122]` 88,000 ch/mm², 1 heater; `[#171]` 50 pm / 100 nm) | **Passive Snapshot Parallel Array / Speckle** (`[#172]` 16-MRR 50 pm / 50 nm; `[#215]` 3-layer metasurface 70 pm / 100 nm, 10,021 ch/mm²) | Active temporal multiplexing maximizes channel density per detector with tiny footprints, but sacrifices single-shot speed and burns thermal/MEMS actuation power; passive parallel encoders capture instantaneous spectra at the cost of detector arrays/cameras and lower channel-to-noise robustness on dense broadband spectra. |
| **Random / Stochastic Filter Bank** (`[#124]` 0.32 nm auto-correlation HWHM, needs per-chip calibration) | **PSO-Decorrelated SiN Bank (`[#124]` 0.08 nm HWHM, 4× tighter) vs. Topological Waveguide (`[#119]` calibration-free, ε < 0.059 @ 10 nm error)** | Inverse-designed decorrelation (`[#124]`) pushes resolution to `80 pm` on 180-nm DUV while still needing calibration; topological protection (`[#119]`) eliminates per-chip calibration under 10-nm fab disorder at the cost of larger topological lattice overhead. |
| **Computational Inversion Spectrometer** (`[#120]`, `[#215]` fragile to low-SNR broadband continuity) | **Deterministic MRR + AWG + On-Chip Ge PD** (`[#214]` 350 ch, 0.2 nm / 70 nm, 31 kHz, direct electrical readout) | Cascading a tunable MRR with a coarse AWG directly maps wavelengths to physical Ge PDs without ill-posed matrix inversion, trading ultrahigh pm resolution for robust real-time SD-OCT readout. |

- **Cross-Domain Transfer Hooks**: `passive` (PSO-decorrelated SiN filter banks `[#124]`, DBS compact μFP reflectors `[#171]`, topological disorder-tolerant routing `[#119]`); `compute_interconnect` (regularized/neural inversion co-design).
- **Evidence Anchors**: `[#119]`, `[#120]`, `[#122]`, `[#124]`, `[#169]`, `[#171]`, `[#172]`, `[#214]`, `[#215]`.

---

## `DET-04`: Stationary On-Chip FTS, Coherent THz & High-Confinement Mid-IR Gas Sensors

- **Core Physics & Design Lever**: Preserve Jacquinot optical throughput and Fellgett multiplex noise advantages on chip without moving mirrors via (i) 160-channel stationary standing-wave SiN waveguide FTS with normal-angle VGCs and Al mirrors (`[#216]`), (ii) on-waveguide subwavelength CQD photodetectors sampling standing-wave FTS directly without external InGaAs cameras (`[#167]`), (iii) >100% slow-light evanescent air confinement suppressing facet fringes for mid-IR trace gas (`[#77]`), and (iv) monolithic InP generic-foundry coherent THz frequency-domain spectrometers (`[#168]`).
- **Valid Regime**: `0.5 nm` Raman resolution over `840–880 nm` (`[#216]`), `<100×100×100 μm³` CQD-sampled IR FTS (`50 cm⁻¹` `[#167]`), `107%` air confinement / `7 ppm` acetylene over `2 cm` at `2.566 μm` (`[#77]`), and `4 THz` coherent THz span with `90 dB` peak dynamic range and `62 MHz` sampling (`[#168]`).
- **Failure Modes & Hard Bottlenecks**:
  - Standing-wave SiN Raman FTS (`[#216]`) still requires an external `NA = 0.14` microscope camera, suffers VGC-induced Littrow blue-shift, trades grating tooth count between power and modulation depth, and needs substance-specific GA regularization tuning (`10⁻¹²` to `10⁸`);
  - Monolithic CQD standing-wave FTS (`[#167]`) eliminates external cameras but achieves only moderate `50 cm⁻¹` resolution and inherits CQD long-term stability constraints.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **160-Channel SiN Standing-Wave FTS + External Camera** (`[#216]` 0.5 nm Raman res @ 840–880 nm, 150-nm SiN) | **Single-Waveguide Standing-Wave FTS + On-Chip CQD PD** (`[#167]` <100³ μm³ volume, 50 cm⁻¹ IR res, camera-free) | Off-chip microscope imaging (`[#216]`) enables 160-channel 0.5-nm Raman spectroscopy at low SiN loss but prevents full chip-scale packaging; monolithic CQD local sampling (`[#167]`) shrinks total volume below 0.001 mm³ at coarser spectral resolution. |
| **Conventional Evanescent Gas WG (<30–50% air overlap, etalon fringes)** | **Slow-Light Air-Clad MIR WG** (`[#77]` 107% effective air confinement, fringe-free, 7 ppm C₂H₂ in 2 cm) | Group-velocity slowdown multiplies effective optical path length in air past 100% of physical length, matching bulk cells in 2 cm only if facet reflections and dust/moisture contamination are controlled. |

- **Cross-Domain Transfer Hooks**: `source` (monolithic InP >6-THz swept coherent optical backends `[#168]`; visible/NIR Raman pump integration); `passive` (standing-wave normal-incidence VGC design `[#216]` and facet-reflection-free mid-IR tapers `[#77]`).
- **Evidence Anchors**: `[#77]`, `[#167]`, `[#168]`, `[#216]`.

---

## `DET-05`: Solid-State Optical Phased Arrays (OPAs), PhC-SIL FMCW LiDAR & Hybrid FBG/MEMS Interrogation

- **Core Physics & Design Lever**: Eliminate mechanical LiDAR scanners and discrete benchtop sensor interrogators via (i) **passive serpentine delay-line SOI tiles** achieving `82%` radiating fill factor with zero on-tile phase shifters (`[#73]`), (ii) **multi-layer SiN-on-Si transmitters** combining high-power SiN distribution/ECL with compact Si thermal phase shifters (`[#123]`), (iii) **deterministic PhC-corrugated SIL microresonators** setting exact forward-backward coupling `γ` for FMCW chirp (`[#72]`), and (iv) **DFB-MLA + dual-SOA PIC interrogators** uniting 120 quasi-distributed wFBGs with a localized MEMS Fabry-Perot acoustic sensor (`[#212]`).
- **Valid Regime**: `82%` tiling fill factor / `16,500` spots over `35.8°×5.5°` (`200 nm` scan `[#73]`), `140°×16°` FOV / `0.051°×0.016°` beam with integrated `18 mW` / `2.8 kHz` ECL (`[#123]`), `2.95 mm` FMCW ranging std (`[#72]`), and `120 wFBGs` (`R² > 0.9985`) + `64 dB` SNR vibration sensing (`[#212]`).
- **Failure Modes & Hard Bottlenecks**:
  - **PhC-SIL chirp vs. linewidth trade-off (`[#72]`)**: increasing PhC coupling `γ` widens FMCW chirp range Δω but directly degrades linewidth narrowing (`1/K²`) and phase noise; thermal tuning caps sweep rate;
  - **Serpentine OPA taper-loss decay (`[#73]`)**: 128 adiabatic tapers dominate loss across the 6.4-cm tile (exponential aperture decay), fabrication phase errors still require 2–4 thermal trimmers for diffraction-limited spots, and GVD curves the 2D scan trajectory;
  - Single-layer SOI OPAs hit TPA power ceilings, forcing multi-layer SiN-on-Si (`[#123]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Passive Serpentine SOI OPA Tile** (`[#73]` 82% TFF, 0 active phase shifters, 16,500 spots, 35.8°×5.5°) | **Active Multi-Layer SiN-on-Si OPA + Integrated ECL** (`[#123]` 140°×16° FOV, 0.051°×0.016°, 18 mW / 2.8 kHz) | Passive serpentine tiles eliminate >1,000 phase shifters and boost fill factor >8× (`[#73]`) at the cost of 200-nm laser sweep requirement and taper-loss aperture decay; active SiN-on-Si arrays achieve 4× wider horizontal FOV (140°) and high power handling at the expense of multi-layer fabrication and thermal tuning power. |
| **Random-Backscatter SIL Microresonator** (`[#72]` uncontrolled 2γ/κ ~ 0.3–0.7) | **Engineered PhC-Corrugated SIL Microresonator** (`[#72]` deterministic γ, 2.95 mm FMCW std) | Intentional PhC backscattering replaces stochastic Rayleigh roughness for deterministic chirp-vs-coherence engineering, but cannot escape the fundamental trade-off between wider locking range and weaker linewidth compression. |

- **Cross-Domain Transfer Hooks**: `passive` (65-ch TM SiN AWG-OPA reaching `0.06°` vertical resolution `[#210]`; dual-pol 3-μm Si grating antennas `[#113]`); `nonlinear_quantum` (microcomb DPI & single-pixel chaotic 3D LiDAR `[#173]`, `[#222]`); `source` (high-power ECL + DFB-MLA chips `[#27]`, `[#141]`).
- **Evidence Anchors**: `[#72]`, `[#73]`, `[#123]`, `[#212]`.
