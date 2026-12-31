# Mechanism & Conflict Atlas — `nonlinear_quantum` (Microcombs, Frequency Conversion & Quantum PICs)

> Synthesized strictly from 39 verified `nonlinear_quantum` insights in `data/starter_seed.json.gz`. Every `[#id]` anchor maps directly to `insights.id`. Conflicts are preserved explicitly rather than averaged.

---

## `NLQ-01`: High-Efficiency Soliton Microcombs (Photonic Molecules, Aux Couplers, Laser-Cavity & Dispersive FP)

- **Core Physics & Design Lever**: Break the ~1% pump-to-comb conversion efficiency ceiling and single-resonator "impossible trinity" (`P_c · Δf_3dB² / f_r² ≤ 3.1 η² P_in` `[#82]`) of anomalous-dispersion dissipative Kerr solitons (DKS) via five levers: (i) **coupled photonic-molecule avoided-mode-crossing pump shift** (`[#125]`), (ii) **resonantly coupled auxiliary microresonator couplers** (`[#82]`), (iii) **laser-cavity-embedded solitons** harvesting both Drop and Through ports (`[#129]`), (iv) **highly dispersive chirped-Bragg Fabry-Perot cavities** (`D_2/2π = 90 MHz`, >100× ring dispersion `[#86]`), or (v) **ultra-high-Q narrow-core SiN** (`Q_0 > 1.5×10⁷` `[#127]`) and **thin normal-dispersion platicons** (`300-nm` SiN `[#131]`).
- **Valid Regime**: `55%` CW single-soliton efficiency at `5 mW` (`[#125]`), `72%` total laser-cavity efficiency (`42–46%` Drop + `25–30%` Through `[#129]`), `17.3%` O-band platicon on crack-free 300-nm SiN (`634.7 Hz` linewidth `[#131]`), `6.2 mW` bus-power EDFA-free 99-GHz soliton (`[#127]`), and EDFA-free `+1.5 to −3.7 dBm` per-line coherent `2 Tb/s` FP soliton links (`[#86]`).
- **Failure Modes & Hard Bottlenecks**:
  - Photonic-molecule (`[#125]`) and auxiliary-coupler (`[#82]`) cavities require coordinated multi-knob frequency/heater alignment and high-temperature 1200 °C annealing (`[#82]`);
  - Laser-cavity solitons (`[#129]`) rely on an external fiber EDFA loop (`8.4 dB` roundtrip loss) and exact integer cavity-length matching;
  - High-dispersion FP combs (`[#86]`) trade octave span for narrow high-power C-band channels (`5.2 dB` roll-off pushing edge BER to `3.98%` near the `4.0%` SD-FEC ceiling).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Single-Ring Anomalous DKS** (`[#127]` 6.2 mW bus power, Q<sub>0</sub>>15M, ~1% conv. eff., broad span) | **Photonic-Molecule DKS (`[#125]` 55% eff. @ 5 mW) vs. Laser-Cavity Soliton (`[#129]` 72% eff., Drop+Through) vs. Chirped-Bragg FP (`[#86]` +1.5 dBm/line, EDFA-free 2 Tb/s)** | Single anomalous rings cannot decouple pump detuning from soliton background (~1% ceiling); shifting only the pump resonance (`[#125]`) or recycling pump inside an active loop (`[#129]`) jumps efficiency >50×, while boosting `D_2` 100× in an FP (`[#86]`) concentrates power into 10 telecom lines at the explicit expense of octave span. |
| **Thick (>780 nm) Anomalous SiN** (`[#82]`, `[#127]` stress-release + 1200 °C anneal, octave-capable) | **Thin (300 nm) Normal-Dispersion Platicon SiN** (`[#131]` 17.3% eff., 200 GHz O-band, crack-free) | Thick anomalous SiN enables octave self-referencing but suffers tensile cracking and low conversion efficiency; thin normal-dispersion platicons run on standard crack-free 300-nm foundry SiN with 17.3% efficiency but narrower bandwidth. |

- **Cross-Domain Transfer Hooks**: `source` (EDFA-free 2 Tb/s WDM multi-wavelength transmitters `[#86]`, `[#127]`, `[#131]`); `passive` (chirped Bragg FP dispersion engineering `[#86]` and cyclic LPCVD SiN annealing `[#127]`).
- **Evidence Anchors**: `[#82]`, `[#86]`, `[#125]`, `[#127]`, `[#129]`, `[#131]`.

---

## `NLQ-02`: Turnkey Soliton Access, Thermal/SRS Control & Field-Robust Locking (SiN / TFLN / AlN / SiC)

- **Core Physics & Design Lever**: Eliminate fragile fast pump sweeps, thermal recoil, and Raman-Kerr competition via (i) **photorefractive self-starting** in Z-cut TFLN (`[#81]`, `[#223]`), (ii) **straight-waveguide adiabatic-PCR TFLN Fabry-Perot cavities** eliminating X-cut ring anisotropy/AMX/SRS (`[#132]`), (iii) **2-μm pumping** (`[#223]`) or dispersion geometry (`[#178]`, `[#219]`) to suppress crystalline SRS, (iv) **controlled Euler-bend `TE₀₀–TE₁₀` thermal balance** (`R_min = 25 μm` `[#126]`), (v) **dynamic oblique-to-TE polarization recycling** in SiC (`[#174]`), (vi) **PhCR mode-splitting MI shift** (`[#179]`) or high even-order normal-dispersion SIL (`[#34]`), (vii) **3-DOF multimodal locking** (`[#130]`), CNN+Transformer state classification (`[#180]`), and FSR-dependent soliton-crystal thermal immunity (`[#221]`).
- **Valid Regime**: `14/17 GHz` microwave-rate Z/X-cut TFLN FP solitons (`Q = 2.4M` `[#132]`), `4/5-octave` TFLN solitons (`[#178]`), `33 GHz` manual-tuned 300-nm SiN solitons (`[#126]`), `>48 h` vibration-proof (`±4 g`, `>10 °C`) 24.96-GHz SiN solitons (`[#130]`), `>450 nm` SiC solitons (`[#174]`), `130 THz` AlN-on-sapphire Kerr combs (`Q = 1.1M`, `25 mW` `[#219]`), `396 nm` silica microsphere BKR combs (`[#33]`), and `10–40 °C` 49-GHz soliton-crystal robustness (`[#221]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Euler `R_min` narrow window (`[#126]`)**: too small spoils Q via radiation loss, while `75 μm` suppresses `TE₀₀–TE₁₀` thermal stabilization;
  - **FSR-dependent AMX thermal behavior (`[#221]`)**: 49-GHz doped-silica rings resist AMX disruption across `10–40 °C` (~4.7× denser modes), whereas 231-GHz rings experience strong thermal AMX strength modulation;
  - **Dynamic polarization SiC (`[#174]`)** still yields low `0.32%` efficiency and `4 dB/facet` loss; AlN (`[#219]`) requires sapphire epitaxy; high-order normal-dispersion SIL (`[#34]`) and coupled-LLE PhCR (`[#179]`) are numerical/analytical;
  - **Unstabilized microcomb phase noise**: free-running combs show `−60 to −70 dBc/Hz` @ 10 kHz (inadequate for QAM without active locking `[#175]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **X-cut TFLN Ring Microresonator** (`[#132]` severe AMX & SRS block microwave-rate solitons) | **Straight X/Z-cut TFLN Adiabatic-PCR FP (`[#132]` Q=2.4M, 14–17 GHz solitons) vs. 2-μm Z-cut Ring (`[#223]` SRS suppressed)** | Circular X-cut rings rotate propagation across crystal axes creating strong AMX/SRS; straight FP cavities lock propagation to one axis (`[#132]`), while shifting Z-cut rings to 2 μm suppresses SRS gain while keeping photorefractive self-starting (`[#223]`). |
| **Static Oblique Thermal-Cooling Pump in SiC** (`[#174]` 0.51 mW comb, 172.3 nm 20-dB BW) | **Dynamic Oblique→TE Polarization Recycling** (`[#174]` 0.81 mW / +60%, 238.6 nm / +39%, >450 nm total) | Static cooling permanently traps pump power in the auxiliary TM mode; rotating polarization back to TE after soliton formation recycles cooling power into the comb. |
| **49-GHz Dense-Mode Soliton Crystal** (`[#221]` immune across 10–40 °C, >1 FSR thermal shift) | **231-GHz Sparse-Mode Microcomb** (`[#221]` strong thermal AMX strength change) | High mode density (`4.7×` denser in 49-GHz rings) spreads AMX coupling across neighboring resonances, preventing thermal collapse—do not extrapolate 49-GHz AMX robustness to >200-GHz rings. |
| **Passive/Turnkey Self-Starting** (`[#81]` PR TFLN; `[#177]` SOA-SiN loop 10⁻¹⁰ @ 1 s) | **Active 3-DOF Multimodal Locking + ML Recognition** (`[#130]` >48 h, ±4 g shock; `[#180]` 98.7% @ 6.51 ms) | Turnkey passive states simplify start-up (`[#81]`, `[#177]`), whereas field-deployable metrology under vibration and >10 °C swings demands simultaneous active locking of pump, cavity, and `f_rep` (`[#130]`). |

- **Cross-Domain Transfer Hooks**: `passive` (controlled Euler-bend modal coupling `[#126]`; adiabatic PCR straight cavities `[#132]`); `source` (set-and-forget SOA-SiN periodic comb lasers `[#177]`).
- **Evidence Anchors**: `[#33]`, `[#34]`, `[#81]`, `[#126]`, `[#130]`, `[#132]`, `[#174]`, `[#177]`, `[#178]`, `[#179]`, `[#180]`, `[#219]`, `[#221]`, `[#223]`.

---

## `NLQ-03`: Hybrid Kerr–EO Combs, Synthetic Frequency Crystals, Vortex Combs & Quantum Cluster States

- **Core Physics & Design Lever**: Expand microcombs beyond 1D classical frequency rulers via (i) **cascaded Kerr soliton + EO modulation** on TFLN filling wide Kerr spacing with stabilized microwave lines (`[#35]`), (ii) **multi-tone RF-modulated TFLN EO combs** forming 1D–4D tight-binding synthetic frequency crystals (`T(Δ) = 1 − (2πκ_e / N_t^d) D(Δ)` `[#217]`), (iii) **multi-frequency-pumped microresonators** deterministically generating programmable 1D/2D continuous-variable quantum cluster states (`[#38]`), (iv) **three-coupled-ring XPM-trapped multicolor solitons** (`[#83]`), (v) **angular-grating AlGaAsOI vortex microcombs** (`l = sgn(m)(|m|−N)` `[#176]`), and (vi) **exceptional-point non-Hermitian Kerr enhancement** (`[#37]`).
- **Valid Regime**: `2,589` coherent lines @ `29.308 GHz` spanning `75.9 THz / 588 nm` (`[#35]`), `60-qumode` programmable CV quantum cluster states (`[#38]`), `1D–4D` frequency crystals (`[#217]`), `0.5–1.5 THz` beat-frequency locked multicolor solitons (`[#83]`), and `l = −5 to +9` OAM vortex combs (`58.9%–88.9%` purity `[#176]`).
- **Failure Modes & Hard Bottlenecks**:
  - High-dimensional EO frequency crystals (`[#217]`) produce strongly under-coupled eigenstates (`κ_e / N_t^d` weak peaks) and require four phase-locked external RF synthesizers;
  - Three-coupled-ring multicolor solitons (`[#83]`) require tight simultaneous pump/signal/idler detuning matching (`δ_ωs + δ_ωi − 2δ_ωp = const`);
  - Vortex combs (`[#176]`) drop to `58.9%` purity on some orders and require external SLMs for GDD pulse shaping; EP loss-enhanced Kerr (`[#37]`) is theoretical with unquantified EP quantum noise.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Pure Kerr Soliton Microcomb** (broad >500 nm span, impractically wide >100–335 GHz spacing `[#178]`) | **Pure EO Comb** (tunable GHz spacing, narrow span) vs. **Cascaded Kerr–EO TFLN Comb** (`[#35]` 2,589 lines @ 29.3 GHz over 588 nm) | Cascading Kerr and EO on monolithic TFLN resolves the spacing-vs-span conflict at the cost of dual dispersion + RF-electrode co-engineering and per-line power dilution across 2,589 lines. |
| **Hermitian High-Q Microcavity** (optical loss monotonically suppresses Kerr comb efficiency) | **Non-Hermitian Exceptional-Point Cavity-QED** (`[#37]` loss-induced Kerr enhancement) | Operating across an EP reverses monotonic loss scaling theoretically, but incurs acute parameter sensitivity and added quantum noise not yet verified experimentally on chip. |

- **Cross-Domain Transfer Hooks**: `modulator` (high-speed resonant TFLN EO comb electrodes `[#35]`, `[#217]`); `compute_interconnect` (60-qumode measurement-based photonic quantum computing `[#38]` and OAM-multiplexed interconnects `[#176]`).
- **Evidence Anchors**: `[#35]`, `[#37]`, `[#38]`, `[#83]`, `[#176]`, `[#217]`.

---

## `NLQ-04`: Microcomb-Driven Microwave/THz Photonics, Optical Frequency Division (OFD) & RF Channelizers

- **Core Physics & Design Lever**: Translate optical microcomb coherence into ultra-low-phase-noise microwave/THz carriers and broadband RF filters via (i) **monolithic PZT-actuated SiN soliton OFD** locked to a 4-m SiN coil (`[#225]`), (ii) **maser-locked microtoroid soliton photomixing** on a WR-3 UTC-PD (`[#224]`), (iii) **perfect soliton crystal (PSC) repetition-rate multiplication** preserving single-soliton fs jitter (`[#220]`), (iv) **microcomb RF channelizers & transversal Fano/TTD filters** (`[#80]`, `[#84]`, `[#85]`, `[#128]`), (v) **automated RAMZI interleavers** (`[#36]`), and (vi) **OIL dual-carrier W-band THz receivers** (`[#175]`).
- **Valid Regime**: `109.5 GHz` PZT-OFD carrier at **`−114 dBc/Hz` @ 10 kHz** (`−135 dBc/Hz` scaled to 10 GHz `[#225]`), `331 GHz` CW THz (`−10 dBm`, `−118 dBc/Hz` floor, `2×10⁻¹³` @ 1 s `[#224]`), `3.52 fs` jitter at `66 GHz` (`3-FSR PSC` `[#220]`), `92-ch` RF channelizer (`121.4 MHz` res `[#84]`), and `81-tap` tunable Fano filter (`[#85]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Free-running vs. locked phase noise (`[#175]` vs. `[#225]`)**: free-running microcombs show `−60 to −70 dBc/Hz` @ 10 kHz (adequate for OOK wireless `[#175]`, unusable for QPSK/QAM), whereas PZT-OFD (`[#225]`) reaches `−114 dBc/Hz` but is currently PID-electronics limited and still uses external EDFAs/SSB-SC/MUTC-PD with up to `33 V` PZT drive;
  - **Normal-dispersion comb ripple (`[#128]`)**: `~28 dB` spectral ripple forces two benchtop WaveShapers + EDFAs whose signal-ASE beat noise caps RF SNR to `10–30 dB`;
  - **Transversal filter truncation (`[#85]`)** and **channelizer FSR-step mismatch (`[#84]`)**: 81-tap truncation degrades stopband rejection near Nyquist (`~15 GHz`), and `87.5 vs. 121.4 MHz` mismatch trims channelizer IBW from `11.17` to `8.08 GHz`.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Passive Kerr/Injection-Locked OFD** (stringent laser-comb frequency alignment required) | **Monolithic PZT-Actuated SiN Soliton OFD** (`[#225]` 109.5 GHz, −114 dBc/Hz @ 10 kHz, 10s-MHz PZT BW) | Active stress-optic PZT actuation eliminates passive-OFD frequency alignment and locks both 0th and Nth lines simultaneously, trading simple passive circuitry for 0–33 V PZT drive and PID loop electronics. |
| **Shrinking Cavity Radius for mm-Wave FSR** (`[#220]` degraded timing jitter) | **2-FSR / 3-FSR Perfect Soliton Crystal in Large Silica Cavity** (`[#220]` 3.62 fs @ 44 GHz, 3.52 fs @ 66 GHz) | Keeping a larger ultrahigh-Q cavity and multiplying rep rate via evenly spaced multi-soliton PSCs preserves single-soliton fs jitter, contingent on deterministic PSC excitation. |
| **High-Efficiency (>30%) Normal-Dispersion TTD Comb** (`[#128]` 28 dB ripple, 231 GHz FSR, 10–30 dB RF SNR) | **49-GHz Doped-Silica Soliton Crystal** (`[#84]` 92 flattened lines; `[#85]` 81 taps, 66-h stability, 32.1 dBm pump) | Normal-dispersion combs boost raw efficiency (`>30%`) but introduce huge 28-dB ripple that demands lossy two-stage spectral shaping; 49-GHz soliton crystals provide dense flattened taps at higher pump power (`32.1 dBm`). |

- **Cross-Domain Transfer Hooks**: `source` (4-m SiN coil reference cavities `[#95]`, `[#225]`); `detector_sensor` (high-power UTC-PD/MUTC-PD photomixing `[#224]`, `[#225]`; RF spectrum channelizers `[#80]`, `[#84]`); `passive` (automated RAMZI comb interleavers `[#36]`).
- **Evidence Anchors**: `[#36]`, `[#80]`, `[#84]`, `[#85]`, `[#128]`, `[#175]`, `[#220]`, `[#224]`, `[#225]`.

---

## `NLQ-05`: Chaotic & Soliton Microcombs for Ranging, Single-Pixel 3D LiDAR, Bayesian AI & Chaos Crypto

- **Core Physics & Design Lever**: Repurpose both coherent soliton comb grids and broadband chaotic Kerr microcomb states for high-throughput sensing, uncertainty-aware AI, and physical-layer encryption: (i) **49-GHz soliton DPI + dual-frequency rangefinder** (`[#173]`), (ii) **time-stretched chaotic-microcomb single-pixel 3D LiDAR** with acousto-optic rate matching (`[#222]`), (iii) **chaotic Kerr comb physical entropy** for hybrid Bayesian CNN OOD detection (`[#32]`), and (iv) **single-wavelength-driven twin-MRR cascaded-FWM chaos synchronization** (`[#218]`).
- **Valid Regime**: `27 nm` ranging ADEV over `1,179 m` at `35 kHz` (`[#173]`), `1 MHz` true single-pixel 3D PAR across 5 channels (`6 mm` accuracy, `432.9 fps`, immune to echo overlap `[#222]`), `+23%` OOD detection gain (`[#32]`), and `>80` synchronized chaotic channels with `<0.1` drive-response correlation (`[#218]`).
- **Failure Modes & Hard Bottlenecks**:
  - Outdoor soliton DPI (`[#173]`) requires `~400 mW` comb pump + `~400 mW` auxiliary laser, survives `>2 h` outdoors, neglects air refractive-index turbulence, and is readout-bottlenecked at `35 kHz` by the 256-pixel InGaAs camera;
  - Time-stretched chaotic LiDAR (`[#222]`) still relies on fiber dispersion and an acousto-optic scanner rather than a single monolithic chip;
  - Twin-MRR chaos synchronization (`[#218]`) is purely numerical without experimental cavity-mismatch tolerance verification.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Coherent Soliton DPI Ranging** (`[#173]` 27 nm precision @ 1.18 km, 256-pixel InGaAs array, 35 kHz) | **Chaotic Microcomb Time-Stretched Single-Pixel 3D LiDAR** (`[#222]` 6 mm accuracy, 1 MHz PAR, single PD, anti-interference) | Coherent soliton interferometry achieves nanometer precision over km ranges (`[#173]`) at high pump power (`800 mW` total) and camera-limited speed; chaotic RMCW trades nm precision for `1 MHz` single-pixel 3D imaging and multi-user echo-overlap immunity (`[#222]`). |
| **Multi-Mode Semiconductor Laser Chaos Crypto** (limited channels, high drive-response leakage) | **Cascaded-FWM MRR Chaos Synchronization** (`[#218]` >80 channels, <0.1 drive-response correlation, single-λ pump) | Parametric FWM transfers chaos across >80 orthogonal comb lines while hiding key dynamics from the single driving channel, though experimental sensitivity to twin-MRR fabrication mismatch remains unvalidated. |

- **Cross-Domain Transfer Hooks**: `detector_sensor` (single-pixel LiDAR & multi-user interference immunity `[#222]`); `compute_interconnect` (native optical entropy for Bayesian uncertainty-aware PNNs `[#32]`).
- **Evidence Anchors**: `[#32]`, `[#173]`, `[#218]`, `[#222]`.
