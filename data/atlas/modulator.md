# Mechanism & Conflict Atlas — `modulator` (Integrated Optical Modulators)

> Synthesized strictly from 38 verified `modulator` insights in `data/starter_seed.json.gz`. Every `[#id]` anchor maps directly to `insights.id`. Conflicts are preserved explicitly rather than averaged.

---

## `MOD-01`: Velocity- & Impedance-Matched Traveling-Wave Pockels Modulators (TFLN / TFLT / BTO / Etchless Hybrid)

- **Core Physics & Design Lever**: Match microwave phase index `n_RF` to optical group index `n_g` and maintain `50 Ω` characteristic impedance across a non-resonant Pockels Mach-Zehnder interferometer using periodic capacitively loaded traveling-wave electrodes (CL-TWE), thick buried oxide buffers, or etchless SiN-on-LNOI loading strips, while controlling RF skin-effect attenuation (`α_e ∝ √f`) and photorefractive DC bias drift.
- **Valid Regime**: Broadband baseband IM/DD and coherent modulation from near-IR (`784 nm` `[#103]`) to C-band (`1550 nm` `[#8]`, `[#10]`, `[#150]`, `[#151]`, `[#154]`); delivers `V_πL ≈ 0.7–3.4 V·cm`, `30–110+ GHz` EO bandwidth, and `0.35–1.8 dB` on-chip loss (etched C-band). Exact small-signal law (`[#102]`): under velocity-matched skin-effect RF loss, 3-dB EOE bandwidth occurs at `α_e(2πf_3dB)·L = 0.738` (the **−6.4 dB** electrical transfer point), and coherent MTP biasing doubles maximum length (`L_max = 2/α`) over IM.
- **Failure Modes & Hard Bottlenecks**:
  - Photorefractive charge accumulation causes ~5 dB DC bias drift over 46 h in cladded TFLN (`[#151]`) unless decoupled to a silicon thermal phase shifter (`[#150]`) or migrated to annealed TFLT (`[#151]`);
  - Etchless SiN-loaded TFLN trades optical confinement Γ<sub>LN</sub> and bend radius (`[#103]`, `[#154]`): at 784 nm, on-chip insertion loss reaches `~12 dB` (`20 dB` fiber-to-fiber `[#103]`);
  - High-Pockels epitaxial BTO (`>358 pm/V` `[#8]`) currently relies on non-CMOS LSAT oxide substrates rather than direct Si wafers;
  - Direct-write bulk RTP crystal MZIs (`[#157]`) achieve `0.53 dB/facet` coupling only at bulky `30-mm` length and `22 V` drive.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Etched TFLN + Thick-BOX CL-TWE** (`[#10]` 1.25 V·cm, 1.3 dB roll-off @ 67 GHz, no Si undercut) | **Etchless SiN-Loaded LNOI** (`[#154]` 2.24 V·cm, ~30 GHz @ 1550 nm; `[#103]` 1.0 V / 100 GHz @ 784 nm, ~12 dB on-chip IL) | Skipping LN dry etching eliminates sloped-sidewall redeposition, but shares modal energy with electro-optically inactive SiN—reducing bandwidth/efficiency at 1550 nm (`[#154]`) or causing high propagation/coupling loss and poor bend confinement at 784 nm (`[#103]`). |
| **TFLN with Direct DC Bias** (`[#151]` ~5 dB drift over 46 h at 12.1 dBm) | **TFLT Replacement (`[#151]` <1 dB/46 h, 3.4 V·cm, 0.35 dB IL) vs. BCB Si-Heater Decoupled TFLN (`[#150]` drift-free, >70 GHz, 3 V)** | TFLT suppresses photorefraction natively (3.93 eV bandgap, 520 °C O₂ anneal) suitable for cryogenic/heater-free operation at slightly higher `V_πL` (3.4 V·cm); Si-heater decoupling (`[#150]`) keeps TFLN efficiency at the cost of heterogeneous BCB bonding and steady heater power. |
| **Epitaxial BTO-on-LSAT** (`[#8]` r > 358 pm/V, 0.7 V·cm, 28 GHz 6-dB BW, T<sub>c</sub>=200 °C) | **TFLN CL-TWE** (`[#10]` 1.25 V·cm, >67 GHz 3-dB BW on Si handle) | BTO offers >10× higher Pockels coefficient for compact `V_πL`, but high microwave permittivity and non-Si LSAT substrates currently cap EO bandwidth and CMOS wafer scalability relative to TFLN-on-Si. |
| **Intensity-Modulated (IM) TW-MZM** (`[#102]` L<sub>max</sub> = 1/α) | **Coherent Minimum-Transmission-Point (MTP) TW-MZM** (`[#102]` L<sub>max</sub> = 2/α, 2× length) | Coherent MTP modulation tolerates twice the electrode length at equal 3-dB EOE bandwidth; IM length limits should not be applied blindly to coherent I/Q designs. |

- **Cross-Domain Transfer Hooks**: `source` (co-packaged isolator-free ECL + TFLN MZM `[#149]` and PWB-linked transmitters `[#189]`); `passive` (Pockels polarization controllers `[#64]`); `nonlinear_quantum` (integrated EO frequency combs and synthetic dimensions `[#217]`).
- **Evidence Anchors**: `[#8]`, `[#10]`, `[#102]`, `[#103]`, `[#150]`, `[#151]`, `[#154]`, `[#157]`.

---

## `MOD-02`: Resonant, Standing-Wave, Coupling-Modulated & Linearized Compact EO Modulators

- **Core Physics & Design Lever**: Break the cm-scale length of traveling-wave modulators by concentrating optical/RF interaction via (i) pure **coupling modulation** decoupling EO bandwidth from cavity photon lifetime (`[#55]`), (ii) high-Q **standing-wave RF electrodes** (`[#7]`), (iii) mode-converting **2×2 Fabry-Perot cavities** separating incident/reflected beams on chip (`[#195]`), (iv) **slow-light apodized Bragg gratings** (`[#153]`), (v) **ring-assisted Taylor IMD3 linearization** (`[#152]`), or (vi) **non-Hermitian near-metal low-loss pathways** (`[#6]`).
- **Valid Regime**: Sub-mm to 2-mm footprints (`2,120 μm²` `[#195]`, `200 μm` `[#153]`, `1 mm` `[#7]`), ultra-low `V_πL` (`0.35–1.0 V·cm` `[#6]`, `[#7]`, `[#55]`), driverless 240 Gb/s PAM-4 (`[#55]`), or ultra-high analog linearity (`120.04 dB·Hz⁴/⁵` SFDR `[#152]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Narrowband RF or optical windows**: standing-wave electrodes (`[#7]`) suit narrowband/resonant RF (EO combs, microwave photonics), not baseband NRZ/PAM4; ring-linearized MZIs (`[#152]`) require tight `κ ≈ 0.96` vs. `τ = 0.988` matching at a single wavelength;
  - Unbalanced MZI coupling-modulated rings (`[#55]`) restrict under-coupled operation to a few nm and require Si substrate undercut + 25 °C stabilization;
  - Non-Hermitian near-metal pathways (`[#6]`) still incur `0.01 dB/μm = 10 dB/mm` local loss, capping total active length to sub-mm scales.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Pure Coupling-Modulated TFLN Ring** (`[#55]` Q<sub>i</sub>=7.7×10⁵, 0.35 V·cm, flat 67 GHz, 0.15 dB IL, 240 Gb/s PAM4) | **1-mm Standing-Wave Electrode TFLN** (`[#7]` 0.5 V·cm push-pull, 20× area cut) | Coupling modulation breaks the optical photon-lifetime bandwidth limit for broadband baseband PAM-4 (at the cost of Si undercut and narrow optical window); standing-wave RF resonators eliminate velocity-matching overhead but inherently restrict electrical operation to narrowband resonant RF frequencies. |
| **Non-Hermitian Near-Metal Modulator** (`[#6]` 0.92 V·cm, 19.5 GHz, 0.01 dB/μm local loss) | **2×2 Mode-Converted TFLN Fabry-Perot** (`[#195]` 2,120 μm², 0.9 dB excess loss, 21 dB ER, 80 Gbps PAM4) | Near-metal non-Hermitian optics enables dense electrode proximity only over ultra-short lengths (`0.5–1 mm` = `5–10 dB` loss); asymmetric TE₀–TE₁ grating FP cavities preserve `<1 dB` loss in `2,120 μm²` but inherit narrowband resonant wavelength sensitivity. |
| **Standard TFLN MZM** (sinusoidal IMD3 distortion) | **Ring-Loaded Linearized TFLN MZI** (`[#152]` SFDR 120.04 dB·Hz⁴/⁵, +20 dB gain) | Super-linear ring phase cancels MZI cubic distortion only within the narrowband ring linewidth (tested 1–5 GHz) and breaks if coupling `κ` drifts from `τ`. |

- **Cross-Domain Transfer Hooks**: `source` (standing-wave RF electrodes for resonant laser locking or EO comb lines `[#7]`; TE₀–TE₁ mode-separating reflectors `[#195]`); `compute_interconnect` (200-μm bit-sliced 6-bit optical DACs `[#153]`).
- **Evidence Anchors**: `[#6]`, `[#7]`, `[#55]`, `[#152]`, `[#153]`, `[#195]`.

---

## `MOD-03`: Carrier-Depletion & Plasma-Absorption All-Silicon Microring Modulators (>100 GHz & Sub-fJ/bit)

- **Core Physics & Design Lever**: Push CMOS foundry SOI MRMs past 100 GHz and 200–400 Gb/s/lane via five synergistic levers: (i) L-shaped PN junctions and inductive electrode peaking (`[#57]`, `[#201]`), (ii) widened low-series-resistance arcs (`61%` of circumference `[#198]`) or `3-μm` Bezier-bent ultra-compact rings (`[#61]`), (iii) resonance-detuning optical peaking (`[#57]`, `[#59]`), (iv) MOSCAP synergistic free-carrier plasma absorption sweeping the ring from over-coupled to critical coupling (`[#200]`), and (v) system-level linearization/control via 1-tap-FDE DMT (`[#196]`), CMOS dual-path pre-distortion (`[#194]`), or analytical-BER thermal locking (`[#60]`).
- **Valid Regime**: 300-mm CMOS O-band (`1310 nm` `[#56]`, `[#57]`, `[#194]`, `[#201]`) and C-band (`1550 nm` `[#54]`, `[#56]`, `[#59]`, `[#196]`, `[#198]`, `[#200]`); achieves `V_πL = 0.42–0.825 V·cm`, `50–110+ GHz` EO bandwidth, `0.2–8.9 fJ/bit` dynamic energy, `5.9 Tbps/mm²` density (`[#56]`), and `128–400 Gbps/lane`.
- **Failure Modes & Hard Bottlenecks**:
  - **Optical power handling ceiling (`[#197]`)**: mW-level CW input into C-band silicon MRMs triggers resonant buildup, TPA/FCA, and thermo-optic bistability that collapse eye quality above an optimal launch power;
  - **ER vs. IL & peaking trade-off**: pushing bandwidth via heavy detuning drops dynamic ER (`9.8 → 4.8 dB` `[#54]`) or requires `-6 dB` insertion loss (`[#201]`);
  - **MOSCAP baseline loss (`[#200]`)**: bent MOSCAP waveguide loss (`45–95 dB/cm`) limits loaded Q to `3,450–4,600` and imposes `3.3 dB` on-state IL;
  - **Chromatic dispersion at >200 Gb/s**: single-carrier PAM-4 collapses from `260` to `200 Gb/s` over 5 km SSMF even with nonlinear DSP (`[#196]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Depletion L-PN / Widened-Arc / Bezier MRM** (`[#57]` 0.42 V·cm; `[#198]` 36.9 Ω, spread 3.58→1.07 nm; `[#61]` 0.2 fJ/bit, 4.2 THz FSR) | **Accumulation/Inversion Silicon MOSCAP MRM** (`[#200]` 20 dB absorption-only / 27 dB combined ER @ 3.5 V, >=50 GHz) | Depletion PN rings achieve sub-fJ/bit energy and low baseline loss (`0.4 dB` `[#61]`) but weak absorption modulation; MOSCAP rings reuse dense accumulated carriers for simultaneous refraction + absorption coupling-detuning (huge 27 dB ER) at the cost of `45–95 dB/cm` bent loss, `3.3 dB` IL, and tight `210–250 nm` gap control. |
| **Single-Carrier PAM-4 over 5 km SSMF** (`[#196]` drops 260 → 200 Gb/s even w/ nonlinear EQ) | **1-Tap-FDE DMT on >110-GHz MRM** (`[#196]` 262.5 Gb/s direct drive @ 0.8 Vpp; 225 Gb/s over 5 km w/ linear EQ) | Chromatic dispersion power fading severely penalizes broadband single-carrier PAM-4 over multi-km C-band links; DMT maintains low-DSP reach at the expense of higher PAPR sensitivity. |
| **Conventional Power-Monitor MRM Locking** (poor PAM4 BER tracking) | **Analytical-BER + DATS Thermal Lock (`[#60]` 71.4 nm/s, 4 pm across 40 °C) & CMOS Dual-Path Pre-Distortion (`[#194]` TDECQ < 0.7 dB)** | Static/dynamic Lorentzian nonlinearity shifts the true minimum-BER detuning away from fixed optical power setpoints, making BER-aware locking or dual-path pre-distortion mandatory for multi-level PAM4. |

- **Cross-Domain Transfer Hooks**: `compute_interconnect` (5.9 Tbps/mm² DWDM CPO transmitters `[#56]`, `[#61]`); `detector_sensor` (widened low-sensitivity arcs `[#198]` and Bezier ultra-small rings `[#61]` for fabrication-tolerant filter banks); `passive` (die-to-die resonance spread compression `3.58 → 1.07 nm` `[#198]`).
- **Evidence Anchors**: `[#54]`, `[#56]`, `[#57]`, `[#59]`, `[#60]`, `[#61]`, `[#194]`, `[#196]`, `[#197]`, `[#198]`, `[#200]`, `[#201]`.

---

## `MOD-04`: Foundry Silicon Traveling-Wave MZMs (Substrate Undercut, 2-μm Band & Space Radiation)

- **Core Physics & Design Lever**: Achieve broadband, thermally robust modulation on standard CMOS SOI wafers via traveling-wave PN depletion MZMs—leveraging standard foundry PDK optimization (`[#107]`), local silicon handle undercut for RF attenuation/velocity matching (`[#58]`), 2-μm band scaling (`[#156]`), and interstitial hydrogen-loading pretreatment for proton radiation hardening (`[#155]`).
- **Valid Regime**: Unamplified short-reach 100–500 m O/C-band links (`241–301 Gb/s` with simple 13-tap FFE `[#107]`), 2-μm band links (`80 Gb/s` PAM-4, `1.6 V·cm` `[#156]`), and spaceborne links up to `3.16 kGy` proton dose (`[#155]`).
- **Failure Modes & Hard Bottlenecks**:
  - Local silicon substrate undercut (`[#58]`) adds post-process mechanical fragility and required `-8 V` reverse bias;
  - **Hard radiation saturation ceiling (`[#155]`)**: hydrogen passivation boosts efficiency retention by `+40%` up to `3.16 kGy`, but **saturates completely beyond `7.9 kGy`** and cannot prevent severe failure toward `15.8 kGy`.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Standard Foundry imec PDK TWMZM** (`[#107]` 291 Gb/s PAM4 / 301 Gb/s PAM6 @ 100 m w/ 13-tap FFE, unamplified) | **Local Si-Substrate-Removed TWMZM** (`[#58]` >50 GHz @ −8 V, 112–128 Gb/s over 1–10 km) | Substrate undercut maximizes raw analog RF bandwidth without DSP (`[#58]`), whereas modern foundry PDK TWMZMs combined with light 13-tap linear FFE reach 300 Gb/s/lane over 100 m without sacrificing wafer robustness (`[#107]`). |
| **Hydrogen-Loaded SiPh MZM (≤ 3.16 kGy)** (`[#155]` +40% retention vs. untreated) | **High-Dose Proton Irradiation (> 7.9 kGy)** (`[#155]` saturation & severe degradation) | Interstitial H₂ passivates oxide/interface traps only until finite trap-passivation capacity saturates above `7.9 kGy`—do not extrapolate low-dose rad-hard retention to >10 kGy missions. |

- **Cross-Domain Transfer Hooks**: `compute_interconnect` (200G/300G-per-lane IEEE 802.3dj CPO links `[#107]`); `source` (2-μm silicon PIC ecosystem `[#156]`).
- **Evidence Anchors**: `[#58]`, `[#107]`, `[#155]`, `[#156]`.

---

## `MOD-05`: Hybrid Organic/FN-LC, Plasmonic/ITO, Piezo-Acousto-Optic & Wurtzite Modulators

- **Core Physics & Design Lever**: Augment passive CMOS SOI waveguides with strong non-silicon electro-optic, free-carrier, or piezo-acoustic materials: (i) organic-filled slot waveguides with gate-accumulated slabs (`[#105]`) or high-k BTO capacitive RF slotlines (`[#104]`), (ii) poling-free ferroelectric nematic liquid crystal (FN-LC) on non-slotted semi-ridge MRMs (`[#199]`), (iii) sub-ENZ hybrid plasmonic ITO (`[#101]`) or solution-processed `In₂O₃/Al₂O₃/Si` MOS rings (`[#9]`), (iv) sputtered `AlScN` Pockels rings (`[#11]`), or (v) nonsuspended multi-pass SAW (`[#106]`) and 9-GHz thickness-mode XBAR (`[#108]`) acousto-optic MZMs.
- **Valid Regime**: Sub-mm phase shifters (`280 μm–1 mm` `[#104]`, `[#105]`, `80 μm` XBAR `[#108]`), ultra-low `V_πL` (`0.041–0.13 V·cm` SOH `[#104]`, `[#105]`; `0.0095 V·cm` ITO `[#101]`; `0.10 V·cm` 9-pass SAW `[#106]`), `76–110 GHz` CC-SOH (`[#104]`), and poling-free DC-to-GHz FN-LC (`[#199]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Slot roughness & metal RF loss**: SOH slot sidewall roughness dominates `2.5 dB/mm` optical loss (`[#105]`), manual OEO dispensing causes `±0.5 dB` spread (`[#105]`), and thin 150-nm Au slotlines dominate `4.5 dB/mm` RF loss in CC-SOH (`[#104]`);
  - **Reliability & aging**: EO polymers require high-voltage poling and thermal stabilization; FN-LC (`[#199]`) lacks `85 °C / 85% RH` damp-heat aging qualification and requires PDMS masking during PWB;
  - **ITO RC & insertion loss ceiling**: sub-ENZ ITO (`[#101]`) still incurs `6.7 dB` total IL (`1.6 dB/μm`), `26 V` drive, and `1.1 GHz` RC limit (`213 fF × 680 Ω`);
  - **Narrowband acoustic resonance**: XBAR (`[#108]`) is locked to its thickness A1 frequency (`9.0 GHz`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Short Gate-Enhanced SOH Slot** (`[#105]` 280 μm, 0.41 V·mm, 0.7 dB phase-shifter IL, 200 Gb/s PAM4) | **Capacitive-Coupled High-k BTO CC-SOH** (`[#104]` 1 mm, 1.3 V·mm, 76 GHz 3-dB / 110 GHz 6-dB) | Resistive slab coupling requires a substrate gate (+0.8 dB chip loss) and hits RC ceilings at long lengths (`[#105]`); high-k BTO slotlines bypass resistive slab RC (`[#104]`) but shift the bottleneck to ohmic RF loss (`4.5 dB/mm`) unless Au thickness is raised from `150 nm` to `~1 μm`. |
| **Slotted EO-Polymer SOH MRM** (requires poling, high slot loss, aging) | **Non-Slotted Semi-Ridge FN-LC MRM** (`[#199]` R=40 μm, poling-free DC-to-GHz, foundry SOI) | Eliminating narrow slots and poling greatly improves foundry manufacturability and DC detuning, but trades ultra-high 100-GHz speed for DC-to-GHz regime and unverified damp-heat aging. |
| **Multi-Pass Nonsuspended SAW AlScN–SOI** (`[#106]` 0.10 V·cm across 9 segments, no AlScN optical loss) | **9-GHz XBAR Acousto-Optic MZM** (`[#108]` 1.37 V·cm over 80 μm, coarse 3-μm electrodes) | Lateral SAW scaling to X-band forces sub-micron IDTs; thickness-mode XBAR (`[#108]`) reaches 9 GHz with 3-μm lithography over 80 μm at the cost of narrowband A1 acoustic resonance and crossing-electrode loss. |

- **Cross-Domain Transfer Hooks**: `passive` (poling-free FN-LC low-power DC weight-bank phase trimming `[#199]`; nonsuspended AlScN acoustic routing `[#106]`); `compute_interconnect` (sub-mm optical weight banks and microwave-photonic X-band mixers `[#108]`).
- **Evidence Anchors**: `[#9]`, `[#11]`, `[#101]`, `[#104]`, `[#105]`, `[#106]`, `[#108]`, `[#199]`.
