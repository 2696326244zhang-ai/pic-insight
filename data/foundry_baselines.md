# Integrated Photonics (PIC) Foundry & Physical Baselines Reference

> **Purpose**: Mandatory quantitative sanity-check reference for `pic-insight` **Mode C (Proposal Quantitative Audit & Kill-Switch)** and **Mode B (Targeted Proposal Generation)**.  
> **Scope**: Typical public foundry MPW PDK and peer-reviewed literature ranges at telecom wavelengths (O-band `1310 nm` / C-band `1550 nm`, unless otherwise noted). Values represent typical engineering orders of magnitude rather than guaranteed specifications of any proprietary NDA PDK.

---

## 1. Platform Core Physical & Process Baselines (SOI / SiN / TFLN / InP)

| Parameter / Metric | **SOI** (220 nm CMOS Foundry) | **SiN** (Si<sub>3</sub>N<sub>4</sub>, Thin & Thick) | **TFLN** (X-cut / Z-cut LNOI, 300–600 nm) | **InP** (Generic Monolithic Active-Passive) |
| :--- | :--- | :--- | :--- | :--- |
| **Core Refractive Index (n @ 1550 nm)** | ~3.48 | ~1.98–2.02 | n<sub>o</sub> ≈ 2.21, n<sub>e</sub> ≈ 2.14 (strong uniaxial birefringence) | ~3.17 (InP) / ~3.3–3.5 (InGaAsP / AlGaInAs MQW) |
| **Transparency Window** | 1.1–8 μm (TPA onset < 2.2 μm) | 0.4–4.5 μm (no TPA at 1550 nm) | 0.35–5 μm (no TPA at 1550 nm) | ~0.92–12 μm (bandgap-tunable active layers) |
| **Typical Waveguide Propagation Loss** | **0.5–2.0 dB/cm** (standard 220 nm strip); **0.1–0.5 dB/cm** (shallow rib / broadened) | **0.01–0.1 dB/cm** (ultra-thin 40–100 nm or damascene thick); **0.1–0.5 dB/cm** (standard 300–800 nm) | **0.03–0.3 dB/cm** (EBL + Ar<sup>+</sup> IBE/ICP-RIE + anneal); **0.3–1.0 dB/cm** (typical DUV / non-ideal etch) | **1.0–3.0 dB/cm** (passive rib / deep ridge); **0.4–1.0 dB/cm** (optimized low-doping passive) |
| **Minimum Feature Size (Foundry DUV vs. EBL)** | **130–180 nm** (193 nm DUV MPW); 50–80 nm (immersion DUV / EBL) | **150–250 nm** (DUV MPW); 50–100 nm (EBL) | **200–350 nm** (DUV stepper); **80–150 nm** (EBL) | **200–400 nm** (DUV / i-line MPW); **50–100 nm** (EBL for DFB / DBR gratings) |
| **Etch Sidewall Angle & Profile Characteristics** | **85°–90°** (vertical Cl<sub>2</sub>/HBr RIE, mature sidewall control) | **82°–88°** (vertical F-based RIE; thick >400 nm LPCVD films prone to tensile stress cracking) | **60°–75°** (sloped trapezoidal sidewall from physical Ar<sup>+</sup> ICP-RIE/IBE; amorphous redeposition requires wet clean) | **80°–88°** (CH<sub>4</sub>/H<sub>2</sub> or Cl<sub>2</sub>-based ICP-RIE; deep-ridge vs. shallow-ridge etch transitions) |
| **Typical Minimum Bend Radius (R<sub>min</sub>, low loss)** | **3–10 μm** (strip); 20–50 μm (shallow rib) | **20–50 μm** (thick 800 nm); **300–1,000 μm** (ultra-thin <100 nm) | **30–100 μm** (rib/ridge; X-cut bends require anisotropy-aware curvature) | **15–50 μm** (deep ridge); **150–500 μm** (shallow ridge) |

---

## 2. Active Tuning, Modulation & Coupling Baselines

| Parameter / Metric | **SOI** | **SiN** | **TFLN** | **InP** |
| :--- | :--- | :--- | :--- | :--- |
| **Thermo-Optic Coefficient (dn/dT)** | **~1.86 × 10<sup>−4</sup> K<sup>−1</sup>** (strong) | **~2.5 × 10<sup>−5</sup> K<sup>−1</sup>** (~7× weaker than Si) | dn<sub>e</sub>/dT ≈ 3.7 × 10<sup>−5</sup> K<sup>−1</sup>; dn<sub>o</sub>/dT ≈ 0.3 × 10<sup>−5</sup> K<sup>−1</sup> | **~2.0 × 10<sup>−4</sup> K<sup>−1</sup>** (strong) |
| **Typical Thermal Heater Power (P<sub>π</sub>)** | **15–30 mW** (standard); **1–5 mW** (air-trench / undercut) | **100–300 mW** (standard); **20–50 mW** (undercut) | **50–150 mW** (standard); **10–30 mW** (undercut) | **20–50 mW** (thermal); **<5 mW** (carrier-injection phase shifter) |
| **Electro-Optic / Modulation Mechanism & V<sub>π</sub>L** | Free-carrier plasma dispersion (PN depletion): **V<sub>π</sub>L ≈ 1.0–2.5 V·cm** (MZM), **0.5–1.0 V·cm** (L/Z-PN or MOSCAP MRM); carrier-induced loss | No native χ<sup>(2)</sup>; relies on **PZT stress-optic** (V<sub>π</sub>L ~ 10–50 V·cm, MHz BW) or hybrid integration | Linear Pockels (r<sub>33</sub> ≈ 30.8 pm/V): **V<sub>π</sub>L ≈ 1.5–3.0 V·cm** (standard TW-MZM); **1.0–1.5 V·cm** (CL-TWE / slow-light) | QCSE / Franz-Keldysh / p-i-n depletion: **V<sub>π</sub>L ≈ 0.2–1.0 V·cm** (compact ~1–3 mm MZM; higher insertion loss) |
| **Typical 3-dB EO Bandwidth** | **30–65 GHz** (TWMZM / L-PN MRM); up to **>100 GHz** (low-R MRM / Si-removed MZM) | **10–50 MHz** (PZT piezo); kHz (thermal) | **50–110+ GHz** (velocity-matched TW-MZM / CL-TWE) | **40–80 GHz** (capacitively loaded InP TWMZM / EAM) |
| **Typical Edge Coupler Loss (to SMF-28)** | **1.0–2.5 dB/facet** (inverse taper / SiN-assisted SSC; ~100 nm BW) | **0.5–1.5 dB/facet** (best mode match to SMF; >100 nm BW) | **0.5–2.0 dB/facet** (bilayer LN or SiN-assisted SSC; 3–5 dB/facet if cleaved plain ridge) | **1.5–3.5 dB/facet** (integrated SSC; 4–6 dB/facet without SSC) |
| **Typical Grating Coupler Loss** | **1.5–3.5 dB/facet** (1D, ~30–40 nm 1-dB BW); **1.8–4.0 dB** (2D) | **2.5–5.0 dB/facet** (lower index contrast; dual-layer or reflector needed for <2 dB) | **3.0–6.0 dB/facet** (without bottom reflector; ~1.5–3.0 dB with metal mirror / SiN hybrid) | Rarely used (typically edge-coupled / angled facet) |

---

## 3. Thermal Management & Heterogeneous Integration Bottlenecks

| Platform | Primary Thermal Management Bottlenecks | Primary Heterogeneous Integration & Packaging Bottlenecks |
| :--- | :--- | :--- |
| **SOI** | Thick 2–3 μm BOX (κ<sub>SiO<sub>2</sub></sub> ≈ 1.4 W/m·K) traps heat from bonded III-V lasers and high-density MRM heaters; strong dn/dT causes **~70–100 pm/K** ring resonance drift requiring closed-loop thermal stabilization; TPA/FCA self-heating caps mW-class resonant power handling. | No native direct-bandgap light source; requires wafer/die bonding (O<sub>2</sub> plasma / BCB), micro-transfer printing (μTP), or butt-coupled / PWB hybrid lasers; tight fiber alignment (±1–2 μm for 1 dB) without SSC. |
| **SiN** | Very weak dn/dT makes passive filters thermally stable (~10–20 pm/K) but drives **high heater power (P<sub>π</sub> > 100 mW)** and thermal crosstalk in large thermo-optic switch meshes. | No native light emission or high-speed Pockels EO effect; thick >700 nm LPCVD films require stress-relief trenches or photonic damascene flow; active functionality relies on heterogeneous III-V / TFLN / PZT / 2D-material co-integration. |
| **TFLN** | 2–4.7 μm BOX limits heat dissipation; **DC bias drift** (photorefractive charge accumulation, pyroelectric effect, dielectric relaxation in SiO<sub>2</sub> cladding) destabilizes the bias point; unetched Si handle causes high microwave loss at >40 GHz unless HR-Si (≥ 3–5 kΩ·cm) or substrate undercut is used. | Sloped 60°–75° sidewalls and physical dry-etch chemistry limit small-gap/dense passive scaling; in-plane X-cut birefringence complicates bends and AWGs (requires 45° symmetry or anisotropy compensation); lacks native electrical gain (requires III-V bonding / PWB / rare-earth optical pumping); CMOS contamination concerns in standard Si fabs. |
| **InP** | High thermal impedance of quaternary active regions and deep-ridge mesas requires p-side-down mounting or thermal shunts at high bias currents; self-heating causes wavelength chirp and gain rollover. | Small wafer diameter (2–4 inch) and high die cost/mm<sup>2</sup> vs. 200/300-mm CMOS SiPh; higher passive waveguide loss (1–3 dB/cm) limits long delay lines and ultra-high-Q cavities; regrowth / butt-joint active-passive interfaces add parasitic reflection and yield loss. |

---

## 4. Hybrid & Active Gain Media Reference Baselines

> **Core Physical Principle — Photoluminescence (PL) ≠ Net Optical Gain**: Observing strong PL or spontaneous emission enhancement does **not** prove net optical gain. Net modal gain requires population inversion overcoming Auger recombination, trion/free-carrier absorption, and all waveguide/scattering/electrode losses: **Γ<sub>gain</sub> · g<sub>film</sub> > α<sub>total</sub>** (always verify exact unit conversion `1 cm⁻¹ = 4.342945 dB/cm` via `scripts/pic_calc.py gain`).

| Gain Medium System | Typical Pumping Regime | Typical Material Net Gain Order (g<sub>film</sub>) | Typical Integration Route | Primary Failure & Parasitic Bottlenecks |
| :--- | :--- | :--- | :--- | :--- |
| **III-V Epitaxial MQW / Epitaxial QD** (InGaAsP, AlGaInAs, InAs/GaAs QD) | **CW Electrical injection** (mature room-temperature lasing) | **~500–2,000 cm<sup>−1</sup>** (MQW material gain; modal gain ~20–80 cm<sup>−1</sup>); QD lower peak gain but high temperature/reflection tolerance | Wafer/die bonding (O<sub>2</sub> plasma / BCB), micro-transfer printing (μTP), butt-coupling / PWB, or selective heteroepitaxy | Thermal impedance over thick BOX; active-passive transition reflection; bonding alignment and wafer-scale yield/cost |
| **Rare-Earth Doped Waveguides** (Er<sup>3+</sup> / Yb<sup>3+</sup> / Tm<sup>3+</sup> in LNOI, SiN, Al<sub>2</sub>O<sub>3</sub>) | **CW Optical pumping** (980 nm or 1480 nm pump diode) | **~0.5–5 cm<sup>−1</sup>** (~2–20 dB/cm net waveguide gain in cm-scale spirals or high-Q microcavities) | Uniform ion-doped wafer (Er:LNOI), co-sputtering (Er:Al<sub>2</sub>O<sub>3</sub>), or ion implantation | Low gain per unit length (requires low-loss cm-scale waveguides or Q > 10<sup>6</sup> cavities); cooperative upconversion & excited-state absorption (ESA); no native electrical pumping |
| **Colloidal Quantum Dots (CQD)** (e.g., PbS, CdSe/CdS core-shell) | **Pulsed optical pumping** (ns/fs) typical; CW optical or electrically driven lasing remains highly challenging | **~50–500 cm<sup>−1</sup>** (under strong pulsed optical excitation; film-quality & ligand-dependent) | Spin-coating, dip-coating, inkjet printing, or localized trench/window deposition atop passive PICs | Fast multi-exciton **Auger recombination** (sub-ns to ps); strong electric-field **QCSE & exciton dissociation/quenching** under bias electrodes; ligand conductivity vs. optical scattering loss; photostability & thermal degradation |
| **Halide Perovskites** (e.g., CsPbBr<sub>3</sub>, MAPbI<sub>3</sub>, quasi-2D) | **Pulsed optical pumping** dominant; CW optical lasing requires strict thermal management; room-temp CW electrical lasing remains unresolved | **~100–1,000 cm<sup>−1</sup>** (under pulsed optical excitation; lower sustained net gain under CW) | Spin-coating, vapor deposition, micro-transfer, or patterned window infiltration atop passive waveguides | **Field-induced ion migration** & phase segregation under DC/RF electric fields; low thermal conductivity (~0.3–0.5 W/m·K) causing self-heating roll-off; moisture/oxygen degradation requiring encapsulation; high refractive index (n ≈ 2.2–2.5) can dilute grating coupling κ or alter single-mode cut-off |

---

## 5. Mode C Hard-Constraint Trigger Rule (≥ 10× Baseline Deviation Audit)

When executing **Mode C (Proposal Quantitative Audit)** or **Mode B (Final Red-Line Check)**, compare every claimed metric in the candidate proposal against the corresponding platform column above:

1. **Mandatory Baseline Alignment**: Explicitly list the target platform's baseline range vs. the proposal's claimed metric (propagation loss, V<sub>π</sub>L, 3-dB bandwidth, P<sub>π</sub>, coupling loss, footprint, minimum feature size).
2. **≥ 10× (1 Order of Magnitude) High-Risk Trigger**: Any assumption exceeding the platform baseline by **≥ 1 order of magnitude** (e.g., claiming `<0.05 dB/cm` in standard 220 nm SOI strip without broadening or shallow rib, `V_pi*L < 0.15 V*cm` in a non-resonant TFLN MZM without verified slow-light net gain Γ<sub>LN</sub> · S, `P_pi < 2 mW` in non-undercut SiN, or `<0.2 dB/facet` coupling to plain SMF-28 without SSC) **without a concrete, quantitatively self-consistent physical breakthrough path** MUST trigger a **High-Risk Warning** and be written directly into the proposal's **Quantitative Kill-Switch**.
3. **Cross-Parameter Side-Effect Check**: Improvements in one row (e.g., air undercut to reduce P<sub>π</sub> by 5×, or slow-light n<sub>g</sub> boost to shrink V<sub>π</sub>L) must be audited against coupled constraints (thermal time constant, mechanical reliability, n<sub>g</sub><sup>2</sup> scattering loss, Z<sub>0</sub> impedance drift, and DUV linewidth tolerance).

---

*Disclaimer: All numerical ranges above reflect typical public foundry MPW and peer-reviewed literature orders of magnitude (2018–2026) compiled for engineering order-of-magnitude sanity checks, and do not represent guaranteed specifications of any specific commercial foundry process.*
