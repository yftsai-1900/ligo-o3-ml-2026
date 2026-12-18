# ligo-o3-ml

This is our first-stage attempt to find anomalies in LIGO O3 data with machine learning.

We work on the [HDR ML Challenge: Gravitational Wave Anomaly Detection](https://www.codabench.org/competitions/2626/) (Codabench). Each sample is a 50 ms window of whitened strain from the two LIGO detectors, H1 (Hanford) and L1 (Livingston): 200 time samples × 2 detectors at 4096 Hz. Our models are fit on background (detector noise) only, and must flag windows that contain a signal, such as a binary black hole merger (BBH) or a low-frequency sine-Gaussian burst (SGLF), as anomalous without having seen that signal during training.

## Requirements

- [uv](https://docs.astral.sh/uv/), which manages the Python version and packages. `uv sync` installs Python 3.11 and the packages listed in `pyproject.toml`.
- Python packages, installed by `uv sync`:
  - numpy, scipy, pandas, scikit-learn, matplotlib (used by the Isolation Forest notebook)
  - gwpy, gwosc, h5py, torch (GWOSC data access and later work)
- TensorFlow / Keras, only for the autoencoder notebook `HDR_Challenge_LIGO.ipynb`. It is not in `pyproject.toml` yet: run that notebook on Google Colab, or add TensorFlow with `uv add tensorflow` after agreeing with the team (see [AGENTS.md](AGENTS.md)).
- The challenge data (about 960 MB). On the challenge page, go to **Files**, download `Dataset.zip`, unzip it, and put the three files in `Datasets/`:

  ```
  Datasets/
  ├── background.npz          # 100,000 background windows, array key 'data'
  ├── bbh_for_challenge.npy   # 100,000 windows with BBH signals
  └── sglf_for_challenge.npy  # 100,000 windows with sine-Gaussian signals
  ```

  `Datasets/` is in `.gitignore`. Never commit it: each file is about 320 MB, above GitHub's 100 MB limit.

Check the [installation notes](#installation) for more details on how to install the project.

## Installation

1. **Install uv.**

   - macOS / Linux:
     ```
     curl -LsSf https://astral.sh/uv/install.sh | sh
     ```
   - Windows (PowerShell):
     ```
     powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
     ```

2. **Clone the repository** with GitHub Desktop (File → Clone repository), VS Code, or the terminal:
   ```
   git clone https://github.com/yftsai-1900/ligo-o3-ml-2026.git
   ```

3. **Create the environment.** In the project folder, run:
   ```
   uv sync
   ```
   uv downloads Python 3.11 and installs the packages in `pyproject.toml` (torch makes the first run slow).
   The repository has no `uv.lock` yet. The first person to run `uv sync` creates it and should commit it; after that, everyone who runs `uv sync` gets exactly the same package versions.

4. **Download the challenge data** into `Datasets/` as described in [Requirements](#requirements).

5. **Strip notebook outputs automatically** (once per person):
   ```
   uv run nbstripout --install
   ```

6. **Check the environment:**
   ```
   uv run python -c "import numpy, pandas, scipy, sklearn, matplotlib; print('OK')"
   ```
   If it prints `OK`, the installation worked. (Once `tests/` exists, use `uv run pytest` instead.)

## Usage

Start Jupyter from the project folder:

```bash
uv sync
uv run jupyter lab
```

| Notebook | What it does |
| --- | --- |
| `forest/isolation_forest_anomaly.ipynb` | Isolation Forest on 29 time-shift-invariant features per window: band powers in six bands from 20 to 1500 Hz, crest factor, kurtosis, spectral centroid, patch energies, and H1–L1 cross-correlation. Includes non-ML baselines, a feature-group ablation, a hyperparameter sweep, a seed check, a single test-set evaluation, and leave-one-class-out tests. |
| `HDR_Challenge_LIGO.ipynb` | The official challenge starter: a Transformer autoencoder that scores each window by its reconstruction error. |

**Isolation Forest.** Open the notebook and run all cells. Everything it writes goes to `forest/outputs/`, which git ignores:

- figures (`*.png`)
- `results.csv` (validation) and `test_results.csv` (test)
- `run_info.json` (seed, feature list, chosen hyperparameters, package versions)
- `iforest_model.joblib` (the trained pipeline)

Features are cached in `forest/outputs/cache/`; remove that folder after changing the feature code. The notebook also defines `IsolationForestModel`, which has the same `fit / predict / save / load` interface as the challenge's `Model` class. `predict` returns a score where larger means more anomalous.

Current test-set results for the Isolation Forest with all features (20,000 background and 50,000 signal windows per class; ± is the bootstrap standard error):

| Model | Signal | TNR @ TPR = 0.9 | AUC |
| --- | --- | --- | --- |
| two-sided | BBH | 0.985 ± 0.001 | 0.993 |
| two-sided | SGLF | 0.980 ± 0.001 | 0.988 |
| one-sided | BBH | 0.760 ± 0.005 | 0.928 |
| one-sided | SGLF | 0.595 ± 0.006 | 0.893 |

TNR @ TPR = 0.9 means: set the threshold so that 90% of signal windows are flagged, then report the fraction of background windows that still pass as normal.

> **Caveat.** The noise in the signal files differs from the background file: at 150–600 Hz the BBH file has only about 0.7× (H1) and 0.3× (L1) of the background power. The two-sided model also flags windows that are too quiet, so part of its score comes from this difference rather than from the signal. The one-sided model clamps the amplitude features at the background median, so only excess power counts; it gives the more physically credible numbers.

These numbers were produced with Python 3.13 outside the uv environment (versions are recorded in `run_info.json`); rerunning in the uv Python 3.11 environment may give slightly different values.

**Transformer autoencoder.** Open `HDR_Challenge_LIGO.ipynb` in Google Colab (or locally after installing TensorFlow), put the data in place as described above, and run all cells. Checkpoints are saved as `.keras` files.

For more details, check the [getting started guide](#daily-workflow).

## Optional: GWOSC Data

To study O3 data beyond the challenge set, download it from GWOSC into `data/`. Example:

```python
from gwosc.datasets import event_gps
from gwpy.timeseries import TimeSeries

gps = event_gps("GW190521")  # an O3a event
strain = TimeSeries.fetch_open_data("H1", gps - 16, gps + 16, sample_rate=4096)
strain.write("data/GW190521_H1_4096.hdf5")
```

## Project Structure

Files currently in the repository:

```
ligo-o3-ml/
├── pyproject.toml                  package list and tool settings
├── uv.lock                         locked package versions (created by the first uv sync; do not edit by hand)
├── README.md
├── AGENTS.md                       rules for AI coding assistants
├── HDR_Challenge_LIGO.ipynb        official Transformer autoencoder starter
├── forest/
│   ├── isolation_forest_anomaly.ipynb   Isolation Forest analysis
│   └── outputs/                    figures, tables, models and feature cache from the notebook (not in Git)
├── References/                     reference papers and course material
└── Datasets/                       challenge data (not in Git)
```

[AGENTS.md](AGENTS.md) plans the following folders. **They do not exist yet**; use them when the code is reorganized:

```
├── src/ligo_o3_ml/     shared library (data loading, preprocessing, models, evaluation)
├── scripts/            runnable scripts
├── notebooks/          exploratory notebooks
├── tests/              tests
├── data/               GWOSC and other data (not in Git)
└── models/             models and checkpoints (not in Git)
```

Once `src/ligo_o3_ml/` exists, put every function used by two or more files there. It can then be imported from anywhere:

```python
from ligo_o3_ml.module_name import function_name
```

## Daily Workflow

| Task | Command |
| --- | --- |
| Sync the environment after pulling from GitHub | `git pull`, then `uv sync` |
| Start Jupyter | `uv run jupyter lab` |
| Run a Python script | `uv run python your_script.py` |
| Add a package (discuss with the team first) | `uv add package-name` |
| Format and lint the code | `uv run ruff format .` and `uv run ruff check .` |
| Run the tests (once `tests/` exists) | `uv run pytest` |

Adding a package changes both `pyproject.toml` and `uv.lock`; commit both files.

## Collaboration Rules

1. **Pull** before you start, then run `uv sync`.
2. Open a new branch for each task, e.g. `feature/whitening`.
3. When done, push and open a Pull Request; another teammate reviews it before it is merged into `main`.
4. Never modify `main` directly.
5. Never commit `.env`, data files (including `Datasets/`), or model files.

## AI Coding Assistants

All AI assistants must follow the rules in [AGENTS.md](AGENTS.md). Cursor, Copilot and Codex read this file automatically. Claude Code reads `CLAUDE.md` instead, which the repository does not have yet; to add it, create `CLAUDE.md` in the project root containing the single line `@AGENTS.md`, and Claude Code will read AGENTS.md as well.

## Useful Resources

- [Challenge page on Codabench](https://www.codabench.org/competitions/2626/): data, rules, and submission format.
- R. Raikman et al., "GWAK: gravitational-wave anomalous knowledge with recurrent autoencoders," *Mach. Learn.: Sci. Technol.* **5**, 025020 (2024). [arXiv:2309.11537](https://arxiv.org/abs/2309.11537), [code](https://github.com/ML4GW/gwak). A copy is in `References/`.
- F. T. Liu, K. M. Ting, and Z.-H. Zhou, "Isolation Forest," *IEEE ICDM* (2008): the original algorithm.
- [scikit-learn `IsolationForest`](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)
- [GWOSC](https://gwosc.org): open data from LIGO, Virgo, and KAGRA.
- [uv documentation](https://docs.astral.sh/uv/)
- [AGENTS.md](AGENTS.md): rules for AI coding assistants in this repo.
