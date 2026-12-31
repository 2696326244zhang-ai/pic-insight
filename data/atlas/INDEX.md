# Mechanism & Conflict Atlas — Global Index (`data/atlas/INDEX.md`)

> **Macro-First Entry Point**: Read this index before querying individual papers. Synthesizes all **228 verified four-element insights** in `data/starter_seed.json.gz` into **30 conflict-preserving Mechanism Cards** across **6 balanced PIC domains** (`source`, `modulator`, `passive`, `detector_sensor`, `nonlinear_quantum`, `compute_interconnect`).  
> Load specific manuals via `python scripts/pic_kb_client.py --atlas <cat1,cat2>`.

---

## 1. Domain Mechanism Directory (30 Cards / 228 Evidence Anchors)

### `source` — On-Chip Lasers & Amplifiers ([`source.md`](source.md), 5 cards, 37 insights)
- **`SRC-01`** *Self-Injection Locking & Meter-Scale Coil Stabilization*: High-Q SIL vs. extended low-Q cavities; `<100 ps` roundtrip stability vs. TRN floor and short-wavelength scattering.
- **`SRC-02`** *Extended-Cavity Vernier & Low-κ DBR Tunable Lasers*: Cavity-length linewidth compression vs. tuning-sensitivity dilution, SiN heater power, and bonding thermal impedance.
- **`SRC-03`** *Isolator-Free Feedback Resilience, Active Isolation & Multi-Channel Arrays*: Passive reflection ceilings (−6.7 to −8.1 dB) vs. active magnet-free EO isolation and TEC-free vs. SOA-flattened arrays.
- **`SRC-04`** *Heterogeneous III-V Integration, Direct Epitaxy & Reliability*: Flip-chip trench gap vs. direct QD-on-Si buffers, Zn contact-anneal diffusion root cause, and pulsed mid-IR/HPhC limits.
- **`SRC-05`** *Monolithic Rare-Earth-Doped & Organic Hybrid Optically Pumped Sources*: Optical-pump PCE/ETU ceilings, air-clad vs. Ta₂O₅-clad Er:LNOI, and disposable visible SiNOH photobleaching limits.

### `modulator` — Integrated Optical Modulators ([`modulator.md`](modulator.md), 5 cards, 38 insights)
- **`MOD-01`** *Velocity- & Impedance-Matched Traveling-Wave Pockels Modulators*: Etched thick-BOX CL-TWE vs. etchless SiN-loaded LNOI, TFLN DC drift vs. TFLT/Si-heater decoupling, and IM vs. coherent MTP length laws.
- **`MOD-02`** *Resonant, Standing-Wave, Coupling-Modulated & Linearized Compact Modulators*: Breaking photon-lifetime limits via coupling modulation vs. narrowband RF standing-wave, FP mode-conversion, and non-Hermitian loss ceilings.
- **`MOD-03`** *All-Silicon Carrier-Depletion & Plasma-Absorption Microring Modulators*: Depletion L-PN/Bezier sub-fJ/bit vs. MOSCAP plasma-absorption 27-dB ER, optical peaking vs. ER/IL & TPA bistability, and DMT vs. PAM-4 over 5 km.
- **`MOD-04`** *Foundry Silicon Traveling-Wave MZMs*: Standard PDK + light FFE vs. fragile substrate undercut, 2-μm scaling, and `>7.9 kGy` H₂ radiation-passivation saturation.
- **`MOD-05`** *Hybrid Organic/FN-LC, Plasmonic/ITO, Piezo-Acousto-Optic & Wurtzite Modulators*: Slotted SOH/CC-SOH loss & RF ohmic limits vs. poling-free non-slotted FN-LC, sub-ENZ ITO RC cap, and SAW vs. 9-GHz XBAR.

### `passive` — Waveguides, Couplers, AWGs, Switches & Filters ([`passive.md`](passive.md), 5 cards, 41 insights)
- **`PAS-01`** *Fiber-to-Chip Edge, Grating, Polymer-ORDL & Extreme Mode Couplers*: Inorganic SiON CLDWG (N–H loss <1527 nm) vs. EBL-free SiN SSC, lithographic vs. flip-chip ORDL warpage, and backside-mirror vs. front-side GCs.
- **`PAS-02`** *Ultralow-Loss Waveguides, Compact Bends, Crossings & TFLN Passivation*: Single-pol low-backscatter MMI vs. broadband dual-pol/4-mode crossings, compact bend loss knees, and uncladded TFLN 500 °C PR anneal vs. RF cladding.
- **`PAS-03`** *Anisotropy-Tolerant Ferroelectric & Low-Phase-Error SiN/SOI AWGs*: 45°-aligned X-cut TFLN vs. wafer-scale low-birefringence TFLT (Rowland vs. Confocal), and passive SiN TM accuracy vs. active SOI AMZI trimming.
- **`PAS-04`** *Low-Power Switches, Non-Volatile PCM, Zero-Change MEMS & Polarization Control*: Embedded Si-in-SiN TO (1.31 mW volatile) vs. 32-V foundry MEMS (nW hold) vs. 1.4×10⁸-cycle Sb₂Se₃ PCM (600 μs slow, ITO heater limit).
- **`PAS-05`** *High-Rejection Bragg Gratings, SWG Filters, Etchless LN Cavities & Dispersion*: Z-folded 83-dB pump rejection, evanescent SWG Bragg, digital 5-bit CMWG dispersion, and etchless SiN-LNOI Γ<sub>LN</sub> vs. FSR-matched straight racetracks.

### `detector_sensor` — Photodetectors, Spectrometers, OPAs & Sensors ([`detector_sensor.md`](detector_sensor.md), 5 cards, 37 insights)
- **`DET-01`** *Ultra-Fast & High-Power Ge / GeSn Waveguide PDs & Multiport Summing*: 265-GHz Ge fin transit speed vs. distributed SiN-coupled 20-mA linearity, high-field Ge vs. GeSn at 2–3.2 μm, and fan-shaped 61-port summing.
- **`DET-02`** *2D-Material, Graphene-Plasmonic, Flexible & Mid-IR Waveguide PDs*: Biased 155-GHz graphene vs. zero-bias 4.2-μm PTE, etched-ridge vs. planar PE-TFLN 2D transfer (38× gap), and uncooled CMOS vs. 200-K InAsSb.
- **`DET-03`** *Computational, Diffractive-Speckle & Reconfigurable Microcavity Spectrometers*: Active single-output multiplexing vs. passive snapshot arrays, PSO decorrelation vs. calibration-free topological waveguides, and deterministic MRR+AWG.
- **`DET-04`** *Stationary On-Chip FTS, Coherent THz & High-Confinement Mid-IR Gas Sensors*: 160-ch SiN Raman FTS (external camera) vs. camera-free CQD standing-wave FTS, and >100% slow-light air confinement.
- **`DET-05`** *Solid-State OPAs, PhC-SIL FMCW LiDAR & Hybrid FBG/MEMS Interrogation*: Passive 82%-fill serpentine SOI tile vs. active 140° SiN-on-Si OPA+ECL, and PhC-SIL chirp-range vs. linewidth trade-off.

### `nonlinear_quantum` — Microcombs, Frequency Conversion & Quantum PICs ([`nonlinear_quantum.md`](nonlinear_quantum.md), 5 cards, 39 insights)
- **`NLQ-01`** *High-Efficiency Soliton Microcombs*: Breaking the ~1% single-ring ceiling via photonic molecules (55%), laser-cavity solitons (72%), high-dispersion chirped-Bragg FPs (+1.5 dBm/line), or thin normal-dispersion platicons (17.3%).
- **`NLQ-02`** *Turnkey Access, Thermal/SRS Control & Field-Robust Locking*: X-cut ring AMX/SRS failure vs. straight PCR FP cavities & 2-μm pumping, Euler thermal balancing, dynamic SiC polarization recycling, and 49- vs. 231-GHz AMX robustness.
- **`NLQ-03`** *Hybrid Kerr–EO Combs, Synthetic Crystals, Vortex Combs & Quantum Cluster States*: Cascaded Kerr–EO spacing-vs-span decoupling (2,589 lines), 1D–4D EO frequency crystals, 60-qumode CV cluster states, and OAM vortex combs.
- **`NLQ-04`** *Microcomb Microwave/THz Photonics, OFD & RF Channelizers*: Active PZT-OFD (−114 dBc/Hz @ 109.5 GHz) vs. passive OFD alignment, PSC rep-rate multiplication (3.52 fs @ 66 GHz), and normal-dispersion ripple vs. soliton-crystal flatness.
- **`NLQ-05`** *Chaotic & Soliton Microcombs for Ranging, 3D LiDAR, Bayesian AI & Chaos Crypto*: Coherent km-scale nm DPI vs. 1-MHz single-pixel chaotic RMCW 3D LiDAR, comb physical entropy, and >80-ch FWM chaos sync.

### `compute_interconnect` — Photonic Computing, CPO & Interconnects ([`compute_interconnect.md`](compute_interconnect.md), 5 cards, 36 insights)
- **`CMP-01`** *Non-Volatile, Multi-Dimensional & 2D+3D High-Density Photonic Tensor Cores*: Low-loss GST3215/Sb₂Se₃ weights, `k² → k` carrier reduction, 100× RF+WDM+space parallelism, and 2D+3D static two-photon diffractive layers.
- **`CMP-02`** *In-Situ Training, Hardware-Robust Topology Search & Neural Surrogates*: Adjoint optical backprop vs. forward-only DFA vs. PSO, OEO net-gain cascadability, and DC-noise-aware topology search vs. fixed-mesh retraining.
- **`CMP-03`** *Integrated Photonic Reservoir Computing & Spiking Neuromorphic Hardware*: Above-threshold multi-sample InP delay RC (50-node ceiling), PRBS cheating pitfalls, small-world eigenvector gains, and III-V vs. graphene-Si spiking neurons.
- **`CMP-04`** *Co-Packaged Optics, Disaggregated Interconnects & Extreme Packaging*: Host-SERDES switch power decomposition, flip-chip EIC-to-PIC thermal coupling, 3-dB warehouse-scale margin, and adhesive-free 3.8–973 K chemical bonding.
- **`CMP-05`** *Monolithic Coherent / Non-Coherent Transceivers & ML Interrogation*: DSP-bottlenecked SOI CV-QKD vs. exotic modulators, LO-free MRR WDM BPSK vs. coherent QAM, and ML-assisted AWG FBG demodulators.

---

## 2. High-Frequency Cross-Domain Transfer Map (For Stage 1 Ideation)

| Source Mechanism | Transferable Structural / Physical Principle | Target Domains & High-Leverage Applications |
| :--- | :--- | :--- |
| **`MOD-01` / `MOD-02` / `PAS-05`** | Thick-BOX CL-TWE, standing-wave RF electrodes, straight-section X-cut racetracks, or Si-heater DC decoupling | → **`source`** (drift-free high-speed intracavity EO-tunable lasers), **`nonlinear_quantum`** (high-efficiency EO & hybrid Kerr–EO combs) |
| **`PAS-02` / `PAS-05`** | Broadened-spiral + Euler bends, Z-folded 83-dB pump filters, inverse-designed mode-selective FP reflectors, BOE+500 °C PR anneal | → **`source`** (ultralow-loss compact external cavities), **`nonlinear_quantum`** (on-chip SPDC/SFWM pump rejection & compact dispersion cavities) |
| **`PAS-03` / `PAS-04`** | 45°-aligned X-cut TFLN / wafer-scale TFLT AWGs, 1.31-mW embedded Si-in-SiN TO switches, nW-hold MEMS, 1.4×10⁸-cycle Sb₂Se₃ | → **`compute_interconnect`** (non-volatile/low-power optical weight banks & WDM mux), **`detector_sensor`** (sub-pm wavemeters & 0.06° AWG-OPAs) |
| **`SRC-01` / `SRC-02` / `SRC-03`** | 4-m SiN coil stabilization, coupler-dispersion endless SIL, 10-nm BCB bonding, −6.7 dB QD feedback tolerance | → **`nonlinear_quantum`** (turnkey OFD & soliton pumps), **`detector_sensor`** (high-TBWP FMCW LiDAR), **`compute_interconnect`** (uncooled isolator-free CPO laser banks) |
| **`DET-01` / `DET-02` / `DET-03`** | Distributed SiN-coupled high-current Ge PDs, fan-shaped 61-port summing PDs, PSO-decorrelated filter banks, suspended 4.2-μm SOI | → **`compute_interconnect`** (WDM-free 61-port MVM summing & 280G CPO RX), **`nonlinear_quantum`** (high-power THz/mmWave photomixing) |
| **`NLQ-01` / `NLQ-02` / `NLQ-04`** | Chirped-Bragg high-dispersion FP cavities, straight PCR FP anisotropy bypass, PZT-OFD actuators, PSC rep-rate multiplication | → **`source`** (EDFA-free coherent WDM sources & fast piezo-chirped lasers), **`detector_sensor`** (1-MHz chaotic single-pixel 3D LiDAR & km-scale DPI) |
| **`CMP-02` / `CMP-04`** | DC-noise-aware SuperMesh topology search, continuous-wavelength ANN surrogates, hydroxide-catalysis cryogenic fiber bonding | → **`passive`** / **`modulator`** / **`nonlinear_quantum`** (process-tolerant inverse design & cryogenic/space-qualified quantum PIC packaging) |
