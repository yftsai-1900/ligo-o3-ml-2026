"""Read results/results_seed*.json -> results/tables.md and figures/*.png.

    python src/make_figures.py [--data-dir ../Dataset] [--results results]
"""
import argparse, json
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
M = "tnr@tpr=0.9"
plt.rcParams.update({"figure.constrained_layout.use": True, "font.size": 12, "axes.titlesize": 12,
                     "figure.dpi": 150, "savefig.bbox": "tight"})

# key, label, colour, background only?
METHODS = [("B0", "B0 official AE", "0.5", True),
           ("B0patch", "B0-patch", "#8172B2", True),
           ("B0p", "B0' Patch-TF AE", "#64B5CD", True),
           ("C0", "C0 correlation", "#55A868", True),
           ("A", "A GWAK", "#DD8452", False)]
COLAB_AUC = 0.531  # BBH ROC printed in the output of the official notebook (HDR_Challenge_LIGO.ipynb)


# --------------------------------------------------------------------------- helpers
def tnr(run, name, sig, split, metric=M):
    return run["metrics"][name][f"{sig}_{split}"][metric]


def known_unseen(run, key, split, metric=M):
    """(seen, unseen) for one method and seed, averaged over BBH and SGLF.
    Background-only methods never see a signal, so seen = unseen."""
    if key not in ("A", "A_nocorr"):
        v = np.mean([tnr(run, key, s, split, metric) for s in ("bbh", "sglf")])
        return v, v
    kn = np.mean([tnr(run, f"{key}|known", s, split, metric) for s in ("bbh", "sglf")])
    un = np.mean([tnr(run, f"{key}|unknown_{s}", s, split, metric) for s in ("bbh", "sglf")])
    return kn, un


def unseen_per_signal(run, key, sig, split="te", metric=M):
    return tnr(run, key if key not in ("A", "A_nocorr") else f"{key}|unknown_{sig}", sig, split, metric)


def roc_key(key, scen, sig):
    if key in ("A", "A_nocorr"):
        return f"{key}|{'known' if scen == 'known' else 'unknown_' + sig}|{sig}"
    return f"{key}|{sig}"


def ms(a, d=2):
    a = np.asarray(a, float)
    return f"{a.mean():.{d}f} ± {a.std(ddof=1):.{d}f}" if len(a) > 1 else f"{a.mean():.{d}f}"


def sd(a):
    a = np.asarray(a, float)
    return a.std(-1, ddof=1) if a.shape[-1] > 1 else np.zeros(a.shape[:-1])


# --------------------------------------------------------------------------- tables
def tables(runs, out):
    L = [f"seeds: {[r['seed'] for r in runs]}; TNR @ TPR = 0.9; mean ± std over seeds\n",
         "## Table 1: main results\n",
         "| method | val unseen | **test unseen** | test BBH | test SGLF | test seen | test AUC unseen |",
         "|---|---|---|---|---|---|---|"]
    for key, label, _, bg in METHODS + [("A_nocorr", "A without correlation (ablation)", None, False)]:
        v = [known_unseen(r, key, "val")[1] for r in runs]
        t = np.array([known_unseen(r, key, "te") for r in runs])
        b = [unseen_per_signal(r, key, "bbh") for r in runs]
        s = [unseen_per_signal(r, key, "sglf") for r in runs]
        a = [known_unseen(r, key, "te", "auc")[1] for r in runs]
        L.append(f"| {label} | {ms(v, 3)} | **{ms(t[:, 1], 3)}** | {ms(b, 3)} | {ms(s, 3)} | "
                 f"{'—' if bg else ms(t[:, 0], 3)} | {ms(a, 3)} |")
    L += ["\n## Table 2: training (per seed)\n", "| model | seed | params | epochs | best val loss | time (s) |",
          "|---|---|---|---|---|---|"]
    for r in runs:
        for k, v in r["train"].items():
            L.append(f"| {k} | {r['seed']} | {v['params']:,} | {v['epochs_run']} | {v['best_val']:.3e} | "
                     f"{v['train_time_s']:.0f} |")
    L += ["\n## Table 3: official model (B0, B0-patch) per seed\n",
          "| model | seed | best val MSE | test unseen TNR | test AUC (BBH / SGLF) |", "|---|---|---|---|---|"]
    for key in ("B0", "B0patch"):
        for r in runs:
            L.append(f"| {key} | {r['seed']} | {r['train'][key]['best_val']:.1e} | {known_unseen(r, key, 'te')[1]:.3f} | "
                     f"{tnr(r, key, 'bbh', 'te', 'auc'):.3f} / {tnr(r, key, 'sglf', 'te', 'auc'):.3f} |")
    L += ["\n## Table 4: A, linear SVM weights (seen-signal scenario)\n", "| feature | weight |", "|---|---|"]
    W = [r["svm_coef"]["A|known"] for r in runs]
    for f in W[0]:
        L.append(f"| {f} | {ms([w[f] for w in W])} |")
    (out / "tables.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


# --------------------------------------------------------------------------- figures
def fig_data(data_dir):
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from run_experiment import FILES
    raw = {k: (np.load(Path(data_dir) / f)["data"] if f.endswith("npz") else np.load(Path(data_dir) / f))[:3000]
           for k, f in FILES.items()}
    names = {"bg": "background", "bbh": "BBH", "sglf": "SG 64-512 Hz"}
    col = {"bg": "#4C72B0", "bbh": "#DD8452", "sglf": "#55A868"}
    t = np.arange(200) / 4096 * 1000
    fig, axes = plt.subplots(1, 4, figsize=(16, 3.4))
    for ax, k in zip(axes[:3], raw):
        x = raw[k][0] / raw[k][0].std(axis=-1, keepdims=True)
        ax.plot(t, x[0], c="#4C72B0", lw=1, label="H1")
        ax.plot(t, x[1], c="#C44E52", lw=1, alpha=0.8, label="L1")
        ax.set_title(f"{names[k]} (one example)")
        ax.set_xlabel("time [ms]")
    axes[0].set_ylabel("strain / std")
    axes[0].legend(fontsize=9)
    f = np.fft.rfftfreq(200, 1 / 4096)
    for k, x in raw.items():
        x = x / x.std(axis=-1, keepdims=True)
        axes[3].plot(f, np.mean(np.abs(np.fft.rfft(x[:, 0], axis=-1)) ** 2, axis=0), c=col[k], lw=2, label=names[k])
    axes[3].axvspan(30, 1500, color="0.9", zorder=0)
    axes[3].set(xlabel="frequency [Hz]", ylabel="mean |FFT|$^2$ (H1)", title="Spectrum: whitened, 30-1500 Hz")
    axes[3].legend(fontsize=9)
    fig.savefig(FIG / "data_examples.png")
    plt.close(fig)


def fig_b0(runs):
    """B0 learns the identity; how far it gets depends on the seed, and so does its ROC."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.3))
    for r, c in zip(runs, ["C0", "C1", "C2", "C3", "C4"]):
        h = np.array(r["history"]["B0"])
        a1.plot(np.arange(1, len(h) + 1), h[:, 1], c=c, lw=2, label=f"seed {r['seed']}")
        f, t = r["roc"]["B0|bbh"]
        a2.plot(f, t, c=c, lw=2, label=f"seed {r['seed']}: best val MSE {r['train']['B0']['best_val']:.0e}, "
                                       f"AUC {tnr(r, 'B0', 'bbh', 'te', 'auc'):.2f}")
    a1.set(yscale="log", xlabel="epoch", ylabel="validation MSE (background)",
           title="B0 validation loss: towards the identity function")
    a1.legend()
    a1.grid(alpha=0.3, which="both")
    g = np.logspace(-4, 0, 50)
    a2.plot(g, g, "--", c="0.6", label=f"random (official notebook output: AUC {COLAB_AUC:.2f})")
    a2.set(xscale="log", yscale="log", xlim=(1e-4, 1), ylim=(1e-4, 1.1), xlabel="false positive rate",
           ylabel="true positive rate", title="B0 ROC, test signal BBH (official-notebook axes)")
    a2.legend(fontsize=8, loc="lower right")
    a2.grid(alpha=0.3, which="both")
    fig.savefig(FIG / "b0_identity.png")
    plt.close(fig)


def fig_bars(runs):
    keys = [m[0] for m in METHODS]
    kn = np.array([[known_unseen(r, k, "te")[0] for r in runs] for k in keys])
    un = np.array([[known_unseen(r, k, "te")[1] for r in runs] for k in keys])
    x = np.arange(len(keys))
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    ax.bar(x - 0.2, kn.mean(1), 0.4, yerr=sd(kn), capsize=3, color="0.7", label="signal class seen in training")
    ax.bar(x + 0.2, un.mean(1), 0.4, yerr=sd(un), capsize=3, color="#4C72B0", label="signal class unseen (main metric)")
    for i in range(len(keys)):
        ax.text(x[i] + 0.2, un[i].mean() + sd(un[i]) + 0.02, f"{un[i].mean():.2f}", ha="center", fontsize=10)
    ax.set_xticks(x, [m[1] for m in METHODS])
    ax.axvline(3.5, c="0.5", lw=1, ls="--")
    ax.text(1.5, 1.06, "trained on background only", ha="center", fontsize=10, color="0.3")
    ax.text(4.0, 1.06, "uses seen signals", ha="center", fontsize=10, color="0.3")
    ax.axhline(0.1, ls=":", c="k", lw=1)
    ax.text(4.45, 0.115, "random guess", fontsize=9, ha="right")
    ax.set(ylim=(0, 1.13), ylabel="TNR at TPR = 0.9 (test)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.93), fontsize=9)
    fig.savefig(FIG / "tnr_bars.png")
    plt.close(fig)


def fig_roc(runs):
    """Row 1: linear axes (legend = AUC, mean +- std over seeds).  Row 2: log-log axes (low false-alarm region).
    Curves: seed 0."""
    r0 = runs[0]
    panels = [("known", ("bbh", "sglf"), "Test signal: BBH + SGLF\n(A fitted with both signals)"),
              ("unseen", ("bbh",), "Test signal: BBH\n(A fitted with SGLF only; others: background only)"),
              ("unseen", ("sglf",), "Test signal: SGLF\n(A fitted with BBH only; others: background only)")]
    fig, axes = plt.subplots(2, 3, figsize=(15, 9.5))
    for j, (scen, sigs, title) in enumerate(panels):
        for key, label, col, bg in METHODS:
            if scen == "known" and bg:
                continue  # background-only methods have no 'seen' scenario
            if scen == "known":
                aucs = [np.mean([tnr(r, "A|known", s, "te", "auc") for s in sigs]) for r in runs]
            else:
                aucs = [tnr(r, key if bg else f"A|unknown_{sigs[0]}", sigs[0], "te", "auc") for r in runs]
            for i, s in enumerate(sigs):
                f, t = r0["roc"][roc_key(key, scen, s)]
                lab = f"{label}  AUC {np.mean(aucs):.2f}±{sd(aucs):.2f}" if i == 0 else None
                for ax in axes[:, j]:
                    ax.plot(f, t, c=col, lw=2, ls="-" if i == 0 else "--", label=lab)
        for row, ax in enumerate(axes[:, j]):
            g = np.logspace(-4, 0, 200)
            ax.plot(g, g, ":", c="0.5", lw=1)
            ax.axhline(0.9, ls=":", c="k", lw=0.8)
            ax.grid(alpha=0.3, which="both")
            if row == 0:
                ax.set(xlim=(0, 1), ylim=(0, 1.01), title=title)
                ax.legend(loc="lower right", fontsize=9)
            else:
                ax.set(xscale="log", yscale="log", xlim=(1e-4, 1), ylim=(1e-4, 1.1),
                       xlabel="FPR (background wrongly flagged)")
    axes[0, 0].text(0.3, 0.45, "solid: BBH\ndashed: SGLF", fontsize=10)
    axes[0, 0].set_ylabel("TPR (signal caught)")
    axes[1, 0].set_ylabel("TPR (signal caught)")
    fig.savefig(FIG / "roc.png")
    plt.close(fig)


def fig_coef(runs):
    W = [r["svm_coef"]["A|known"] for r in runs]
    cols = list(W[0])
    v = np.array([[w[c] for c in cols] for w in W])
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.bar(range(len(cols)), v.mean(0), yerr=sd(v.T), capsize=3,
           color=["#55A868" if x > 0 else "#C44E52" for x in v.mean(0)])
    ax.axhline(0, c="k", lw=0.8)
    ax.set_xticks(range(len(cols)), [c.replace("_", "\n", 1) for c in cols], fontsize=9)
    ax.set(ylabel="linear SVM weight\n(standardised features)",
           title="A (GWAK), seen signals: positive weight = pushes toward 'signal'")
    fig.savefig(FIG / "svm_coefficients.png")
    plt.close(fig)


def fig_recon(r0):
    x = np.array(r0["examples"])
    t = np.arange(200) / 4096 * 1000
    fig, axes = plt.subplots(1, 4, figsize=(17, 3.4), sharey=True)
    for ax, (key, title) in zip(axes, [("B0", "B0 official AE (x + inputs shortcut)"),
                                       ("B0patch", "B0-patch (same, patch tokens)"),
                                       ("B0p", "B0' Patch-TF AE (background)"),
                                       ("A_AE_bbh", "A: BBH autoencoder")]):
        ax.plot(t, x[1, :, 0], c="0.6", lw=1.2, label="input (BBH, H1)")
        ax.plot(t, np.array(r0["recon"][key])[1, :, 0], c="#C44E52", lw=1.5, label="reconstruction")
        ax.set(title=title, xlabel="time [ms]")
    axes[0].set_ylabel("strain / std")
    axes[0].legend(fontsize=9, loc="lower left")
    fig.savefig(FIG / "reconstructions.png")
    plt.close(fig)


def fig_recon_error(res):
    """Histogram of per-window test reconstruction error (each model's training loss), seed 0."""
    f = res / "recon_err_seed0.npz"
    if not f.exists():
        print("skip recon_error.png: run run_experiment.py first (no recon_err_seed0.npz)")
        return
    E = np.load(f)
    items = [("B0", "B0 official AE (MSE)"), ("B0patch", "B0-patch (MSE)"),
             ("B0p", "B0' Patch-TF AE, background (MAE)"), ("A_AE_bg", "A: background AE (MAE)"),
             ("A_AE_bbh", "A: BBH AE (MAE)"), ("A_AE_sglf", "A: SGLF AE (MAE)")]
    cls = [("bg", "background", "0.45"), ("bbh", "BBH", "#C44E52"), ("sglf", "SGLF", "#4C72B0")]
    fig, axes = plt.subplots(2, 3, figsize=(16, 8.5))
    for ax, (key, title) in zip(axes.flat, items):
        v = {k: E[f"{key}|{k}"] for k, _, _ in cls}
        allv = np.concatenate(list(v.values()))
        lo, hi = np.percentile(allv, [0.05, 99.95])
        bins = np.linspace(lo, hi, 80)
        for k, lab, col in cls:
            ax.hist(v[k], bins=bins, histtype="step", lw=1.8, color=col, density=True,
                    label=f"{lab}  median {np.median(v[k]):.3g}")
        ax.set(title=title, xlabel="reconstruction error per window")
        ax.ticklabel_format(axis="x", style="sci", scilimits=(-3, 3))
        ax.legend(fontsize=9)
        ax.grid(alpha=0.3)
    axes[0, 0].set_ylabel("density")
    axes[1, 0].set_ylabel("density")
    fig.savefig(FIG / "recon_error.png")
    plt.close(fig)


def fig_train_curves(r0):
    items = [("B0", "B0 official AE (MSE)"), ("B0patch", "B0-patch (MSE)"),
             ("B0p", "B0' Patch-TF AE, background (MAE)"),
             ("A_AE_bg", "A: background AE, Dense (MAE)"), ("A_AE_bbh", "A: BBH AE, LSTM (MAE)"),
             ("A_AE_sglf", "A: SGLF AE, LSTM (MAE)")]
    fig, axes = plt.subplots(2, 4, figsize=(18, 7.5))
    for ax, (key, title) in zip(axes.flat, items):
        h = np.array(r0["history"][key])
        ep = np.arange(1, len(h) + 1)
        ax.plot(ep, h[:, 0], c="#4C72B0", lw=1.8, label="train")
        ax.plot(ep, h[:, 1], c="#DD8452", lw=1.8, ls="--", label="validation")
        ax.axvline(int(np.argmin(h[:, 1])) + 1, c="0.5", lw=0.8)
        if key in ("B0", "B0patch"):
            ax.set_yscale("log")
        else:  # windows are std-normalised: always predicting 0 gives MAE = sqrt(2/pi) = 0.80
            ax.axhline(np.sqrt(2 / np.pi), c="#C44E52", lw=1, ls=":")
        ax.set(title=title, xlabel="epoch")
        ax.grid(alpha=0.3)
    axes[0, 0].set_ylabel("loss per sample")
    axes[1, 0].set_ylabel("loss per sample")
    axes[1, 3].axis("off")
    axes[1, 2].axis("off")
    axes[1, 2].text(0, 0.5, "solid: training loss (dropout on)\ndashed: validation loss\n"
                    "grey line: best epoch (weights kept)\nred dotted: loss of always outputting 0\n\n"
                    f"early stopping: patience 10\nseed {r0['seed']}", fontsize=11, va="center")
    fig.savefig(FIG / "train_curves.png")
    plt.close(fig)


def main():
    global FIG
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(ROOT.parent / "Dataset"))
    ap.add_argument("--results", default=str(ROOT / "results"))
    ap.add_argument("--fig-dir", default=str(FIG))
    args = ap.parse_args()
    FIG = Path(args.fig_dir)
    res = Path(args.results)
    runs = sorted((json.loads(p.read_text()) for p in res.glob("results_seed*.json")), key=lambda r: r["seed"])
    FIG.mkdir(exist_ok=True)
    tables(runs, res)
    fig_data(args.data_dir)
    fig_b0(runs)
    fig_bars(runs)
    fig_roc(runs)
    fig_coef(runs)
    fig_recon(runs[0])
    fig_train_curves(runs[0])
    fig_recon_error(res)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
