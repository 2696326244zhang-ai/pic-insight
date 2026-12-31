# Mechanism & Conflict Atlas — `compute_interconnect` (Photonic Computing, CPO & Interconnects)

> Synthesized strictly from 36 verified `compute_interconnect` insights in `data/starter_seed.json.gz`. Every `[#id]` anchor maps directly to `insights.id`. Conflicts are preserved explicitly rather than averaged.

---

## `CMP-01`: Non-Volatile PCM/Ferroelectric, Multi-Dimensional & 2D+3D High-Density Photonic Tensor Cores

- **Core Physics & Design Lever**: Overcome the planar footprint, static-weight power, and laser-count scaling limits of conventional 2D MZI/MRR photonic neural networks via four levers: (i) **non-volatile weights & activations** using segmented `Sb₂Se₃` PCNCs (`[#43]`), low-loss `Ge₃Sb₂Te₁₅` (`[#44]`), or `FE-MRR + IGZO` analog Softplus (`[#39]`); (ii) **higher-dimensional multiplexing** adding RF modulation (`100×` parallelism `[#92]`), polarization-controlled MZI cores (`−75.4%` cores `[#42]`), low-rank MDM (`−25%` parts `[#41]`), monolithic WDM-TDM MRR mux (`[#184]`), or `k² → k` dual-layer carrier reduction (`[#233]`); (iii) **quantized high-speed TFLN EO engines** (`1.6 TeraOPS` `[#40]`); and (iv) **2D+3D vertical scaling** via two-photon-printed 3D diffractive layers (`2.5×10⁵ neurons/mm²` `[#231]`), 3D fractal-tree polymer interconnects (`[#133]`), or Fourier-lens optical dimensionality reduction (`2–6%` input pixels `[#136]`).
- **Valid Regime**: `1.6 TeraOPS` quantized TFLN (`>95%` compression `[#40]`), `2.5×10⁵ neurons/mm²` HIONN (`[#231]`), `32` discrete 5-bit `Sb₂Se₃` states (`98.78%` MNIST `[#43]`), `100` parallel RF+WDM+space ECG streams (`[#92]`), and `k² → k` WDM carrier reduction (`9 → 3` wavelengths `[#233]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Expressivity vs. hardware compression**: rank-1 MDM (`[#41]`) and fixed-rotator polarization MZI cores (`[#42]`) restrict full arbitrary unitary coverage and introduce TM loss sensitivity (`0.2–0.8 dB/core`);
  - **Static 3D layers & serial writing**: two-photon-printed 3D diffractive layers (`[#231]`) and fractal-tree polymer waveguides (`[#133]`) are serial (non-CMOS wafer-scale), non-reconfigurable after printing, and suffer stray-light crosstalk / non-uniform branch losses (`[#133]`);
  - **Simulation-only gaps**: `FE-MRR + IGZO` (`[#39]`), `k² → k` SiN/SU-8 tensor core (`[#233]`), and Fourier-lens ONN (`[#136]`) lack full experimental end-to-end hardware validation.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Conventional GST225 PCM** (`[#44]` high extinction k, severe IL, 84.5% FMNIST) | **Compositional Low-Loss GST3215 (`[#44]` 87.7% FMNIST) vs. Segmented Sb₂Se₃ PCNC (`[#43]` 5-bit / 32 states, 98.78% MNIST)** | Replacing GST225 with low-loss chalcogenides cuts insertion loss and unlocks multi-bit non-volatile weights, but endurance, switching speed, and experimental thermal crosstalk remain platform-limited (see `PAS-04` `[#63]`). |
| **Full k²-Wavelength WDM Tensor Core** (`[#233]` 9 lasers for 3×3 kernel) | **1-Wavelength Collapse (severe crosstalk) vs. Dual-Layer k-Wavelength Reuse (`[#233]` 3 wavelengths matching 9-λ accuracy)** | Intermediate `k`-wavelength vertical coupling avoids both quadratic laser scaling and single-wavelength kernel crosstalk, subject to SiN/SU-8 fabrication and thermal stability verification. |
| **Planar 2D PIC ONN** (reconfigurable, poor area/crossing scaling) | **Monolithic 2D+3D Two-Photon HIONN (`[#231]` 2.5×10⁵ neurons/mm²) & 3D Fractal Interconnect (`[#133]` zero crossings)** | Vertical 3D two-photon integration breaks planar footprint and crossing walls, but shifts reconfigurability exclusively back to the underlying 2D PIC and sacrifices CMOS wafer-scale throughput. |

- **Cross-Domain Transfer Hooks**: `passive` (high-endurance `Sb₂Se₃` ITO microheaters `[#63]`, low-loss crossings `[#208]`); `modulator` (quantized TFLN EO engines `[#40]` and 200-μm 6-bit optical DACs `[#153]`).
- **Evidence Anchors**: `[#39]`, `[#40]`, `[#41]`, `[#42]`, `[#43]`, `[#44]`, `[#92]`, `[#133]`, `[#136]`, `[#184]`, `[#231]`, `[#233]`.

---

## `CMP-02`: In-Situ Training, Hardware-Robust Topology Search & Neural Surrogate Inverse Design

- **Core Physics & Design Lever**: Close the simulation-to-hardware accuracy gap and accelerate multi-layer PIC/CPO optimization via (i) **O(1)-pass adjoint optical backpropagation** (`[#87]`), (ii) **forward-only Direct Feedback Alignment (DFA)** on SOI MRR weight banks (`[#182]`), (iii) **OEO net-gain partially coherent deep ONNs (PDONN)** enabling 4-layer cascaded in-situ training (`[#45]`), (iv) **gradient-free neuroevolution (GA/PSO)** (`[#232]`), (v) **robustness-aware SuperMesh topology search** injecting Gaussian DC splitting-ratio noise + SAM (`[#90]`), and (vi) **continuous-wavelength-input ANNs** (`[#229]`) and **Bayesian UQ + RL surrogates (SCOPE)** (`[#185]`).
- **Valid Regime**: `20 TOPS` / `5.78 TOPS/mm²` projected SOI DFA at `0.28–1.0 pJ/op` including realistic DAC/ADC/TIA budgets (`[#182]`), 64-input 4-layer end-to-end PDONN (`96%` fashion / `94%` digits `[#45]`), flat-basin PTC topologies beating `>2×` noise-retrained baselines (`[#90]`), and second-scale CPO inverse design (`[#185]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Physical backprop hardware overhead (`[#87]`)**: exact only for lossless/reciprocal feed-forward OIUs and requires arbitrary complex inputs plus virtually lossless transparent PDs after every phase shifter;
  - **DAC/ADC & electrical parasitics (`[#182]`)**: operational clock is capped at `10 GHz` by 12-bit DAC throughput, and shared sense/source routing on integrated Ge BPDs elevates photocurrent noise;
  - **Fixed-topology retraining trap (`[#90]`)**: once a fragile mesh topology is fixed, even heavily boosted retraining noise (`σ_PS = 0.25 rad`) fails to recover the robustness of noise-aware topology search;
  - **Neuroevolution & surrogate scaling**: PSO needs `N = 500` populations (`[#232]`, poor scaling to large models), and continuous-wavelength ANNs require `10⁵–10⁶` HPC simulations and inherit 1D LDMTMM approximations (`[#229]`).
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Adjoint Optical Backprop (`[#87]` O(1) passes, needs bidirectional hardware & lossless PDs)** | **Forward-Only In-Situ DFA (`[#182]` 0.28–1.0 pJ/op on SOI weight bank) vs. Gradient-Free PSO (`[#232]` N=500, 3-layer beats 5-layer overfit)** | Adjoint backprop gives exact gradients in theory (`[#87]`) but demands invasive per-node transparent PDs; DFA (`[#182]`) runs forward-only on foundry SOI hardware at realistic ADC/DAC budgets; PSO (`[#232]`) avoids gradients entirely but scales poorly with parameter count. |
| **Pure All-Optical Lossy Activation** (cannot cascade >1–2 layers without signal collapse) | **OEO Positive-Net-Gain PDONN** (`[#45]` 64 inputs, 4 cascaded layers, partially coherent source) | OEO regeneration restores cascadable depth and eliminates narrow-linewidth laser requirements at the cost of inter-layer electro-optic bandwidth and conversion energy. |
| **Post-Fabrication Noise-Injected Weight Retraining** (`[#90]` fails to fix fragile DC sensitivity) | **Noise-Aware SuperMesh Topology Search + SAM** (`[#90]` flat-basin PTCs resilient to DC & PS noise) | Directional-coupler splitting-ratio errors accumulate structurally across layers and cannot be fully compensated by phase-shifter retraining alone—robustness must be embedded during topology search. |

- **Cross-Domain Transfer Hooks**: `passive` (continuous-wavelength ANN Bragg inverse design `[#229]`; noise-aware MZI/DC mesh design `[#90]`); `detector_sensor` (integrated Ge BPD biasing pitfalls `[#182]`).
- **Evidence Anchors**: `[#45]`, `[#87]`, `[#90]`, `[#182]`, `[#185]`, `[#229]`, `[#232]`.

---

## `CMP-03`: Integrated Photonic Reservoir Computing & Spiking Neuromorphic Hardware

- **Core Physics & Design Lever**: Harness intrinsic nonlinear dynamics of passive waveguide swirl meshes or active laser/graphene-MRR cavities for temporal signal processing and event-driven computing: (i) **passive 32-node SOI swirl reservoir** for 32-Gb/s nonlinear fiber equalization (`[#228]`), (ii) **JePPIX InP 5.4-cm delay-based laser reservoir** biased far above threshold with dual-sample transient readout (`[#226]`), (iii) **bifurcation-mapped port-Hamiltonian delay RC** (`[#140]`) & chaos/colored-noise masks (`[#135]`), (iv) **small-world topological reservoirs** (`[#134]`) & Boolean-DMD RL RNNs (`[#88]`), and (v) **multiplication-free binary DFB-SA SNNs** (`[#227]`) and **all-optical graphene-on-Si MRR spiking neurons** where graphene Kerr amplifies Si FCD (`[#230]`).
- **Valid Regime**: `32 Gb/s` real-time nonlinear fiber equalization (`25 km`, `18 dBm`, `BER < 2×10⁻⁴` with `~10³` training bits `[#228]`), `0.87 GSa/s` InP delay RC (`NMSE = 0.062` `[#226]`), `96.6%` MNIST / `91.8%` F-MNIST binary XNOR SNN (`[#227]`), and `4.15×` lower error for small-world vs. spectrum-matched random reservoirs (`[#134]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Offline/serial readout gap**: passive SOI swirl RC (`[#228]`) still probes 17 nodes serially via photodiode + offline linear weighting; InP delay RC (`[#226]`) loses `~19–22 dB` fiber-chip-fiber (`40 mW` in → `0.25–0.5 mW` out) and relies on `60 GSa/s` AWG + `63 GHz` scope;
  - **Hard virtual-node saturation (`[#140]`)**: single-node delay RC nonlinear equalization saturates beyond **`N ~ 50` virtual nodes** at 19 dB SNR;
  - **Testing artifact warning (`[#228]`)**: never benchmark photonic equalizers with simple PRBS streams because reservoirs can cheat by learning the PRBS generator rule (use Mersenne-Twister true-random bits);
  - **Simulation / free-space gaps**: graphene-on-Si MRR spiking neuron (`[#230]`) is preliminary CMT/FDTD simulation only; SLM/DMD RNNs (`[#88]`, `[#134]`) run at `~5 Hz` free-space.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Sub/Near-Threshold Delay RC** (`[#226]` ~0.1 NMSE, poor SNR, slow dynamics) | **Far-Above-Threshold InP Delay RC + 2-Sample Transient Readout** (`[#226]` 0.87 GSa/s; 1-samp NMSE 0.135 → 2-samp **0.062**) | Biasing far above threshold improves SNR and speed (`0.87 GSa/s`) but worsens 1-sample/node NMSE (`0.135`); harvesting two transient samples inside each 50-ps mask node recovers rich state space without slowing throughput. |
| **Active Excitable III-V DFB-SA / FP-SA Spiking Neuron** (`[#227]` 96.6% MNIST binary XNOR, experimental, poor CMOS scale) | **All-Optical Graphene-on-Si MRR Spiking Neuron** (`[#230]` CMOS-compatible, graphene Kerr amplifies Si FCD + SA lowers threshold, simulation-only) | III-V laser neurons offer demonstrated excitability and multiplication-free XNOR (`[#227]`) but resist dense CMOS integration; graphene-on-Si MRRs flip Si's competing Kerr/FCD into synergy in simulation (`[#230]`) while awaiting fabrication and thermal-drift solutions. |
| **Spectrum-Matched Random Reservoir** (`[#134]` NMSE 1.40×10⁻³) | **Watts-Strogatz Small-World Reservoir** (`[#134]` NMSE 3.37×10⁻⁴, 4.15× better at identical eigenvalues) | Disproves spectral-radius-only RC theory: eigenvector basis structure (clustering/path length) governs accuracy, while rigid biological connectomes underperform tunable WS graphs. |

- **Cross-Domain Transfer Hooks**: `source` (FP-SA excitable laser neurons `[#97]` and above-threshold InP external-cavity dynamics `[#226]`); `modulator` (graphene/Si nonlinear cavity physics `[#230]`).
- **Evidence Anchors**: `[#88]`, `[#134]`, `[#135]`, `[#140]`, `[#226]`, `[#227]`, `[#228]`, `[#230]`.

---

## `CMP-04`: Co-Packaged Optics (CPO), Disaggregated Optical Interconnects & Extreme Packaging

- **Core Physics & Design Lever**: Address system-level beachfront, host-SERDES power, and packaging survival walls via (i) **monolithic 1.6-Tbps SiPh Tx / 800-Gbps switch-co-packaged photonic engines** integrating lasers, MRMs, SSCs, and fiber V-grooves (`[#137]`), (ii) **unified switch-level CPO vs. LPO vs. DSP power decomposition** (`[#91]`), (iii) **2.5D/3D flip-chip PIC–EIC co-design** with spatial weight reuse and analog temporal accumulation amortizing DAC/ADC energy (`[#181]`), (iv) **chip-to-chip multisocket optical interconnects & AWGR switch fabrics** (`[#139]`, `[#183]`), and (v) **adhesive-free hydroxide-catalysis direct chemical fiber bonding** for cryogenic/space extremes (`[#93]`).
- **Valid Regime**: `18%` (vs. LPO) and `36%` (vs. DSP) total data-center switch power reduction (`44%/69%` including host SERDES `[#91]`), `>60%` multisocket board interconnect energy reduction & `<335 ns` 256-node disaggregation (`[#183]`), `3.8 K–360 K` / `1.1 MGy` rad-hard / `973 K` annealed fiber packaging (`[#93]`), and `1.6 Tbps` (`16×106.25 Gbps`) monolithic Tx IC (`[#137]`).
- **Failure Modes & Hard Bottlenecks**:
  - **Warehouse-scale optical link margin (`[#139]`)**: commercial standards permit only a **`3 dB` optical power margin** while demanding `>5,000` racks (`>250,000` servers) with full control planes;
  - **Flip-chip thermal coupling (`[#181]`)**: bonding EIC directly atop PIC injects workload-dependent heat onto thermally sensitive MRRs/MZIs (requiring TSVs, heat spreaders, or athermal PICs), while DAC/ADC conversions still dominate system energy;
  - **Intra-die pNoC boundary (`[#183]`)**: optical interconnects lose to short-reach CMOS wires intra-die and only win at chip-to-chip (>4 sockets) and rack-disaggregation scales.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Transceiver-Only CPO vs. LPO Comparison** (`[#91]` +23% CPO gain vs. LPO) | **Host-SERDES-Included Switch Comparison** (`[#91]` +44% link gain → 18% total switch power cut vs. LPO, 36% vs. DSP) | Ignoring switch ASIC host SERDES understates CPO's true system advantage nearly 2×, whereas total switch-level gains are diluted by non-optical switch silicon power. |
| **Wire-Bonded PIC–EIC** (`[#181]` perimeter beachfront & RF impedance ceilings) | **2.5D/3D Flip-Chip PIC–EIC** (`[#181]` high I/O density, severe EIC-to-PIC workload thermal crosstalk) | Flip-chip removes wirebond parasitics and beachfront limits at the direct cost of thermal coupling into temperature-sensitive silicon photonics. |
| **Organic Polymer Epoxy Fiber Packaging** (`[#93]` cryogenic delamination, outgassing, radiation darkening) | **Hydroxide-Catalysis Direct Chemical Bonding** (`[#93]` 3.8–360 K, 1.1 MGy, 973 K anneal, 1 N/mm²) | Direct inorganic chemical bonding survives space and cryogenic quantum cryostats where epoxies fail, subject to stringent surface flatness/cleanliness preparation. |

- **Cross-Domain Transfer Hooks**: `passive` (sub-2 dB polymer ORDL CPO coupling `[#205]`; low-loss crossing arrays `[#208]`); `modulator` (sub-fJ/bit O-band MRMs `[#56]`, `[#61]`, `[#201]` and 300G TWMZMs `[#107]`); `source` (uncooled laser co-integration `[#48]`, `[#53]`).
- **Evidence Anchors**: `[#91]`, `[#93]`, `[#137]`, `[#139]`, `[#181]`, `[#183]`.

---

## `CMP-05`: Monolithic Coherent / Non-Coherent Transceivers & ML-Enhanced Photonic Interrogation

- **Core Physics & Design Lever**: Co-design integrated PIC transceivers with realistic electronic DSP and receiver limits via (i) **single-die dual-pol SOI CV-QKD transceiver** matching TX DAC levels to the worst of 4 receiver streams for composable finite-size security (`[#89]`), (ii) **TFLN EO comb + SOI MRR non-coherent WDM BPSK receiver** eliminating coherent LOs (`[#186]`), and (iii) **phase-differential SOI AWG + hybrid GAN/CNN/BPNN FBG demodulator** (`[#138]`).
- **Valid Regime**: `1.9 Mbit/s` composable finite-size CV-QKD over `25.2 km` SMF (`N = 2×10⁷`, driverless TX `[#89]`), `3×20 Gbaud` LO-free WDM BPSK at `−28 dBm` sensitivity (`[#186]`), and `16.245 nm` range / `5.72 pm` accuracy FBG interrogation (`[#138]`).
- **Failure Modes & Hard Bottlenecks**:
  - **CV-QKD true bottleneck (`[#89]`)**: unlike classical 400G/800G links, CV-QKD secret key rate is bottlenecked by **electronic DSP/reconciliation post-processing** rather than >50-GHz modulator bandwidth—making mature SOI+EIC integration superior to exotic LNOI/InP modulators here;
  - **Non-coherent MRR BPSK (`[#186]`)**: sensitive to laser/MRR alignment and limited to binary phase (lower spectral efficiency than QAM);
  - **ML-assisted AWG demodulator (`[#138]`)**: relies on multi-model digital post-processing and per-device calibration.
- **Conflict & Divergence Matrix**:

| Route / Condition A | Route / Condition B | Root Physical Divergence & Non-Extrapolable Boundary |
| :--- | :--- | :--- |
| **Ultra-High-Bandwidth Exotic Modulator (LNOI/InP)** (optimal for 200G+ classical links) | **Mature ~20-GHz Monolithic SOI Dual-Pol TX+RX + TIA** (`[#89]` 1.9 Mbit/s CV-QKD @ 25.2 km) | In CV-QKD, reconciliation DSP—not modulator EO bandwidth—caps key rate; optimizing PIC–EIC maturity, channel uniformity, and noise figure beats chasing 100-GHz modulators. |
| **Full Coherent Receiver with LO & Optical Hybrids** (high spectral efficiency QAM, higher cost/power) | **MRR-Array Direct Non-Coherent WDM BPSK** (`[#186]` 3×20 Gbaud, −28 dBm, LO-free) | Optical-domain MRR waveform acquisition removes LO lasers and 90° hybrids for BPSK, trading away higher-order QAM spectral efficiency and introducing thermal resonance alignment sensitivity. |

- **Cross-Domain Transfer Hooks**: `source` (hybrid ECL QKD transceivers `[#98]` and dual-DFB coherent PON lockers `[#187]`); `nonlinear_quantum` (TFLN EO frequency combs feeding WDM transceivers `[#186]`); `detector_sensor` (AWG-based FBG interrogators `[#138]`).
- **Evidence Anchors**: `[#89]`, `[#138]`, `[#186]`.
