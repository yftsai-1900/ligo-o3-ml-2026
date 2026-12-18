---
marp: true
theme: default
size: 16:9
paginate: true
lang: en
footer: 'Team Magic Conch · Anomalous Gravitational Waves · Dec 14, 2026'
style: |
  /* =============== one font, one title style, one figure scale =============== */
  section {
    font-family: "Inter", "Noto Sans CJK TC", sans-serif;
    font-size: 22px; line-height: 1.4; color: #1f2933; background: #fff;
    padding: 92px 56px 44px 56px; place-content: start stretch !important;
  }
  section h2 {
    position: absolute; top: 0; left: 0; right: 0; margin: 0;
    padding: 18px 56px 12px 56px; font-size: 32px; font-weight: 700; color: #fff;
    background: #1f3a68; border-bottom: 5px solid #e07b39;
  }
  section h2::after { float: right; font-size: 16px; font-weight: 600; letter-spacing: .08em;
                      color: #f5c6a5; margin-top: 12px; }
  section.intro  h2::after { content: "1 · INTRODUCTION"; }
  section.method h2::after { content: "2 · METHOD"; }
  section.result h2::after { content: "3 · RESULTS"; }
  section.appx   h2::after { content: "APPENDIX"; }

  h3 { font-size: 22px; font-weight: 700; color: #1f3a68; margin: 0 0 4px 0; }
  p, li { margin: 3px 0; }
  ul, ol { padding-left: 1.1em; margin: 0; }
  strong { color: #c0392b; }
  code { font-size: 0.9em; background: #f1f3f6; color: #1f3a68; }
  img { display: block; margin: 0 auto; }
  footer { font-size: 13px; color: #8a94a0; left: 56px; bottom: 14px; }
  section::after { font-size: 13px; color: #8a94a0; right: 56px; bottom: 14px; }

  /* figures: always shown at their native scale (97 px per figure inch) */
  img.wide  { width: 1164px; }
  img.half  { width: 563px; }
  img.w7    { width: 698px; }
  .cap { text-align: center; font-size: 16px; color: #66727f; margin-top: 2px; }

  /* layout */
  .row  { display: flex; gap: 28px; align-items: flex-start; }
  .grow { flex: 1; }
  .mt   { margin-top: 14px; }
  .small{ font-size: 18px; }
  .box   { background: #eef3fb; border-left: 7px solid #1f3a68; padding: 8px 16px; }
  .claim { background: #fdf2ea; border-left: 7px solid #e07b39; padding: 8px 16px; }

  /* tables */
  table { font-size: 17px; border-collapse: collapse; margin: 0; }
  th { background: #1f3a68; color: #fff; font-weight: 600; }
  td, th { padding: 4px 10px; border: 1px solid #d5dbe3; }
  tr:nth-child(even) td { background: #f6f8fb; }
  td.best { color: #c0392b; font-weight: 700; }

  /* flow diagrams drawn in CSS (same font as the slides) */
  .flow { display: flex; align-items: stretch; justify-content: center; gap: 0; }
  .node { flex: 1; border: 2px solid #1f3a68; border-radius: 8px; background: #eef3fb;
          padding: 8px 10px; text-align: center; font-size: 18px; font-weight: 600; color: #1f3a68;
          display: flex; flex-direction: column; justify-content: center; }
  .node > span { display: block; font-size: 14.5px; font-weight: 400; color: #46525e; margin-top: 3px; }
  .node.or { border-color: #e07b39; background: #fdf2ea; color: #a8501a; }
  .node.gr { border-color: #9aa5b1; background: #f4f6f8; color: #46525e; }
  .arr { display: flex; align-items: center; padding: 0 6px; color: #1f3a68; font-size: 24px; font-weight: 700; }
  .tag { display: inline-block !important; margin-top: 3px; font-size: 13px; font-weight: 700; padding: 1px 8px; border-radius: 10px;
         color: #fff; background: #1f3a68; vertical-align: middle; }
  .tag.or { background: #e07b39; }
  .flow.sm .node { font-size: 15px; padding: 6px 5px; }
  .flow.sm .node > span { font-size: 12.5px; }
  .flow.sm .arr { padding: 0 3px; font-size: 20px; }
  .vflow { display: flex; flex-direction: column; align-items: stretch; gap: 0; }
  .vflow .node { padding: 5px 10px; font-size: 16px; }
  .varr { text-align: center; color: #1f3a68; font-size: 16px; line-height: 1.3; }
  .node > .t { display: block; }
  .matrow { display: flex; align-items: flex-end; justify-content: space-between; margin-top: 4px; }
  .matrow .arr { padding-bottom: 28px; font-size: 16px; }
  .ml { text-align: center; font-size: 15px; font-weight: 700; color: #1f3a68; margin-bottom: 2px; }
  table.mat { border-collapse: separate; border-spacing: 0; border-left: 2px solid #1f2933; border-right: 2px solid #1f2933;
              border-radius: 6px; font-size: 15px; }
  table.mat td { border: none; background: transparent !important; padding: 1px 9px; text-align: right; }
  .stack { display: flex; flex-direction: column; gap: 8px; flex: 1.3; }

  /* title & divider slides */
  section.title { padding: 0 80px; place-content: safe center stretch !important; color: #fff;
    background: linear-gradient(rgba(15,30,60,.75), rgba(15,30,60,.75)), url(images/title_bg_ligo.jpg) center/cover; }
  section.title h1 { font-size: 50px; font-weight: 800; color: #fff; margin: 0 0 10px 0; line-height: 1.15; }
  section.title .sub { font-size: 27px; color: #f5c6a5; margin-bottom: 34px; }
  section.title .who { font-size: 21px; line-height: 1.6; }
  section.title strong { color: #f5c6a5; }
  section.title footer, section.divider footer { display: none; }
  section.divider { place-content: safe center stretch !important; padding: 0 120px; background: #1f3a68; color: #fff; }
  section.divider h1 { font-size: 54px; color: #fff; margin: 0 0 18px 0; padding-bottom: 10px;
                       border-bottom: 5px solid #e07b39; display: inline-block; }
  section.divider p { font-size: 24px; color: #dfe6f0; }
---
<!-- _class: title -->
<!-- _paginate: false -->

# Anomalous Gravitational Waves

<div class="sub">Can a neural network find signals it has never seen?</div>

<div class="row">
<div class="who grow">

**Team Magic Conch (神奇海螺組)**
115022523 温文丞 · 113022806 蔡宜芳 · 114022853 陳乾燦

Final Project · December 14, 2026

</div>
<img src="images/team_meme.png" style="width:250px;border-radius:8px;">
</div>

---

<!-- _class: divider -->
<!-- _paginate: false -->

# 1 · Introduction

Physics motivation · data · preprocessing · metrics

---

<!-- class: intro -->

## Why Anomaly Detection for Gravitational Waves?

<div class="row">
<div class="grow">

### Matched filtering (the LIGO standard)
- Inner product of the data with a theoretical **waveform template**
- Optimal in Gaussian noise, but **only for modeled sources** (e.g. BBH)
- No reliable templates for supernovae, unknown sources, or instrument glitches

### Anomaly detection
- No template needed: **flag anything that does not look like background**
- Candidates go to follow-up study and confirmation

</div>
<div style="width:500px;">

<img src="images/ligo_interferometer.png" style="width:360px;">
<div class="cap">Michelson interferometer with ~4 km arms. A GW stretches one arm and squeezes the other (ΔL/L = h ~ 10⁻²¹). Fig.: Schutz, <i>General Relativity</i> (2009)</div>

- Two detectors, **H1** (Hanford) and **L1** (Livingston), ~3000 km apart
- A real GW reaches **both** within ±10 ms (light travel time); L1 is roughly sign-flipped
- Detector noise is **independent** at the two sites

</div>
</div>

<div class="claim mt">

**Our question:** if a signal class **never appears in training**, which method still finds it? And does GWAK's power come from its autoencoders, or from the H1–L1 correlation?

</div>

<!--
Speaker 1. GW amplitude falls as 1/r (not 1/r^2); only BHs and some NSs are heavy enough to emit detectable waves.
~1:00
-->

---

## Signal Source and Data Format

<div class="row">
<div class="grow">

| | |
|---|---|
| Source | NSF HDR A3D3 Challenge (Codabench 2626), **LIGO O3** |
| One sample | **2 detectors × 200 points** = 50 ms at 4096 Hz |
| Array shape | `(100000, 2, 200)` per class |

</div>
<div class="grow">

| class | content |
|---|---|
| background | real O3 detector noise only |
| BBH | noise **+** simulated binary black-hole merger |
| SGLF | noise **+** sine-Gaussian, 64–512 Hz |

</div>
</div>

<img class="wide mt" src="figs/f_data.png">
<div class="cap" style="text-align:left;">

**Whitening:** $\tilde d_{\rm white}(f) = \tilde d(f)/\sqrt{S(f)}$, where $S(f)$ is the noise power spectral density, then an inverse FFT back to time. Raw LIGO noise is loud at low frequency (seismic) and high frequency (laser shot noise); after whitening the noise has **equal power at every frequency** (flat spectrum, right panel), so a signal stands out wherever it has power. Even so, the signals stay buried in noise and cannot be seen by eye (left panels).

</div>

<!-- ~0:45 -->

---

## Preprocessing: What We Do and Why

<div class="flow">
  <div class="node"><div class="t">Raw O3 strain</div><span>H1, L1</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Whitening</div><span><span class="tag">official</span></span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Band-pass</div><span>30–1500 Hz <span class="tag">official</span></span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">50 ms windows</div><span>200 × 2 <span class="tag">official</span></span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">÷ std</div><span>per window, per detector <span class="tag or">ours</span></span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">Fixed split</div><span>seed 42 <span class="tag or">ours</span></span></div>
</div>

<div class="row mt small">
<div class="grow">

### Why each step
- **Whitening**: removes the colored noise shape, so every frequency has equal weight.
- **Band-pass 30–1500 Hz**: keeps the band where LIGO is sensitive; below it seismic noise, above it shot noise dominates.
- **÷ std**: puts H1, L1 and all windows on the same scale, as in the official notebook. Models see **shape, not loudness**.
  - Side effect: every window has the **same total energy** (see Results).

</div>
<div style="width:540px;">

### Split (same for every class and method)

| split | share | windows per class | used for |
|---|---|---|---|
| Autoencoder training | 60 % | 60,000 | fitting AE weights |
| Early-stopping validation | 10 % | 10,000 | when to stop AE training |
| C0 statistics / SVM fitting | 10 % | 10,000 | background mean and std (C0); SVM fit (A) |
| Validation | 5 % | 5,000 | model selection |
| Test | 15 % | 15,000 | **all reported numbers** |

</div>
</div>

<!-- ~0:45 -->

---

## Anomaly Detection: Score, Threshold, ROC, TNR @ TPR = 0.9

<div class="row">
<img src="figs/f_ad_scores.png" style="width:440px;">
<img src="figs/f_ad_roc.png" style="width:440px;">
<div class="grow small">

- Every window gets an **anomaly score** *s*; flag it if *s* > τ
- Lower τ: more signals caught **and** more false alarms
- Sweep τ → **ROC curve**; random guess = diagonal
- **AUC** = P(*s*<sub>signal</sub> > *s*<sub>background</sub>): 0.5 random, 1 perfect

</div>
</div>

<div class="row mt small">
<div class="grow">

| rate | formula | meaning |
|---|---|---|
| **TPR** (efficiency) | TP / (TP + FN) | fraction of signals caught |
| **FPR** (false alarms) | FP / (FP + TN) | fraction of background flagged |
| **TNR** | TN / (FP + TN) = 1 − FPR | fraction of background passed |

</div>
<div class="box" style="width:500px;">

**Course metric: TNR @ TPR = 0.9.** Set τ so that 90 % of signals are caught, then read TNR. Random guess gives **0.10**, not 0.5.
Only the ranking of *s* matters, so MSE, z-scores and SVM outputs can be compared directly.

</div>
</div>

<!-- Toy: background N(0,1), signal N(2,1). 1000 signals, 1000 background; 900 caught, 200 false alarms -> TPR 0.9, FPR 0.2, TNR 0.8. Physics view: FPR = type-I error alpha, TPR = power 1 - beta. ~1:30 · end of speaker 1 -->

---

<!-- _class: divider -->
<!-- _paginate: false -->

# 2 · Method

B0 and its shortcut → the Transformer block → patch tokens (B0-patch, B0′) → C0 and GWAK

---

<!-- class: method -->

## B0: The Official Transformer Autoencoder

<div class="flow sm">
  <div class="node gr"><div class="t">input <i>x</i></div><span>200 × 2</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">200 tokens</div><span>1 token = (H1, L1)<br>at one time</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Transformer block × 2</div><span>MHA + FFN (next slide)<br>still 200 × 2</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Flatten</div><span>200 × 2 → 400</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Compress</div><span>Dense 400 → 64<br>ReLU, LayerNorm</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">latent space <i>h</i></div><span>64 numbers</span></div>
</div>
<div class="flow sm" style="margin-top:8px;">
  <div class="node or"><div class="t">latent space <i>h</i></div><span>64 numbers</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Process</div><span>2 × Dense 64 → 64<br>(one residual)</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Expand</div><span>Dense 64 → 400<br>reshape to 200 × 2</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">+ <i>x</i></div><span>input added back:<br><b>bypasses</b> the latent space</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Dense(2)</div><span>per token</span></div>
  <div class="arr">→</div>
  <div class="node gr"><div class="t"><i>x̂</i></div><span>200 × 2</span></div>
</div>

<div class="row mt">
<div class="box grow">

**Trained on background only.** Anomaly score = reconstruction error
$\mathrm{MSE}=\frac{1}{400}\sum_{t,d}(\hat x_{t,d}-x_{t,d})^2$.
Idea: a model that only knows background should rebuild signals badly.
<span class="small">(Dense layers and ReLU: Appendix A4.)</span>

</div>
<div class="claim grow">

**The shortcut problem.** Output = Dense( *f(x)* + *x* ). The latent space is only 64-d, but all 400 numbers of *x* are **added back after it**. If *f(x)* ≈ 0, then *x̂* = *x*: the model **copies its input**, signals included (val. MSE ~10⁻¹⁰, A8).

</div>
</div>

<!-- Speaker 2. Training: Adam lr 1e-4, batch 32, <=50 epochs; 68,686 parameters (~95% in the Dense part). The Transformer residuals sit before the latent space and do not bypass it; only the final x + inputs does. ~1:15 -->

---

## The Transformer Block in One Slide

<img class="wide" src="figs/f_transformer_toy.png">
<div class="cap">Toy: 12 tokens (H1, L1). Red tokens 4, 5, 9, 10 carry a signal in both detectors (L1 sign-flipped).</div>

<div class="flow sm mt">
  <div class="node gr"><div class="t">X</div><span>200 × 2</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">MHA → LN</div><span>between tokens</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">R = LN(MHA(X)) + X</div><span>residual</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">FFN → LN</div><span>within each token</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">X′ = LN(FFN(R)) + R</div><span>residual; B0 stacks 2 blocks</span></div>
</div>

<div class="row mt small">
<div class="box grow">

**MHA mixes tokens (b).** Token *i* scores every token *j* with $q_i\cdot k_j/\sqrt{d_k}$; softmax turns the scores into weights $a_{ij}$, and the output is the weighted average of the values. Signal tokens attend to signal tokens. B0 uses 2 heads.

</div>
<div class="box grow">

**FFN works inside one token (c).** Expand → ReLU → project back: a piecewise-linear function, with the same weights for every token. Details and worked examples: Appendix A1–A3.

</div>
</div>

<!-- MHA = communication between tokens, FFN = computation within a token. ~1:00 -->

---

## Tokens: From B0 to B0-patch

<img class="wide" src="figs/f_tokens.png">

<div class="row mt small">
<div style="width:660px;font-size:16px;">

| | **B0** | **B0-patch** |
|---|---|---|
| 1 token | 1 sample: 2 numbers | 20 samples × 2 det. = 40 numbers → **32-d** |
| tokens / window | 200 | 10 |
| attention size | 200 × 200 = 40,000 | 10 × 10 = 100 |
| compares | single samples | 4.9 ms of **both detectors** |

</div>
<div class="box grow">

**How the token is built:** `x.reshape(B, 10, 40)` turns 200 × 2 numbers into 10 patches of 40 numbers; `Dense(40 → 32)` makes each a 32-d token (no position). Then the **same** Transformer and decoder; the last Dense(2) → Dense(40).

**Why:** a time series has no natural token, so we choose one (course S10).

**Side effect:** the decoder's `x + inputs` now adds the 32-d tokens, so the shortcut becomes 40 → 32 → 40 (see "Why Background-Only AEs Fail").

</div>
</div>

<!-- Everything else (shortcut, decoder, training) is unchanged. Side effect: the decoder's `x + inputs` now adds the 32-d tokens, so the shortcut becomes a 40 → 32 → 40 linear path: almost no information is lost, B0-patch is still close to the identity. ~0:45 -->

---

## B0′: Our Patch-Transformer Autoencoder

<div class="flow sm">
  <div class="node gr"><div class="t">input</div><span>200 × 2</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Patchify</div><span>20 tokens × 20</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Embed</div><span>W<sub>E</sub>: 20 → 64</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">+ position</div><span>learnable P, 20 × 64</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Encoder × 2</div><span>pre-norm, 4 heads,<br>FFN 128</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Flatten</div><span>1280 → Linear → tanh</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">latent space <i>z</i></div><span>8 numbers, no bypass</span></div>
</div>
<div class="flow sm" style="margin-top:8px;">
  <div class="node or"><div class="t">latent space <i>z</i></div><span>8 numbers, no bypass</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Expand</div><span>8 → 1280 = 20 × 64</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">+ position</div><span>learnable P′</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">Decoder × 2</div><span>Transformer layers</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">LN + Linear</div><span>64 → 20 per token</span></div>
  <div class="arr">→</div>
  <div class="node gr"><div class="t"><i>x̂</i></div><span>reshape to 200 × 2<br>score = MAE</span></div>
</div>

<div class="row mt small">
<div class="box grow">

**Token processing:** $e_i = W_E\,p_i + b_E + P_i$. Patch $p_i$ (20 numbers) → 64 numbers, plus a learned position tag $P_i$ (why it is needed: Appendix A5).

**Key difference from B0-patch:** no shortcut, so the 8-d latent space is a **real bottleneck**. Score = MAE.

</div>
<div style="width:470px;">

| | B0-patch | **B0′** |
|---|---|---|
| embedding $W_E$ / position $P$ | 40 → 32 / none | 20 → 64 / learned 20 × 64 |
| shortcut `+ x` | yes, on the 32-d tokens | **none** |
| latent space | 64-d, **bypassed** by the 40 → 32 → 40 skip | **8-d** (tanh), no bypass |
| loss / optimizer | MSE, lr 10⁻⁴ | MAE, lr 10⁻³ |
| parameters | 99,592 | 160,988 |

</div>
</div>

<!-- ~0:45 -->

---

## Non-AE Baselines: C0 Correlation and GWAK (A)

<div class="row">
<div style="width:563px;">

### C0: H1–L1 correlation (no neural network)
1. $P=\max_{|\delta|\le 10\,\mathrm{ms}}\ \mathrm{corr}\big(H_1(t),\,-L_1(t+\delta)\big)$
2. $F=\big|\sum_f \tilde H(f)\,\tilde L^*(f)\big|$

Score = z(P) + z(F), with z taken from background mean and std. No training and **no signal** used.

<img class="half mt" src="figs/f_c0_half.png">

</div>
<div class="grow">

### A: GWAK (Raikman et al. 2024)
<div class="flow sm mt">
  <div class="stack">
    <div class="node"><div class="t">Background AE</div><span>Dense, 8-dim</span></div>
    <div class="node"><div class="t">BBH AE</div><span>LSTM, 4-dim</span></div>
    <div class="node"><div class="t">SGLF AE</div><span>LSTM, 8-dim</span></div>
    <div class="node or"><div class="t">C0 features</div><span>P, F</span></div>
  </div>
  <div class="arr">→</div>
  <div class="node"><div class="t">8 features</div><span>2 per AE<br>+ 2 correlation</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">linear SVM</div><span>score = wᵀf + b</span></div>
</div>

- Each AE is trained on **its own class**; the SVM separates background from the **seen** signal
- **Unseen test:** the unseen class gets no AE and no SVM data (6 features)
- **Ablation:** A without the 2 correlation features

</div>
</div>

<!-- ~1:00 -->

---

## Summary: Five Methods Compared

| | **B0** | **B0-patch** | **B0′** | **C0** | **A (GWAK)** |
|---|---|---|---|---|---|
| idea | official Transformer AE | B0 with patch tokens | our Patch-Transformer AE | H1–L1 correlation | one AE per class + SVM |
| 1 token | 1 sample (2 numbers) | 1 patch (40 numbers) → 32-d | 1 patch → 64-d | — | — |
| trained on | background | background | background | background (mean, std) | background + **seen signal** |
| shortcut `+ x` | yes | yes | no | — | no |
| latent space | 64-d, bypassed | 64-d, bypassed | 8-d | — | 8 / 4 / 8-d |
| anomaly score | MSE | MSE | MAE | z(P) + z(F) | SVM output |
| parameters | 68,686 | 99,592 | 160,988 | 0 (4 statistics) | ~1.27 M (3 AEs) + SVM |

<div class="row mt small">
<div class="box grow">

**Baselines to beat:** random guess, the official notebook (B0), the paper method (A).
**Our additions:** B0-patch and B0′ (patch tokens), and C0 (a physics-only check).

</div>
<div class="box grow">

Every method uses the same fixed split and 3 seeds (0, 1, 2). Hyperparameters were fixed beforehand, with no tuning on test.

</div>
</div>

<!-- ~0:30 · end of speaker 2 -->

---

<!-- _class: divider -->
<!-- _paginate: false -->

# 3 · Results

Evaluation protocol · reconstruction error · ROC / AUC · TNR · why the AEs fail

---

<!-- class: result -->

## Evaluation Protocol

<div class="row">
<img class="half" src="figs/f_metric.png">
<div class="grow">

### The metric on real data
- The same TNR @ TPR = 0.9 recipe, here applied to the C0 score on BBH windows
- Each method sets τ **on its own scores**, and both TNR and AUC are reported
- Each score's direction (larger = more anomalous) is fixed **before** looking at test results

### Leave-one-class-out
- "Unseen" means the signal class is used in **no** training step: no AE and no SVM fit

</div>
</div>

<div class="row mt">
<div class="grow">

| scenario | A trained with | tested on |
|---|---|---|
| seen | BBH + SGLF | BBH + SGLF |
| **unseen BBH** | SGLF only | BBH |
| **unseen SGLF** | BBH only | SGLF |

</div>
<div class="box grow small">

**Main number:** mean of the two *unseen* TNRs on the test split (15,000 windows per class), mean ± std over seeds 0, 1, 2.
Only A is retrained per test class. Every other method has **one** background-only model, so its "unseen BBH" and "unseen SGLF" are the same model tested on two signal classes.

</div>
</div>

<!-- Speaker 3. ~0:45 -->

---

## Reconstruction Error: Background-Only AEs Cannot Separate

<img class="wide" src="figs/f_recon_err.png">
<div class="cap">Per-window reconstruction error on the test set, seed 0 (each model's own training loss). Legend = median.</div>

<div class="row mt small">
<div class="box grow">

**B0, B0-patch, B0′:** the three classes overlap almost completely (medians differ by < 1 % for B0 and B0′, < 10 % for B0-patch), so AUC ≈ 0.5. B0 reaches MSE ~10⁻¹⁰ and B0-patch ~2×10⁻³: both are (close to) the **identity**.

</div>
<div class="box grow">

**Why?** After ÷ std every window has energy 400. Background is near-white noise, so an 8-d latent space keeps only ~5 % of it. A signal changes *how* the energy is spread, not *how much* there is. Only a **signal-trained** AE (right) separates its own class. Tested directly in "Why Background-Only AEs Fail".

</div>
</div>

<!-- ~0:45 -->

---

## ROC Curves and AUC: Signal Class Not Used in Training

<img class="wide" src="figs/f_roc.png">
<div class="cap">Seed-0 curves; the AUC in the legend is the 3-seed mean. Dashed line: TPR = 0.9. Dotted line: random guess. Only A is retrained per panel (without that class).</div>

<div class="row mt">
<div class="box grow">

**C0 is best on both classes** (AUC 0.90 / 0.94). GWAK is second (0.82 / 0.85). All three background-only AEs stay near the diagonal.

</div>
<div class="box grow">

**Low false-alarm region** (log–log), which matters most for real searches: at FPR = 10⁻³, C0 catches 40 % of BBH and 66 % of SGLF; every AE catches < 2 %.

</div>
</div>

<!-- ~0:45 -->

---

## Main Result: TNR at TPR = 0.9

<div class="row">
<img class="w7" src="figs/f_tnr.png">
<div class="grow">

| method | TNR unseen | mean AUC |
|---|---|---|
| B0 official AE | 0.19 ± 0.09 | 0.61 |
| B0-patch | 0.09 ± 0.00 | 0.51 |
| B0′ Patch-TF AE | 0.12 ± 0.01 | 0.58 |
| C0 correlation | <span class="best">0.70 ± 0.00</span> | <span class="best">0.92</span> |
| A GWAK | 0.48 ± 0.03 | 0.84 |
| A w/o correlation | 0.06 ± 0.00 | 0.46 |

<div class="cap">Test set, 3 seeds; TNR and AUC averaged over BBH and SGLF. A on seen signals: 0.97.</div>

</div>
</div>

<div class="claim mt">

Removing the 2 correlation features drops GWAK from **0.48 to 0.06**. Its power on unseen signals comes from the **H1–L1 correlation**, not from the autoencoders.

</div>

<!-- ~0:45 -->

---

## Why Background-Only AEs Fail: Shortcut or Bottleneck

<img class="wide" src="figs/f_patch_sweep.png">
<div class="cap">B0-patch, same code and training; only patch size / d_model change. Test split, seeds 0–3 (ROC: seed 0). Exploratory: run after the main comparison.</div>

<div class="row mt small">
<div class="box grow">

**Mechanism:** the official `x + inputs` adds the d_model-dim tokens, so each patch goes through patch×2 → d_model → patch×2, i.e. a **per-patch PCA**; the loss equals the PCA residual (left).
Patch 20, d 32 (main): 40 → 32, ≈ identity ⇒ AUC ≈ 0.5. Patch 50: 100 → 32 / 16 / 8, a **real bottleneck**.

</div>
<div class="box grow">

**Consequence:** with a bottleneck, BBH separates (TNR up to 0.87), but SGLF gets TNR **0**: its error is *lower* than background. Why the two signals go in opposite directions: next slide.

</div>
</div>

<!-- Patch 50 / d 32 is above C0 on BBH (0.87 vs 0.62) and its unseen mean (0.44) is close to GWAK (0.48) without using any signal, but the setting was chosen after seeing test results. ~1:15 -->

---

## Bottleneck Effect: BBH Stands Out, SGLF Hides

<img class="wide" src="figs/f_patch_hist.png">
<div class="cap">Per-window reconstruction error on the test set, seed 0 (B0-patch's training loss, MSE). Legend = median.</div>

<div class="row mt small">
<div class="box grow">

**What the score measures:** every window has the same energy (÷ std), so the score is the fraction of energy **outside** the top background directions (≈ 250–330 Hz, ≈ 1.2 kHz).
**BBH:** 15 % of its energy below 64 Hz (background 3 %), where background has almost no component ⇒ **higher** error.

</div>
<div class="box grow">

**SGLF:** 35 % of its energy in 256–512 Hz (background 23 %), covered by the top background directions ⇒ **lower** error.
**Lesson:** "anomalous" can mean a *higher or a lower* error, depending on the signal; a one-sided score misses one class. C0 (correlation) does not have this problem.

</div>
</div>

<!-- per-patch PCA fitted on background reproduces these medians: d 32 -> bg 0.44, BBH 0.56, SGLF 0.35. ~1:00 -->

---

## Conclusion

<div class="row">
<div class="grow">

### Findings
1. **Detector correlation is the key.** C0 uses no NN and no signals, and is best: TNR 0.70, AUC 0.92.
2. **GWAK's power on unseen signals comes from correlation:** 0.97 on seen classes, 0.48 on unseen ones, and 0.06 without the 2 correlation features.
3. **Background-only AEs ≈ random guess** (TNR 0.09–0.19). The official `x + inputs` decides what they learn: an **identity map** (B0, B0-patch) or, with large patches, a **per-patch PCA** that flags BBH (TNR 0.87) but misses SGLF (TNR 0).

</div>
<div class="grow">

### Limitations
- Only 2 signal classes, so only 2 "unseen" tests
- The threshold uses test signals: fair across methods, but optimistic in absolute terms
- 3 seeds; no Codabench hidden-set submission
- The patch sweep is exploratory (run after seeing test results)

### Next steps
- Two-sided score: flag errors that are too high **or** too low
- One-class model on the GWAK features (e.g. one-class SVM, Mahalanobis distance)

</div>
</div>

<!-- ~1:00 · total ≈ 15 min -->

---

<!-- _class: divider -->
<!-- _paginate: false -->

# Appendix

Transformer details · training details · extra figures · B0-patch sweep

---

<!-- class: appx -->

## A1 · Tokens and Attention (One Head)

<div class="small">

A window is a sequence of **tokens** $x_1,\dots,x_n$ (vectors). B0: token $t$ = (H1[t], L1[t]), so **200 tokens of 2 numbers**.

</div>

<div class="row small" style="margin-top:6px;gap:18px;">
<div class="grow">
<div class="box">

**① Project every token into feature spaces**
$q_i = W_Q x_i$ (query: what token *i* is looking for)
$k_j = W_K x_j$ (key: what token *j* offers)
$v_j = W_V x_j$ (value: what token *j* passes on)
**② Similarity** = dot product in feature space: $s_{ij} = q_i\cdot k_j/\sqrt{d_k}$

</div>
<div class="box" style="margin-top:8px;">

**③ Softmax = Boltzmann (canonical) ensemble**
$a_{ij}=e^{s_{ij}}/Z_i,\ Z_i=\sum_j e^{s_{ij}}\ \leftrightarrow\ p_j=e^{-E_j/k_BT}/Z$
energy $E_{ij}=-q_i\cdot k_j$, temperature $k_BT=\sqrt{d_k}$, $Z_i$ = partition function
**④ Output = ensemble average:** $y_i=\sum_j a_{ij}\,v_j=\langle v\rangle_i$; low *T* picks the most similar token, high *T* averages all.

</div>
</div>
<div style="width:582px;">
<img src="figs/f_attn_small.png" style="width:582px;">
<div class="cap">Same idea on 12 toy tokens: signal tokens attend to signal tokens.</div>
</div>
</div>

<div class="small" style="margin-top:8px;"><b style="color:#c0392b;">Worked example</b> (3 tokens, d<sub>k</sub> = 2): token 1 looks at itself and token 3 (similar keys), less at token 2.</div>
<div class="matrow">
  <div><div class="ml">Q = K</div><table class="mat"><tr><td>1</td><td>0</td></tr><tr><td>0</td><td>1</td></tr><tr><td>1</td><td>1</td></tr></table></div>
  <div><div class="ml">V</div><table class="mat"><tr><td>10</td><td>0</td></tr><tr><td>0</td><td>10</td></tr><tr><td>5</td><td>5</td></tr></table></div>
  <div class="arr">→</div>
  <div><div class="ml">S = QKᵀ / √2</div><table class="mat"><tr><td>0.71</td><td>0</td><td>0.71</td></tr><tr><td>0</td><td>0.71</td><td>0.71</td></tr><tr><td>0.71</td><td>0.71</td><td>1.41</td></tr></table></div>
  <div class="arr">→ softmax per row →</div>
  <div><div class="ml">A</div><table class="mat"><tr><td>0.40</td><td>0.20</td><td>0.40</td></tr><tr><td>0.20</td><td>0.40</td><td>0.40</td></tr><tr><td>0.25</td><td>0.25</td><td>0.50</td></tr></table></div>
  <div class="arr">→</div>
  <div><div class="ml">Y = AV</div><table class="mat"><tr><td>6.0</td><td>4.0</td></tr><tr><td>4.0</td><td>6.0</td></tr><tr><td>5.0</td><td>5.0</td></tr></table></div>
</div>

---

## A2 · Multi-Head Attention: Several Heads in Parallel

<img class="wide" src="figs/f_heads.png">
<div class="cap">Toy with hand-picked W (in training they are learned). Red tokens 3, 4: signal in both detectors, L1 sign-flipped. Blue tokens 8, 9: loud in H1 only.</div>

<div class="row small mt" style="gap:18px;">
<div class="box grow">

**What is a head?** One complete attention (steps ①–④) with **its own** $W_Q^h, W_K^h, W_V^h$, i.e. its own feature space.
- One head follows **one** kind of similarity; $H$ heads in parallel follow $H$ relations. Toy: head 1 → **both** detectors (b), head 2 → **one** detector (c).
- **Combine:** $\mathrm{MHA}(X)=[\mathrm{head}_1,\dots,\mathrm{head}_H]\,W_O$
  - $[\,\mathrm{head}_1,\dots,\mathrm{head}_H]$ = **concatenation**: outputs side by side (B0: 2 × (200 × 64) → 200 × 128)
  - $W_O$ = learned **output matrix**: mixes the heads, maps back to token size (B0: 128 × 2)

</div>
<div style="width:540px;font-size:15.5px;">

| B0: H = 2, d<sub>k</sub> = 64 (rows = tokens) | shape |
|---|---|
| tokens $X$ | 200 × 2 |
| $Q^h = XW_Q^h$, with $W_Q^h$: 2 × 64 (same for $K, V$) | 200 × 64 |
| $A^h=\mathrm{softmax}(Q^hK^{h\top}/\sqrt{64})$ | 200 × 200 |
| $\mathrm{head}_h = A^hV^h$; concatenate 2 heads | 200 × 128 |
| $\mathrm{MHA}(X) = [\mathrm{head}_1,\mathrm{head}_2]\,W_O$, $W_O$: 128 × 2 | 200 × 2 |

<div class="cap" style="text-align:left;">Parameters: 3 × (2·128 + 128) + (128·2 + 2) = 1,410 per block.</div>

</div>
</div>

---

## A3 · FFN and the Transformer Block

<div class="row small" style="gap:18px;">
<div class="grow">

### Feed-forward network: expand → ReLU → project back
For each token $r_t$ (one row of $R$, 2 numbers):
$h_t=\mathrm{ReLU}(W_1 r_t+b_1)\in\mathbb R^{64},\quad \mathrm{FFN}(r_t)=W_2 h_t+b_2\in\mathbb R^{2}$
- **Hidden unit = feature detector:** $h_{t,k}=\max(0,\,w_k\cdot r_t+b_k)$ is non-zero only on one side of the line $w_k\cdot r=-b_k$ in token space
- **Output** = weighted sum of the detectors: a piecewise-linear function (right). More units fit more complex shapes.
- **Same weights for all 200 tokens**, and no mixing between tokens (that is MHA's job)
- B0: $W_1$: 64 × 2, $W_2$: 2 × 64; parameters (2·64 + 64) + (64·2 + 2) = 322

</div>
<div style="width:485px;">
<img src="figs/f_ffn_small.png" style="width:485px;">
</div>
</div>

<div class="small" style="margin-top:4px;"><b style="color:#c0392b;">Worked example</b> (2 hidden units): the token (1, −1) is detected by unit 1 only.</div>
<div class="matrow" style="justify-content:flex-start;gap:22px;">
  <div><div class="ml">token r</div><table class="mat"><tr><td>1</td></tr><tr><td>-1</td></tr></table></div>
  <div class="arr">→</div>
  <div><div class="ml">W₁ (b₁ = 0)</div><table class="mat"><tr><td>1</td><td>-1</td></tr><tr><td>-1</td><td>1</td></tr></table></div>
  <div class="arr">→</div>
  <div><div class="ml">z = W₁r</div><table class="mat"><tr><td>2</td></tr><tr><td>-2</td></tr></table></div>
  <div class="arr">→ ReLU →</div>
  <div><div class="ml">h</div><table class="mat"><tr><td>2</td></tr><tr><td>0</td></tr></table></div>
  <div class="arr">→</div>
  <div><div class="ml">W₂ (b₂ = 0)</div><table class="mat"><tr><td>0.5</td><td>0</td></tr><tr><td>0</td><td>0.5</td></tr></table></div>
  <div class="arr">→</div>
  <div><div class="ml">FFN(r) = W₂h</div><table class="mat"><tr><td>1</td></tr><tr><td>0</td></tr></table></div>
</div>

<h3 style="margin-top:12px;">One Transformer block (official code, post-norm)</h3>
<div class="flow sm">
  <div class="node gr"><div class="t">X</div><span>200 × 2</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">MHA → LN</div><span>between tokens</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">R = LN(MHA(X)) + X</div><span>residual</span></div>
  <div class="arr">→</div>
  <div class="node"><div class="t">FFN → LN</div><span>within each token</span></div>
  <div class="arr">→</div>
  <div class="node or"><div class="t">X′ = LN(FFN(R)) + R</div><span>residual; B0 stacks 2 blocks</span></div>
</div>
<div class="cap" style="text-align:left;">LN (LayerNorm) rescales the numbers of one token: γ(z − μ)/σ + β. Residuals make training stable, but if both LN outputs → 0 then X′ = X: the block becomes the identity.</div>

---

## A4 · Dense Layers and ReLU (B0 Decoder)

<div class="row mt">
<div class="grow">

### One Dense layer
$$z = W x + b,\qquad a = \mathrm{ReLU}(z)$$

The shape of $W$ sets the output size:
- **Compress:** $W\in\mathbb R^{64\times 400}$ maps $x\in\mathbb R^{400}$ to $z\in\mathbb R^{64}$
- **Process:** $W\in\mathbb R^{64\times 64}$ keeps 64
- **Expand:** $W\in\mathbb R^{400\times 64}$ maps 64 back to 400
- **Dense(2):** $W\in\mathbb R^{2\times 2}$, applied to **each of the 200 tokens** with the same weights: mixes (H1, L1) at one time step. No ReLU, so outputs can be negative.

</div>
<div style="width:378px;">
<img src="figs/f_relu.png" style="width:378px;">
<div class="cap" style="text-align:left;">

Linear needs $g(a+b)=g(a)+g(b)$, but ReLU(1) + ReLU(−1) = 1 ≠ ReLU(0) = 0. Without ReLU, stacked Dense layers equal one matrix.

</div>
</div>
</div>

---

## A5 · Position Encoding in B0′

<div class="row mt">
<div class="box grow">

**Token processing:** $e_i = W_E\,p_i + b_E + P_i$. Patch $p_i$ (20 numbers) → embedding $W_E$ (64 × 20) → 64 numbers, then add **row $i$ of $P$**.

**What is $P$?** A 20 × 64 matrix of **learned** numbers (it starts as small random values and is trained with everything else). Row $i$ is a "time tag" for patch $i$. The decoder has its own $P'$.

**Why is it needed?** The attention score $q_i\cdot k_j$ only sees token **content**, not **where** the tokens are: shuffle the tokens and the outputs shuffle the same way (permutation-equivariant).
Toy (2-d): the same content $c=(1,0)$ in patch 3 and patch 15 gives two **identical** tokens. With $P_3=(0,\ 0.5)$ and $P_{15}=(0,-0.5)$: $e_3=(1,\ 0.5)$ and $e_{15}=(1,-0.5)$, so attention can tell them apart.

B0 and B0-patch have no $P$: there, the order is only known after the Flatten in the Dense part.

</div>
</div>

---

## A6 · Training Setup and Loss Functions

| | B0 / B0-patch | B0′ | A (AEs) | A (SVM) |
|---|---|---|---|---|
| loss | MSE | MAE | MAE | squared hinge + L2, C = 1, balanced |
| optimizer | Adam, lr 1e-4 | Adam, lr 1e-3 | Adam, lr 1e-3 | `LinearSVC` |
| batch / max epochs | 32 / 50 | 256 / 100 | 256 / 100 | — |
| early stopping | patience 10, keep best | same | same | — |
| parameters | 68,686 / 99,592 | 160,988 | 243,352 / 510,244 / 511,592 | 9 (7 unseen) |

<div class="row mt">
<div class="box grow">

$\mathrm{MSE} = \frac{1}{400}\sum_{t,d}(\hat x_{t,d}-x_{t,d})^2$, $\quad \mathrm{MAE} = \frac{1}{400}\sum_{t,d}|\hat x_{t,d}-x_{t,d}|$

Reference: always predicting 0 gives MSE = 1 and MAE ≈ √(2/π) ≈ 0.80.

</div>
<div class="box grow">

B0 and B0-patch copy the official notebook settings on purpose. GPU runs are deterministic (`cudnn.deterministic = True`), and the split seed (42) does not depend on the run seed.

</div>
</div>

---

## A7 · Training Curves (Seed 0)

<img class="wide" src="figs/f_train.png">
<div class="cap">Solid: training loss; dashed: validation loss; grey: best epoch kept; red dotted: loss of always outputting 0. Background AEs beat "output 0" by only 2–2.5 %; signal AEs by 11–15 %.</div>

---

## A8 · B0 Learns the Identity Function

<img class="wide" src="figs/f_b0_identity.png">

<div class="row mt">
<div class="box grow">

Best validation MSE across seeds: 9×10⁻¹¹, 3×10⁻⁶ and 2×10⁻³. The resulting TNR (0.19, 0.09, 0.28) depends only on where training stops.

</div>
<div class="box grow">

Rerunning seed 0 changed TNR from 0.05 to 0.19. B0-patch keeps the shortcut, now through its 32-d tokens (40 → 32 → 40): MSE 2×10⁻³ and TNR 0.09 on every seed.

</div>
</div>

---

## A9 · Reconstruction Examples

<img class="wide" src="figs/f_recon_examples.png">

<div class="box mt">

The same BBH window (H1), seed 0. B0 and B0-patch reproduce the input **including the noise** (identity). B0′ outputs only small oscillations. A's BBH AE reconstructs only the smooth part.

</div>

---

## A10 · What GWAK's SVM Learns

<div class="row">
<img class="w7" src="figs/f_svm.png">
<div class="grow">

- Background-AE features have **negative** weights; signal-AE features have **positive** weights (same direction as Fig. 8 in the paper)
- The 6 AE weights (sum |w| = 0.76) outweigh the 2 correlation weights (0.29) by about 2.6×
- This helps on seen classes but hurts on unseen ones

</div>
</div>

---

## A11 · Full Results Table (Test, 3 Seeds)

| method | val unseen | **test unseen** | unseen BBH | unseen SGLF | test seen | AUC unseen |
|---|---|---|---|---|---|---|
| B0 official AE | 0.18 ± 0.09 | **0.19 ± 0.09** | 0.17 ± 0.10 | 0.20 ± 0.09 | — | 0.61 ± 0.10 |
| B0-patch | 0.09 ± 0.00 | **0.09 ± 0.00** | 0.13 ± 0.00 | 0.05 ± 0.00 | — | 0.51 ± 0.00 |
| B0′ Patch-TF AE | 0.13 ± 0.02 | **0.12 ± 0.01** | 0.15 ± 0.05 | 0.10 ± 0.07 | — | 0.58 ± 0.01 |
| C0 correlation | 0.70 ± 0.00 | <span class="best">0.70 ± 0.00</span> | 0.62 ± 0.00 | 0.79 ± 0.00 | — | <span class="best">0.92 ± 0.00</span> |
| A GWAK | 0.48 ± 0.03 | **0.48 ± 0.03** | 0.39 ± 0.05 | 0.58 ± 0.01 | 0.97 ± 0.01 | 0.84 ± 0.01 |
| A w/o correlation | 0.05 ± 0.01 | **0.06 ± 0.00** | 0.09 ± 0.01 | 0.02 ± 0.00 | 0.95 ± 0.02 | 0.46 ± 0.00 |

<div class="row mt">
<div class="box grow">

**Per-seed differences:** A − C0 = −0.22 ± 0.03 (A is lower on every seed); C0 − B0′ = +0.58 ± 0.01.

</div>
<div class="box grow">

Validation and test agree for every method. Selecting on validation picks C0. Statistical error of a TNR on 15,000 windows ≈ 0.004.

</div>
</div>

---

## A12 · B0-patch Sweep: Numbers and Training Curves

<div class="small">

| patch / d_model | tokens | params | val MSE | PCA residual | AUC BBH | AUC SGLF | TNR BBH | TNR SGLF | TNR unseen |
|---|---|---|---|---|---|---|---|---|---|
| 20 / 32 (main) | 10 | 99,592 | 0.00174 | 0.00173 | 0.58±0.01 | 0.45±0.00 | 0.13±0.01 | 0.05±0.00 | **0.09±0.00** |
| 50 / 32 | 4 | 78,340 | 0.434 | 0.434 | 0.96±0.00 | 0.26±0.00 | 0.87±0.00 | 0.00±0.00 | **0.44±0.00** |
| 50 / 16 | 4 | 46,068 | 0.683 | 0.684 | 0.93±0.00 | 0.46±0.01 | 0.78±0.01 | 0.00±0.00 | **0.39±0.00** |
| 50 / 8 | 4 | 29,932 | 0.837 | 0.836 | 0.82±0.02 | 0.56±0.04 | 0.47±0.05 | 0.00±0.00 | **0.24±0.02** |

</div>

<img class="wide mt" src="figs/f_patch_train.png">
<div class="cap">Seeds 0–3; early stopping (patience 10) can stop before epoch 50. PCA residual: per-patch PCA fitted on background training windows.</div>
