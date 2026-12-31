# Mechanism & Conflict Atlas — `source` (On-Chip Lasers & Optical Amplifiers)

> Synthesized strictly from 37 verified `source` insights in `data/starter_seed.json.gz`. Every `[#id]` anchor maps directly to `insights.id`. Conflicts are preserved explicitly rather than averaged.

---

## `SRC-01`: Self-Injection Locking (SIL) & Meter-Scale Coil Frequency Stabilization

- **Core Physics & Design Lever**: Lock a compact semiconductor gain diode to a high-Q passive resonator (via Rayleigh/Sagnac back-reflection in SIL) or to a meter-scale ultra-low-loss SiN coil/spiral discriminator (via PDH or modulation-free Fano-MZI locking), suppressing laser white frequency noise by `(Q_ext / Q_laser)²` and approaching the cavity thermorefractive noise (TRN) floor. Design levers include coupler-phase dispersion engineering, external round-trip delay, core aspect ratio (scattering vs. confinement), and monolithic piezo/Brillouin co-integration.
- **Valid Regime**: Ultra-low-loss SiN (0.045–0.1 dB/m to 0.1 dB/cm) or TFLN/SOI cavities from 461 nm visible (`[#49]`) through 674/698 nm (`[#47]`) to 1348/1550 nm (`[#26]`, `[#29]`, `[#95]`, `[#99]`, `[#141]`); achieves sub-Hz to tens-of-Hz Lorentzian/integral linewidths (`0.45 Hz`–`58.4 Hz`) and mW-class thresholds (`5–15 mW` for octave-spanning Brillouin lasers `[#47]`).
- **Failure Modes & Hard Bottlenecks**:
  - External cavity round-trip time `>100 ps` (`>2 cm`) triggers multi-valued SIL mode hopping (`[#141]`);
  - Ultra-thin cores at short wavelengths reduce Sagnac reflectivity and narrow the SIL locking range (`[#49]`);
  - Thermal tuning bandwidth rolls off sharply for fast FMCW chirps (`[#141]`);
  - Practical integral linewidth is capped by acoustic pickup, unexplained 10–100 kHz excess noise (`[#95]`), or second-order Stokes onset (`[#47]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **High-Q Microresonator SIL** (`[#26]` <10 Hz endless SIL; `[#141]` 49.86 Hz, 42 GHz static chirp) | **Extended Broadband Low-Q Cavity** (`[#31]` 0.45 Hz Lorentzian, −8.1 dB back-reflection tolerance) | High-Q rings minimize footprint and relax cavity length, but amplify TRN and impose tight detuning/phase sensitivity (`<100 ps` roundtrip `[#141]`); broadband low-Q cavities suppress TRN and back-reflection instability at the expense of larger extended-cavity footprint. |
| **25-nm Ultra-Thin SiN @ 461 nm** (`[#49]` <30 kHz, >1 mW, 1 MHz chirp, lower interface scattering) | **50-nm SiN @ 461 nm** (`[#49]` wider 900 MHz chirp excursion, higher scattering loss) | Lower modal confinement in 25-nm SiN suppresses both sidewall and top/bottom blue scattering, but weakens Sagnac mirror reflectivity and shrinks the SIL locking range—do not extrapolate 50-nm chirp excursion onto 25-nm cores without redesigning bend radius. |
| **Active PDH Lock to 4-m SiN Coil** (`[#95]` 36 Hz ILW, 1.8×10<sup>−13</sup> ADEV; `[#47]` 6–13 Hz TRN ceiling) | **Modulation-Free Fano Coil-MZI / 25-m Spiral** (`[#99]` 58.4 Hz, no EOM/AOM; `[#29]` 12 Hz, 5.6×10<sup>−14</sup> fractional noise) | Modulation-free Fano-MZI eliminates discrete EOM/AOM SWaP overhead (`[#99]`), whereas 4–25 m coils trade massive chip footprint (9.0-mm min bend radius `[#95]`) and acoustic sensitivity against narrow capture range. |
| **Single-Parameter MRR Tuning** (`[#141]` narrow mode-hop-free range) | **2D Synchronized Ring + Phase Tuning / Coupler-Dispersion Endless SIL** (`[#141]` 42 GHz, TBWP 5.1×10<sup>7</sup>; `[#26]` locked across all currents) | Tuning only the ring breaks feedback-phase matching; wide mode-hop-free operation requires either synchronized 2D phase tracking (`[#141]`) or overlapping locking branches via spatial coupler dispersion (`[#26]`). |

- **Cross-Domain Transfer Hooks**: `nonlinear_quantum` (turnkey SIL soliton microcomb pumps and integrated 4-m reference coils for optical frequency division); `detector_sensor` (high-TBWP FMCW LiDAR and atomic/gas spectroscopy); `modulator` (PPR + SIL hybrid DML bandwidth extension `[#145]`).
- **Evidence Anchors**: `[#26]`, `[#29]`, `[#30]`, `[#31]`, `[#47]`, `[#49]`, `[#95]`, `[#99]`, `[#141]`, `[#145]`.

---

## `SRC-02`: Extended-Cavity Vernier & Low-κ DBR Tunable Semiconductor Lasers

- **Core Physics & Design Lever**: Couple a III-V semiconductor gain section (butt-coupled, flip-chip, or heterogeneously bonded) to a low-loss passive Si/SiN/TFLN external feedback network—cascaded Vernier microrings, Sagnac-embedded multi-ring reflectors, or cm-scale low-κ Bragg gratings—to multiply effective optical cavity length (`3.5–50 cm`) while selecting a single longitudinal mode over 10–118 nm without semiconductor two-photon absorption.
- **Valid Regime**: Visible red (`684 nm` AlGaInP–SiN `[#190]`, 2.3 kHz) to telecom S/C/L bands (`1460–1625 nm`, `[#46]`, `[#51]`, `[#53]`, `[#98]`, `[#143]`, `[#188]`, `[#192]`); achieves `40 Hz–10 kHz` intrinsic linewidths, `4.8–37+ mW` output power, `>39–46 dB` SMSR, and `10.8–118 nm` tuning.
- **Failure Modes & Hard Bottlenecks**:
  - Cavity-length enhancement dilutes single-phase-shifter tuning sensitivity (`10 pm/rad` `[#143]`);
  - SiN thermo-optic heaters consume `290–380 mW/π` (`[#143]`) to `~400 mW/2π` (`[#190]`), requiring TEC cooling and multi-channel heater control;
  - Missing an intracavity tunable output coupler couples output extraction to Vernier filtering, degrading spectral power flatness and linewidth (`[#190]`);
  - Propagation loss in the passive external cavity (`0.1 dB/cm` `[#46]`, `0.16 dB/cm` `[#51]`) ultimately caps photon lifetime.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **3-Ring Cascaded / Sagnac Vernier ECL** (`[#46]` 40 Hz, >70 nm, 23 mW; `[#188]` <100 Hz, 118 nm, RIN ≤ −155 dBc/Hz) | **15-mm Low-κ Extended DBR on Si** (`[#51]` ~1 kHz / >37 mW, <500 Hz ring-assisted) | Vernier rings pack decimeter effective cavity length into compact area for >70–118 nm tuning, but require multi-heater synchronous tuning (`[#143]`, `[#190]`); extended low-κ DBRs simplify single-mode stability and boost output power (>37 mW) at the cost of 15-mm linear footprint and narrower tuning. |
| **Phase-Section-Only Continuous Tuning** (`[#143]` 10 pm/rad) | **Synchronous Vernier + Bus Phase Co-Tuning** (`[#143]` 28 pm/rad, 2.8× gain at 2.2 kHz) | High-finesse Vernier enhancement (`13.7×` length multiplier `[#143]`) dilutes bus-phase tuning by the inverse effective-length ratio; wide mode-hop-free sweeps strictly require co-tuning ring and phase sections. |
| **Direct III-V/Si Wafer Bonding** (`[#51]`, `[#188]` ideal thermal contact, ultra-flat surface required) | **10-nm Ultra-Thin BCB Adhesive Bonding** (`[#53]` 45.1 K/W, 13.6 mW, <10% rollover gap vs. direct) | Conventional thick BCB causes severe thermal rollover, but thinning BCB to 10 nm closes the power gap to <10% while relaxing roughness tolerance—results do not extrapolate to >100-nm BCB layers. |
| **Telecom SiN Vernier** (`[#46]` 40 Hz, 23 mW) | **Visible 684-nm SiN Vernier** (`[#190]` 2.3 kHz, 4.8 mW, >39 dB SMSR, ~400 mW/2π heater) | Short-wavelength Rayleigh scattering and dense longitudinal modes (`1.0 pm` spacing vs. `0.46 pm` Vernier FWHM) sharply raise loss, reduce power, and trigger multimode RF beating when heaters detune. |

- **Cross-Domain Transfer Hooks**: `detector_sensor` (dual hybrid InP–SiN DBR photonic microwave beatnote source tunable over 150 GHz `[#192]`; QKD wavelength-agile ECL `[#98]`); `modulator` (co-integrated low-RIN laser + TFLN/SOI modulator transmitters).
- **Evidence Anchors**: `[#46]`, `[#51]`, `[#53]`, `[#98]`, `[#143]`, `[#188]`, `[#190]`, `[#192]`.

---

## `SRC-03`: Isolator-Free Feedback Resilience, Active Isolation & Multi-Channel Arrays

- **Core Physics & Design Lever**: Overcome reflection-induced coherence collapse and multi-channel power/wavelength drift without bulky magneto-optic isolators via four distinct levers: (i) low-α<sub>H</sub> / high-damping epitaxial QD gain (`[#50]`), (ii) spectral Vernier–MZI feedback phase co-design (`[#149]`), (iii) magnet-free RF electro-optic synthetic-motion isolators (`[#28]`), or (iv) REC multi-wavelength DFB arrays with dual-SOA equalization/gating (`[#27]`), self-heating TEC-free tuning (`[#189]`), or on-chip AMZI/ADC frequency-bridge locking (`[#187]`).
- **Valid Regime**: Isolator-free PIC transmitters (`10–180 Gb/s` `[#50]`, `[#149]`), broadband multi-laser visible/NIR isolation (`770–800 nm` `[#28]`), DWDM C-band transmitters (`39–60 nm` `[#27]`, `[#189]`), and coherent PON (`±85 MHz` lock `[#187]`).
- **Failure Modes & Hard Bottlenecks**:
  - Epitaxial QD lasers still hit a hard coherence-collapse ceiling at **−6.7 dB (21.4%)** optical feedback (`[#50]`);
  - Active synthetic-motion EO isolators require continuous RF drive across four parallel waveguides (`[#28]`);
  - Multi-channel DFB arrays without PE-SOA equalization exhibit ~10 dB inter-channel power non-uniformity (`[#27]`), and PWB/self-heating arrays trade switching speed and serial bond throughput (`[#189]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Passive Reflection Tolerance** (`[#50]` QD laser up to −6.7 dB; `[#31]` low-Q ECL up to −8.1 dB; `[#149]` Vernier–MZI spectral co-design @ 180 Gb/s) | **Active Magnet-Free EO Isolator** (`[#28]` ~30 dB peak, >20 dB simultaneous dual-laser isolation over 10 nm) | Passive tolerance avoids active RF drive and insertion loss, but fails abruptly above −6.7 to −8.1 dB reflection; active EO synthetic-motion isolation protects arbitrary lasers up to ~30 dB at the cost of four-waveguide RF power and circuit area. |
| **TEC-Free Self-Heating 4×4 REC DFB Matrix** (`[#189]` 39.04 nm gap-free + PWB to 50-GHz TFLN MZM) | **Monolithic REC 8×3 DFB + PE-SOA + PG-SOA** (`[#27]` 0.3 dB flatness across 60 nm, 100 wFBGs) | Exploiting compact self-heating removes TEC overhead (`[#189]`) but couples wavelength to drive current/thermal crosstalk; adding dedicated PE-SOA/PG-SOA stages (`[#27]`) flattens power from 10 dB to 0.3 dB at higher electrical power and monolithic InP die cost. |
| **Low-Cost Dual-DFB + TFLN AMZI/ADC Lock** (`[#187]` ±85 MHz LO & 30 nm ± 85 MHz upstream) | **Narrow-Linewidth Tunable ECL** (`[#188]` <100 Hz, 118 nm) | Active frequency-bridge locking meets beyond-50G coherent PON cost budgets with cheap DFBs (`[#187]`), but cannot match sub-kHz ECL phase noise required for high-order coherent DWDM or long-range FMCW LiDAR. |

- **Cross-Domain Transfer Hooks**: `modulator` (isolator-free ECL + TFLN MZM co-packaging `[#149]`, `[#189]`); `detector_sensor` (multi-wavelength pulsed interrogation chips `[#27]`); `compute_interconnect` (WDM laser banks for CPO transceivers).
- **Evidence Anchors**: `[#27]`, `[#28]`, `[#31]`, `[#50]`, `[#149]`, `[#187]`, `[#189]`.

---

## `SRC-04`: Heterogeneous III-V-on-Si/TFLN Integration, Direct Epitaxy & Reliability Physics

- **Core Physics & Design Lever**: Bridge the indirect-bandgap limitation of Si/SiN/TFLN via four integration paradigms: (i) substrate-etched P-side-down flip-chip Au–Au bonding (`[#48]`), (ii) asymmetric step-graded dislocation-filtered direct QD heteroepitaxy on (001) Si (`[#52]`), (iii) selective buried-heterostructure photonic-crystal cavities eliminating etched active sidewalls (`[#147]`), or (iv) heterogeneous mid-IR interband cascade lasers on SOI (`[#148]`), alongside C-DLTS defect diagnostics (`[#146]`) and excitable FP-SA spiking laser integration (`[#97]`).
- **Valid Regime**: Uncooled high-power TFLN transmitters (`60 mW` passive / `25 mW` active `[#48]`), 1310-nm CMOS-Si QD lasers (`>200,000 h @ 80 °C` `[#52]`), 1459-nm HPhC nanocavities (`T₀ = 100 K`, up to 353 K `[#147]`), and 3.6-μm mid-IR SOI ICLs (up to 50 °C pulsed `[#148]`).
- **Failure Modes & Hard Bottlenecks**:
  - Deep-etched flip-chip trench sidewall angle (~85°) enforces a hard minimum `~500 nm` air gap between DFB and TFLN horn facets (`[#48]`);
  - Back-end contact annealing drives **thermal Zn p-dopant diffusion** into C-band active regions, degrading quantum efficiency regardless of transfer-printing quality (`[#146]`);
  - Buried HPhC (`[#147]`) and mid-IR ICL-on-Si (`[#148]`) demonstrations remain limited to pulsed optical/electrical operation rather than room-temperature CW.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Flip-Chip Trench Bonding on TFLN** (`[#48]` 60 mW passive, 25 mW uncooled, 50-GHz MZM) | **Direct Epitaxial QD on (001) Si** (`[#52]` TDD 10<sup>6</sup> cm<sup>−2</sup>, >200,000 h @ 80 °C) | Flip-chip P-side-down bonding bypasses thick BOX thermal traps immediately (`[#48]`) but incurs serial die placement and a `~500 nm` trench-gap coupling floor; direct epitaxy enables wafer-scale CMOS manufacturing (`[#52]`) but needs thick graded dislocation-filter buffers that complicate passive-waveguide coupling. |
| **Transfer-Printing Damage Hypothesis** (often blamed for post-process efficiency loss) | **C-DLTS Root-Cause Isolation** (`[#146]` identical post-anneal degradation on native InP & Si) | Efficiency loss after contact annealing stems from thermal Zn diffusion into the active region rather than μTP mechanical stress—changing bonding method without lowering anneal thermal budget or switching p-dopant will not fix it. |
| **Mid-IR QCL on Si** (high threshold drive power) | **Mid-IR ICL on SOI** (`[#148]` 3.6 μm, 1–2 orders lower threshold power) | Interband cascade transitions avoid fast LO-phonon non-radiative decay present in QCLs, slashing threshold power by 10–100×, though CW room-temperature SOI integration remains constrained by thermal impedance. |

- **Cross-Domain Transfer Hooks**: `compute_interconnect` (FP-SA excitable spiking laser neurons `[#97]` and uncooled CPO laser integration `[#48]`, `[#53]`); `detector_sensor` (3.6-μm mid-IR ICL-on-Si gas sensing PICs `[#148]`).
- **Evidence Anchors**: `[#48]`, `[#52]`, `[#53]`, `[#97]`, `[#146]`, `[#147]`, `[#148]`.

---

## `SRC-05`: Monolithic Rare-Earth-Doped & Organic/Dye Hybrid Optically Pumped Sources

- **Core Physics & Design Lever**: Avoid III-V heterogeneous integration altogether by doping passive high-Q waveguides directly with rare-earth ions (`Er³⁺` in Z-cut LNOI `[#94]`, `[#96]`, `[#142]`, `[#193]` or sputtered `Er:Al₂O₃` on SiN `[#144]`) or depositing dye-doped organic claddings/microdisks onto single-lithography SiN waveguides (`[#100]`, `[#191]`), pumped optically (976–980 nm for Er³⁺; visible/pulsed pump for organic dyes).
- **Valid Regime**: Monolithic C-band Er:LNOI microlasers (`~20–250 μW` threshold, `Q > 10⁶` `[#96]`, `[#193]`) and waveguide amplifiers (`5.2 dB` in 5 mm `[#94]` up to `>20 dB` in 10 cm `[#142]`), CMOS `Er:Al₂O₃` Vernier lasers (`46 nm` tuning, `1.6 mW` `[#144]`), and disposable visible SiNOH biosensor chips (`[#100]`, `[#191]`).
- **Failure Modes & Hard Bottlenecks**:
  - **No native electrical injection** (all devices require external optical pumping; `Er:Al₂O₃` needs `107 mW` 980-nm pump for `1.6 mW` output = `2.2%` slope efficiency `[#144]`, and 5-mm Er:LNOI PCE saturates at `0.2%–1%` `[#94]`);
  - Heavy Er³⁺ doping (`~1.9×10²⁰ cm⁻³` `[#142]`) triggers energy-transfer upconversion (ETU) and quenched-ion absorption;
  - High pump powers drive Er:LNOI microrings into multimode comb-like lasing (`[#193]`) and reverse microdisk thermal/PR tuning slope sign above `13 mW` (`[#96]`);
  - Organic dye lasers suffer pulsed-only operation and intrinsic photobleaching (`[#100]`, `[#191]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Compact 5-mm Air-Clad Er:LNOI** (`[#94]` 5.2 dB net gain, 1.13–2.0 dB/cm loss, 0.2%–1% PCE) | **10-cm Ta₂O₅-Clad PLACE Er:LNOI** (`[#142]` >20 dB net gain at 1532 nm, 1.9×10²⁰ cm⁻³) | High-index Ta₂O₅ cladding reshapes mode overlap to suppress quenched-ion absorption and PLACE slashes scattering loss, but requires 20× longer (10 cm) spiral length and specialized chemo-mechanical etching. |
| **EBL + Ar⁺ ICP-RIE Er:LNOI Microring** (`[#193]` 0.1 mol%, Q > 10⁶, ~20 μW threshold, planar bus-coupled) | **fs-Laser + CMP + HF-Undercut Er:LNOI Microdisk** (`[#96]` 1 mol%, Q = 1.02×10⁶, 250 μW, tapered fiber) | Standard planar EBL + ICP-RIE achieves lower threshold (`20 μW`) via low doping and bus coupling, whereas CMP microdisks demonstrate bidirectional pump-power tuning (`−17.03` → `+10.58 pm/mW` across 13 mW) at the expense of non-planar undercut and tapered-fiber coupling. |
| **Rare-Earth Inorganic Gain** (`[#144]`, `[#193]` CW stable, telecom C-band, 2.2% slope eff.) | **Dye-Doped Organic SiNOH** (`[#100]` <100 μJ/mm² pulsed; `[#191]` single-litho visible biosensor) | Organic dyes unlock ultra-low-cost single-lithography visible integration for disposable point-of-care sensors, but cannot sustain CW electrical/long-term telecom operation due to photobleaching. |

- **Cross-Domain Transfer Hooks**: `detector_sensor` (single-lithography visible SiNOH biophotonic chips `[#191]`); `nonlinear_quantum` (monolithic rare-earth gain inside TFLN/SiN microcomb chips); `passive` (Ta₂O₅ cladding engineering `[#142]` and low-loss PLACE/ICP-RIE LN etching `[#193]`).
- **Evidence Anchors**: `[#94]`, `[#96]`, `[#100]`, `[#142]`, `[#144]`, `[#191]`, `[#193]`.
