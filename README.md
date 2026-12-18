# Anomaly detection in LIGO O3 data — final project (report v3)

Team Magic Conch. Code, results and slides for our final presentation on the
[HDR Challenge](https://www.codabench.org/competitions/2626/) (Codabench 2626): find anomalous
gravitational-wave signals in 50 ms windows of LIGO O3a data. Our starting point is the GWAK paper
(Raikman et al., *Mach. Learn.: Sci. Technol.* 5 025020, 2024).

The slides are `slides.pdf` (source: `slides.md`, built with Marp). All result tables are in
`fp/results/tables.md`.

## Methods

| | Method | Trained on | Anomaly score | Test TNR @ TPR = 0.9 (unseen class) |
|---|---|---|---|---|
| B0 | Transformer autoencoder from the official Colab notebook | background | reconstruction MSE | 0.187 ± 0.094 |
| B0-patch | Same model, but one token = a patch of 20 samples × 2 detectors, embedded with Dense(32) | background | reconstruction MSE | 0.090 ± 0.002 |
| B0′ | Our patch-Transformer autoencoder (8-dim bottleneck, no skip connection) | background | reconstruction MAE | 0.125 ± 0.013 |
| C0 | H1–L1 correlation (Pearson + frequency domain), no neural network | background (mean and std only) | sum of two z-scores | 0.704 ± 0.000 |
| A | GWAK: one autoencoder per class + linear SVM | background + seen signal class | SVM output | 0.484 ± 0.028 |

Mean ± std over seeds 0, 1, 2.

## Layout

```
run_all.sh               runs everything (see below)
requirements.txt
slides.md                Marp source of the slides (.marprc.yml: Marp settings)
slides.pdf, slides.html
make_slide_figures.py    draws figs/*.png for the slides
figs/                    slide figures
images/                  images not produced by code (LIGO diagram, attention/FFN sketches, title background)
fp/
  src/models.py          all autoencoder architectures
  src/run_experiment.py  trains and evaluates every method for one seed -> results/results_seed{N}.json
  src/make_figures.py    tables and report figures from all seeds -> results/tables.md, figures/
  results/               per-seed results (json), reconstruction errors (npz), training logs
  figures/               figures for the written report
  patch_sweep/           appendix A12: B0-patch with different patch sizes and d_model
Dataset/                 challenge data, not in git (see below)
```

The results of every run are committed (each file is under 1 MB), so the figures and slides can be
rebuilt without retraining. Model weights are not saved; retraining with the same seeds gives them back.

## Software

These are the versions the committed results were produced with:

| | Version |
|---|---|
| OS | Ubuntu 26.04.1 LTS |
| Python | 3.13.9 (Anaconda, conda 25.11.1) |
| PyTorch | 2.11.0+cu128 (CUDA 12.8, cuDNN 9.19.0) |
| NumPy | 2.3.5 |
| SciPy | 1.16.3 |
| scikit-learn | 1.7.2 |
| Matplotlib | 3.10.6 |
| Pillow | 12.0.0 |
| Node.js | 22.22.1 |
| Marp CLI | 4.4.1 (marp-core 4.3.1) |
| Fonts | Inter 4.1, Noto Sans CJK TC 20240730 |
| GPU | NVIDIA GeForce GTX 1660, 6 GB (driver 595.99.02) |

```bash
pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
# only needed for the slides:
npm install -g @marp-team/marp-cli@4.4.1
sudo apt install fonts-inter fonts-noto-cjk
```

Without the Inter and Noto CJK fonts, Matplotlib uses its default font. The figures then look
slightly different, but the numbers are the same.

## Data

This is the same data the official Colab notebook trains on (`Datasets.zip` from the challenge's
*Files* tab, about 500 MB zipped). It can be downloaded directly:

```bash
curl -L -o Datasets.zip "https://www.codabench.org/datasets/download/e703ab84-4444-4972-9ef7-1ebd0fc09c88/"
unzip Datasets.zip -d Dataset -x '__MACOSX/*'
```

If the link stops working, download it by hand from
https://www.codabench.org/competitions/2626/ → Files. The data can also live somewhere else; set
`DATA=/path/to/Dataset` in that case.

| File | Shape | Content |
|---|---|---|
| `background.npz` | (100000, 2, 200) | detector noise only (H1, L1; 50 ms at 4096 Hz, whitened and band-passed) |
| `bbh_for_challenge.npy` | (100000, 2, 200) | noise + binary black hole merger signals |
| `sglf_for_challenge.npy` | (100000, 2, 200) | noise + low-frequency sine-Gaussian signals (64–512 Hz) |

`sha256sum Dataset/*` should give:

```
5e7c99756f94d84803ea98271a6e70448034947b84a769b928359a8bf94bc821  background.npz
c200826ecb4e5238fb5b122309794c584db577377623cb95e7466173f059a8dd  bbh_for_challenge.npy
d52862382a80ff6d330d08fb8b83d1cce6899a93f4d42b273764c7ae6eaa6eb5  sglf_for_challenge.npy
```

## Reproducing the results

`run_all.sh` has five steps. `STEPS` picks which ones to run (default: all).

| Step | What it does | Output | Time on a GTX 1660 |
|---|---|---|---|
| 1 | train and evaluate all methods for seeds 0, 1, 2 | `fp/results/` | 15–25 min per seed |
| 2 | tables and report figures | `fp/results/tables.md`, `fp/figures/` | < 1 min |
| 3 | B0-patch sweep, 4 settings × 4 seeds | `fp/patch_sweep/out/` | about 35 min |
| 4 | slide figures | `figs/` | < 1 min |
| 5 | slides (skipped if `marp` is not installed) | `slides.pdf`, `slides.html` | < 1 min |

Rebuild the tables, figures and slides from the committed results (no GPU needed):

```bash
STEPS="2 4 5" ./run_all.sh
```

Run everything from scratch (about 2 hours):

```bash
./run_all.sh
PY=/path/to/python ./run_all.sh    # to use a specific interpreter
```

Single steps:

```bash
python fp/src/run_experiment.py --data-dir Dataset --seed 0
python fp/src/run_experiment.py --data-dir Dataset --seed 0 --methods B0patch   # rerun some methods only
python fp/src/make_figures.py --data-dir Dataset
(cd fp && python patch_sweep/sweep.py --data-dir ../Dataset --grid 20:32,50:32,50:16,50:8 --seeds 0,1,2,3)
python make_slide_figures.py
marp slides.md --pdf --allow-local-files -o slides.pdf
```

For a quick test, `run_experiment.py --quick` trains for 2 epochs on 3000 windows. Give it its own
`--out-dir`, otherwise it writes into `fp/results/`. Likewise, `sweep.py --quick` overwrites the
files in `fp/patch_sweep/out/`, so run it on a copy.

### Splits and seeds

- Each class (100 000 windows) is split once with seed 42: 60% autoencoder training, 10% early
  stopping, 10% for the C0 statistics and the SVM fit, 5% validation, 15% test. All numbers above are
  on the test split.
- Seeds 0, 1 and 2 are set again right before each model is built, so a model's result does not
  depend on which models ran before it. This is why `--methods` can rerun a subset.
- cuDNN runs in deterministic mode. With the same GPU and the versions above, the numbers come out
  identical. Other hardware or library versions can change the autoencoder results slightly. C0 has
  no randomness.
- The metric is the true negative rate at a 90% true positive rate (required by the course); AUC is
  also reported.

## Use of AI tools

Claude Code helped write the experiment code, plotting scripts and first drafts of the slides. All
numbers come from running the code in this folder and were checked by the team.

## References

1. R. Raikman, E. A. Moreno, E. Govorkova, E. J. Marx, A. Gunny, W. Benoit, D. Chatterjee, R. Omer,
   M. Saleem, D. S. Rankin, M. W. Coughlin, P. C. Harris and E. Katsavounidis, "GWAK:
   gravitational-wave anomalous knowledge with recurrent autoencoders", *Mach. Learn.: Sci. Technol.*
   **5**, 025020 (2024). https://doi.org/10.1088/2632-2153/ad3a31
2. HDR Challenge: anomaly detection in LIGO O3 data, Codabench competition 2626 (data and the official
   Colab notebook). https://www.codabench.org/competitions/2626/
3. B. F. Schutz, *A First Course in General Relativity*, 2nd ed. (Cambridge University Press, 2009).
   Source of the interferometer figure in the slides.
