"""Slide figures in one consistent style (font, colours, scale).

    python make_slide_figures.py            # reads ./fp/results, ./fp/patch_sweep and ./Dataset (or $DATA)

Every figure is drawn at the same scale: 1 inch of figure = SCALE px on the 1280x720 slide,
so text is the same size on every slide.  Width in px for the slide = figsize width * SCALE.
"""
import json, os, sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FP = HERE / "fp"  # experiment code + results (src/, results/, patch_sweep/)
DATA = Path(os.environ.get("DATA", HERE / "Dataset"))  # set DATA=/path/to/Dataset to override
OUT = HERE / "figs"
sys.path.insert(0, str(FP / "src"))
from make_figures import tnr, known_unseen, roc_key, sd  # noqa: E402

SCALE = 97  # px per inch on the slide (content width 1168 px = 12 in)

NAVY, ORANGE, GREY = "#1f3a68", "#e07b39", "#7f7f7f"
CLS = {"bg": ("background", GREY), "bbh": ("BBH", "#C44E52"), "sglf": ("SGLF", "#4C72B0")}
METHODS = [("B0", "B0 official AE", "#7f7f7f"),
           ("B0patch", "B0-patch", "#8172B2"),
           ("B0p", "B0′ Patch-TF AE", "#64B5CD"),
           ("C0", "C0 correlation", "#55A868"),
           ("A", "A GWAK", ORANGE)]

plt.rcParams.update({
    "font.family": "Inter", "font.size": 13, "axes.titlesize": 14, "axes.titleweight": "bold",
    "axes.labelsize": 13, "legend.fontsize": 11.5, "xtick.labelsize": 11.5, "ytick.labelsize": 11.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
    "axes.titlecolor": NAVY, "figure.dpi": 100, "savefig.dpi": 200,
    "figure.constrained_layout.use": True,
})


def save(fig, name):
    fig.savefig(OUT / name)  # no bbox_inches="tight": keep the exact figsize -> exact scale
    plt.close(fig)
    print(f"{name}: {fig.get_figwidth() * SCALE:.0f}px wide")


def load_raw(n=5000):
    files = {"bg": "background.npz", "bbh": "bbh_for_challenge.npy", "sglf": "sglf_for_challenge.npy"}
    out = {}
    for k, f in files.items():
        a = np.load(DATA / f)
        a = (a["data"] if f.endswith("npz") else a)[:n].astype(np.float32)
        out[k] = a / a.std(axis=-1, keepdims=True)  # (n, 2, 200), as in the official notebook
    return out


def pearson_lag(x, max_shift=40):
    """x: (n, 2, 200) -> (n, 2*max_shift+1) Pearson(H1, -L1) per shift."""
    H, L = x[:, 0], -x[:, 1]
    T = H.shape[1]
    r = []
    for d in range(-max_shift, max_shift + 1):
        h, l = (H[:, d:], L[:, :T - d]) if d >= 0 else (H[:, :T + d], L[:, -d:])
        h = h - h.mean(1, keepdims=True)
        l = l - l.mean(1, keepdims=True)
        r.append((h * l).sum(1) / (np.linalg.norm(h, axis=1) * np.linalg.norm(l, axis=1) + 1e-8))
    return np.stack(r, 1)


def c0_score(raw):
    pm = {k: pearson_lag(v).max(1) for k, v in raw.items()}
    fo = {k: np.abs(np.sum(np.fft.rfft(v[:, 0]) * np.conj(np.fft.rfft(v[:, 1])), -1)) for k, v in raw.items()}
    z = lambda d: {k: (v - d["bg"].mean()) / d["bg"].std() for k, v in d.items()}
    zp, zf = z(pm), z(fo)
    return {k: zp[k] + zf[k] for k in raw}


# ------------------------------------------------------------------ Introduction
def fig_data(raw):
    t = np.arange(200) / 4096 * 1000
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.3), gridspec_kw={"width_ratios": [1, 1, 1, 1.15]})
    for ax, k in zip(axes[:3], CLS):
        ax.plot(t, raw[k][0, 0], c=NAVY, lw=1.1, label="H1")
        ax.plot(t, raw[k][0, 1], c=ORANGE, lw=1.1, alpha=0.85, label="L1")
        ax.set(title=f"{CLS[k][0]} (one window)", xlabel="time [ms]", ylim=(-4, 4))
    axes[0].set_ylabel("strain / std")
    axes[0].legend(loc="lower left", ncol=2, frameon=False)
    f = np.fft.rfftfreq(200, 1 / 4096)
    for k, x in raw.items():
        axes[3].plot(f, np.mean(np.abs(np.fft.rfft(x[:, 0], axis=-1)) ** 2, axis=0), c=CLS[k][1], lw=2,
                     label=CLS[k][0])
    axes[3].axvspan(30, 1500, color="0.92", zorder=0, label="30–1500 Hz band")
    axes[3].set(title="Mean power spectrum (H1)", xlabel="frequency [Hz]", ylabel="|FFT|²")
    axes[3].legend(frameon=False, fontsize=10.5)
    save(fig, "f_data.png")


# ------------------------------------------------------------------ Method
def fig_patch(raw):
    t = np.arange(200)
    x = raw["bbh"][0]
    fig, ax = plt.subplots(figsize=(12, 2.6))
    for p in range(20):
        ax.axvspan(p * 10 - 0.5, p * 10 + 9.5, color=NAVY if p % 2 == 0 else ORANGE, alpha=0.07, lw=0)
        ax.text(p * 10 + 4.5, 4.6, f"{p + 1}", ha="center", fontsize=10.5, color="0.35")
    ax.plot(t, x[0] + 1.6, c=NAVY, lw=1.2, label="H1")
    ax.plot(t, x[1] - 1.6, c=ORANGE, lw=1.2, label="L1")
    ax.set(xlim=(-0.5, 199.5), ylim=(-6, 5.6), yticks=[], xlabel="sample index (4096 Hz)")
    ax.grid(False)
    ax.text(-3, 4.6, "token", ha="right", fontsize=10.5, color="0.35")
    ax.set_title("1 token = 10 samples × 2 detectors (H1 + L1)  →  20 tokens per window", loc="left")
    ax.legend(loc="lower right", ncol=2, frameon=False)
    save(fig, "f_patch.png")


def fig_c0_lag(raw, score):
    lag_ms = np.arange(-40, 41) / 4096 * 1000
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 3.4))
    for k in CLS:
        r = pearson_lag(raw[k][:1])[0]
        a1.plot(lag_ms, r, c=CLS[k][1], lw=2, label=CLS[k][0])
    a1.axhline(0, c="k", lw=0.6)
    a1.set(title="Pearson(H1, −L1) vs time shift (one window each)", xlabel="shift [ms]",
           ylabel="correlation", xlim=(-10, 10))
    a1.legend(frameon=False)
    bins = np.linspace(-4, 24, 85)
    for k in CLS:
        a2.hist(score[k], bins=bins, histtype="step", lw=2,
                weights=np.full(len(score[k]), 1 / (len(score[k]) * (bins[1] - bins[0]))), color=CLS[k][1], label=CLS[k][0])
    a2.set(title="C0 score = z(Pearson) + z(freq. corr.)", xlabel="C0 anomaly score", ylabel="density")
    a2.legend(frameon=False)
    save(fig, "f_c0.png")


# ------------------------------------------------------------------ Results
def fig_metric(score):
    bg, sg = score["bg"], score["bbh"]
    thr = np.percentile(sg, 10)  # TPR = 0.9
    tnr_v = (bg < thr).mean()
    bins = np.linspace(-4, 12, 90)
    fig, ax = plt.subplots(figsize=(5.8, 3.6))
    w = lambda v: np.full(len(v), 1 / (len(v) * (bins[1] - bins[0])))  # true density; tail beyond axis dropped
    ax.hist(bg, bins=bins, weights=w(bg), color=GREY, alpha=0.45, label="background")
    ax.hist(sg, bins=bins, weights=w(sg), color=CLS["bbh"][1], alpha=0.45, label="signal (BBH)")
    ax.axvline(thr, c="k", lw=1.8, ls="--")
    box = dict(boxstyle="round,pad=0.3", fc="white", ec="0.8")
    ax.text(thr + 0.35, 0.27, "threshold τ:\n90 % of signals\nscore above τ", fontsize=11, va="top", bbox=box)
    ax.text(-3.7, 0.27, f"TNR = {tnr_v:.2f}\n= fraction of\nbackground\nbelow τ", fontsize=11, va="top", bbox=box)
    ax.set(title="TNR at TPR = 0.9 (example: C0 on BBH)", xlabel="anomaly score", ylabel="density",
           xlim=(-4, 12), ylim=(0, 0.36))
    ax.legend(frameon=False, loc="upper right")
    save(fig, "f_metric.png")


def fig_recon_err():
    E = np.load(FP / "results" / "recon_err_seed0.npz")
    items = [("B0", "B0 official AE (MSE)"), ("B0patch", "B0-patch (MSE)"),
             ("B0p", "B0′ Patch-TF AE (MAE)"), ("A_AE_bbh", "A: BBH-trained AE (MAE)")]
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.4))
    for ax, (key, title) in zip(axes, items):
        v = {k: E[f"{key}|{k}"] for k in CLS}
        lo, hi = np.percentile(np.concatenate(list(v.values())), [0.1, 99.9])
        bins = np.linspace(lo, hi, 70)
        for k in CLS:
            ax.hist(v[k], bins=bins, histtype="step", lw=1.8, density=True, color=CLS[k][1],
                    label=f"{CLS[k][0]} (med. {np.median(v[k]):.3g})")
        ax.set(title=title, xlabel="reconstruction error", yticks=[])
        ax.ticklabel_format(axis="x", style="sci", scilimits=(-3, 3))
        ax.legend(frameon=False, fontsize=9.5, loc="upper left")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.45)
    axes[0].set_ylabel("density")
    save(fig, "f_recon_err.png")


def fig_roc(runs):
    r0 = runs[0]
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.9))
    for j, sig in enumerate(("bbh", "sglf")):
        for key, label, col in METHODS:
            f, t = r0["roc"][roc_key(key, "unseen", sig)]
            aucs = [tnr(r, key if key != "A" else f"A|unknown_{sig}", sig, "te", "auc") for r in runs]
            for ax in (axes[j], axes[j + 2]):
                ax.plot(f, t, c=col, lw=2, label=f"{label}  {np.mean(aucs):.2f}")
        g = np.logspace(-4, 0, 100)
        for row, ax in enumerate((axes[j], axes[j + 2])):
            ax.plot(g, g, ":", c="0.5", lw=1)
            ax.axhline(0.9, ls="--", c="k", lw=0.7)
            ax.set_title(f"Unseen {CLS[sig][0]}" + (" (log–log)" if row else ""))
            ax.set_xlabel("FPR")
            if row:
                ax.set(xscale="log", yscale="log", xlim=(1e-4, 1), ylim=(1e-3, 1.1))
            else:
                ax.set(xlim=(0, 1), ylim=(0, 1.01))
        axes[j].legend(loc="lower right", frameon=False, fontsize=9, title="AUC", title_fontsize=9.5,
                       handlelength=1.2)
    axes[0].set_ylabel("TPR")
    save(fig, "f_roc.png")


def fig_tnr(runs):
    keys = METHODS + [("A_nocorr", "A without\ncorrelation", "#f2b48a")]
    un = np.array([[known_unseen(r, k, "te")[1] for r in runs] for k, _, _ in keys])
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    x = np.arange(len(keys))
    ax.bar(x, un.mean(1), 0.62, yerr=sd(un), capsize=4, color=[c for _, _, c in keys])
    for i in x:
        ax.text(i, un[i].mean() + sd(un[i])[()] + 0.02, f"{un[i].mean():.2f}", ha="center", fontsize=12,
                fontweight="bold")
    ax.axhline(0.1, ls=":", c="k", lw=1)
    ax.text(-0.35, 0.80, "dotted line: random guess (0.10)", fontsize=10.5, va="top")
    ax.set_xticks(x, [l.replace(" ", "\n", 1) if "\n" not in l else l for _, l, _ in keys], fontsize=10.5)
    ax.set(ylim=(0, 0.85), ylabel="TNR at TPR = 0.9", title="Unseen signal class (test, 3 seeds)")
    ax.grid(axis="x", visible=False)
    save(fig, "f_tnr.png")


# ------------------------------------------------------------------ Results: B0-patch sweep (patch size x d_model)
SWEEP = FP / "patch_sweep" / "out"
CFG = [("patch20_d32", 20, 32, "patch 20, d 32 (main)", "#8172B2"),
       ("patch50_d32", 50, 32, "patch 50, d 32", "#1b5e5a"),
       ("patch50_d16", 50, 16, "patch 50, d 16", "#3d9a8b"),
       ("patch50_d8", 50, 8, "patch 50, d 8", "#8fcfbf")]


def _sweep():
    return json.loads((SWEEP / "summary.json").read_text())


def _patch_pca_residual(raw_bg, patch):
    """Per-patch PCA on background tokens -> residual MSE (fraction of energy lost) for d = 0..patch*2."""
    x = np.swapaxes(raw_bg, 1, 2)                               # (n, 200, 2), as the model sees it
    tok = x.reshape(len(x), 200 // patch, -1).reshape(-1, 2 * patch)
    ev = np.linalg.eigvalsh(np.cov(tok.T))[::-1]
    return np.r_[ev.sum(), ev.sum() - np.cumsum(ev)] / tok.shape[1]


def fig_patch_sweep(raw):
    sw = _sweep()
    fig, ax = plt.subplots(1, 4, figsize=(12, 3.3), gridspec_kw={"width_ratios": [1, 1, 1, 1.1]})
    a = ax[0]
    for patch, ls in ((20, "--"), (50, "-")):
        r = _patch_pca_residual(raw["bg"], patch)
        a.plot(np.arange(len(r)), r, c="0.45", ls=ls, lw=1.6, label=f"PCA: patch {patch}")
    for tag, patch, d, lab, col in CFG:
        v = np.mean([sw[tag]["seeds"][s]["best_val"] for s in sw[tag]["seeds"]])
        a.plot(d, v, "o", ms=9, c=col, mec="k", mew=0.6, zorder=5)
        a.annotate(f"{v:.2f}" if v > 0.01 else f"{v:.3f}", (d, v), xytext=(7, 4), textcoords="offset points",
                   fontsize=10.5)
    a.set(xlim=(0, 100), ylim=(0, 1.02), xlabel="d_model (numbers kept per patch)", ylabel="MSE",
          title="Loss = per-patch PCA residual")
    a.legend(frameon=False, fontsize=10, loc="upper right", handlelength=1.6)
    for j, sig in enumerate(("bbh", "sglf")):
        a = ax[1 + j]
        for tag, patch, d, lab, col in CFG:
            sc = np.load(SWEEP / f"scores_{tag}_seed0.npz")
            y = np.r_[np.zeros(len(sc["bg"])), np.ones(len(sc[sig]))]
            from sklearn.metrics import roc_curve
            f, t, _ = roc_curve(y, np.r_[sc["bg"], sc[sig]])
            aucs = [sw[tag]["seeds"][s]["auc"][sig] for s in sw[tag]["seeds"]]
            a.plot(f, t, c=col, lw=2, label=f"{lab}  {np.mean(aucs):.2f}")
        a.plot([0, 1], [0, 1], ":", c="0.5", lw=1)
        a.axhline(0.9, ls="--", c="k", lw=0.7)
        a.set(xlim=(0, 1), ylim=(0, 1.01), xlabel="FPR", title=f"ROC, {CLS[sig][0]}")
        a.legend(loc="lower right" if sig == "bbh" else "upper left", frameon=False, fontsize=8.8,
                 title="AUC (4 seeds)", title_fontsize=9.5, handlelength=1.2)
    ax[1].set_ylabel("TPR")
    a = ax[3]
    x = np.arange(len(CFG))
    for k, (sig, off) in enumerate((("bbh", -0.2), ("sglf", 0.2))):
        v = np.array([[sw[tag]["seeds"][s]["tnr_at_tpr90"][sig] for s in sw[tag]["seeds"]] for tag, *_ in CFG])
        a.bar(x + off, v.mean(1), 0.38, yerr=v.std(1, ddof=1), capsize=3, color=CLS[sig][1], label=CLS[sig][0])
        for i in x:
            a.text(i + off, v[i].mean() + v[i].std(ddof=1) + 0.02, f"{v[i].mean():.2f}", ha="center", fontsize=9.5)
    a.axhline(0.1, ls=":", c="k", lw=1)
    a.set_xticks(x, ["20 / 32\n(main)", "50 / 32", "50 / 16", "50 / 8"], fontsize=10.5)
    a.set(ylim=(0, 1), ylabel="TNR at TPR = 0.9", xlabel="patch / d_model", title="TNR (test, 4 seeds)")
    a.legend(frameon=False, fontsize=10, loc="upper right")
    a.grid(axis="x", visible=False)
    save(fig, "f_patch_sweep.png")


def fig_patch_hist():
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.0))
    for ax, (tag, patch, d, lab, col) in zip(axes, CFG):
        sc = np.load(SWEEP / f"scores_{tag}_seed0.npz")
        lo, hi = np.percentile(np.concatenate([sc[k] for k in CLS]), [0.1, 99.9])
        bins = np.linspace(lo, hi, 70)
        for k in CLS:
            ax.hist(sc[k], bins=bins, histtype="step", lw=1.8, density=True, color=CLS[k][1],
                    label=f"{CLS[k][0]} (med. {np.median(sc[k]):.3g})")
        ax.set(title=lab, xlabel="reconstruction error", yticks=[])
        ax.ticklabel_format(axis="x", style="sci", scilimits=(-3, 3))
        ax.legend(frameon=False, fontsize=9.5, loc="upper left")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.45)
    axes[0].set_ylabel("density")
    save(fig, "f_patch_hist.png")


def fig_patch_train():
    sw = _sweep()
    fig, axes = plt.subplots(1, 4, figsize=(12, 2.7))
    for ax, (tag, patch, d, lab, col) in zip(axes, CFG):
        for i, s in enumerate(sorted(sw[tag]["seeds"])):
            h = np.array(sw[tag]["seeds"][s]["hist"])
            ep = np.arange(1, len(h) + 1)
            ax.plot(ep, h[:, 0], c=[NAVY, ORANGE, "#55A868", "#C44E52"][i], lw=1.4, label=f"seed {s}")
            ax.plot(ep, h[:, 1], c=[NAVY, ORANGE, "#55A868", "#C44E52"][i], lw=1.2, ls="--")
        if patch == 20:
            ax.set_yscale("log")
        ax.set(title=lab, xlabel="epoch")
    axes[0].set_ylabel("MSE (solid: train, dashed: val)")
    axes[-1].legend(frameon=False, fontsize=10)
    save(fig, "f_patch_train.png")


# ------------------------------------------------------------------ Appendix
def fig_train(r0):
    items = [("B0", "B0 (MSE)"), ("B0patch", "B0-patch (MSE)"), ("B0p", "B0′ (MAE)"),
             ("A_AE_bg", "A: background AE"), ("A_AE_bbh", "A: BBH AE"), ("A_AE_sglf", "A: SGLF AE")]
    fig, axes = plt.subplots(2, 3, figsize=(12, 5.2))
    for ax, (key, title) in zip(axes.flat, items):
        h = np.array(r0["history"][key])
        ep = np.arange(1, len(h) + 1)
        ax.plot(ep, h[:, 0], c=NAVY, lw=1.8, label="train")
        ax.plot(ep, h[:, 1], c=ORANGE, lw=1.8, ls="--", label="validation")
        ax.axvline(int(np.argmin(h[:, 1])) + 1, c="0.6", lw=0.9)
        if key in ("B0", "B0patch"):
            ax.set_yscale("log")
        else:
            ax.axhline(np.sqrt(2 / np.pi), c="#C44E52", lw=1, ls=":", label="output 0 (MAE 0.80)")
        ax.set(title=title)
    for ax in axes[1]:
        ax.set_xlabel("epoch")
    axes[0, 2].legend(frameon=False, fontsize=10)
    axes[1, 0].legend(frameon=False, fontsize=10)
    save(fig, "f_train.png")


def fig_b0_identity(runs):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 3.6))
    for r, c in zip(runs, [NAVY, ORANGE, "#55A868"]):
        h = np.array(r["history"]["B0"])
        a1.plot(np.arange(1, len(h) + 1), h[:, 1], c=c, lw=2, label=f"seed {r['seed']}")
        f, t = r["roc"]["B0|bbh"]
        a2.plot(f, t, c=c, lw=2, label=f"seed {r['seed']}: val MSE {r['train']['B0']['best_val']:.0e}, "
                                       f"AUC {tnr(r, 'B0', 'bbh', 'te', 'auc'):.2f}")
    a1.set(yscale="log", xlabel="epoch", ylabel="validation MSE", title="B0 loss → identity function")
    a1.legend(frameon=False)
    g = np.logspace(-4, 0, 50)
    a2.plot(g, g, ":", c="0.5")
    a2.set(xscale="log", yscale="log", xlim=(1e-4, 1), ylim=(1e-4, 1.1), xlabel="FPR", ylabel="TPR",
           title="B0 ROC on BBH: depends on where training stops")
    a2.legend(frameon=False, fontsize=10.5, loc="lower right")
    save(fig, "f_b0_identity.png")


def fig_recon_examples(r0):
    x = np.array(r0["examples"])
    t = np.arange(200) / 4096 * 1000
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.0), sharey=True)
    for ax, (key, title) in zip(axes, [("B0", "B0"), ("B0patch", "B0-patch"), ("B0p", "B0′ Patch-TF AE"),
                                       ("A_AE_bbh", "A: BBH AE")]):
        ax.plot(t, x[1, :, 0], c="0.65", lw=1.2, label="input (BBH, H1)")
        ax.plot(t, np.array(r0["recon"][key])[1, :, 0], c="#C44E52", lw=1.4, label="reconstruction")
        ax.set(title=title, xlabel="time [ms]")
    axes[0].set_ylabel("strain / std")
    axes[0].legend(frameon=False, fontsize=10, loc="lower left")
    save(fig, "f_recon_examples.png")


def fig_svm(runs):
    W = [r["svm_coef"]["A|known"] for r in runs]
    cols = list(W[0])
    v = np.array([[w[c] for c in cols] for w in W])
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.bar(range(len(cols)), v.mean(0), yerr=sd(v.T), capsize=3,
           color=["#55A868" if m > 0 else "#C44E52" for m in v.mean(0)])
    ax.axhline(0, c="k", lw=0.8)
    lab = {"bg_freq_H": "bg AE\nH1", "bg_freq_L": "bg AE\nL1", "bbh_freq_H": "BBH AE\nH1",
           "bbh_freq_L": "BBH AE\nL1", "sglf_freq_H": "SGLF AE\nH1", "sglf_freq_L": "SGLF AE\nL1",
           "freq_corr_HL": "freq.\ncorr.", "pearson": "Pearson"}
    ax.set_xticks(range(len(cols)), [lab.get(c, c) for c in cols], fontsize=10.5)
    ax.set(ylabel="SVM weight", title="A (seen signals): + pushes toward 'signal'")
    ax.grid(axis="x", visible=False)
    save(fig, "f_svm.png")


# ------------------------------------------------------------------ Anomaly-detection concepts (Gaussian toy, as in the handout)
def _Phi(x):
    from math import erf
    return 0.5 * (1 + np.vectorize(erf)(np.asarray(x) / np.sqrt(2)))


def _pdf(x, m=0.0):
    return np.exp(-(x - m) ** 2 / 2) / np.sqrt(2 * np.pi)


Z90 = 1.2815516  # Phi^-1(0.9)


def fig_ad_scores():
    mu, x = 2.0, np.linspace(-4, 6, 600)
    thr = mu - Z90  # threshold giving TPR = 0.9
    fig, ax = plt.subplots(figsize=(5.8, 3.7))
    ax.plot(x, _pdf(x), c=GREY, lw=2, label="background  s ~ N(0, 1)")
    ax.plot(x, _pdf(x, mu), c=CLS["bbh"][1], lw=2, label=f"signal  s ~ N({mu:g}, 1)")
    ax.fill_between(x, _pdf(x, mu), where=x > thr, color=CLS["bbh"][1], alpha=0.25, lw=0)
    ax.fill_between(x, _pdf(x), where=x > thr, color=GREY, alpha=0.55, lw=0)
    ax.axvline(thr, c="k", ls="--", lw=1.5)
    fpr = 1 - _Phi(thr)
    ax.text(thr + 0.08, 0.465, "threshold τ", fontsize=11.5)
    ax.text(thr + 0.08, 0.44, "flag  s > τ  →", fontsize=10.5, va="top")
    ax.text(2.9, 0.11, "TP\n(TPR = 0.90)", color=CLS["bbh"][1], fontsize=11.5, ha="center", fontweight="bold")
    ax.text(1.35, 0.045, f"FP\n({fpr:.2f})", color="0.25", fontsize=11, ha="center", fontweight="bold")
    ax.text(-0.9, 0.09, f"TN\n(TNR = {1 - fpr:.2f})", color="0.25", fontsize=11.5, ha="center", fontweight="bold")
    ax.text(-0.2, 0.012, "FN", color=CLS["bbh"][1], fontsize=11, ha="center", fontweight="bold")
    ax.set(title="Toy model: one threshold → one (FPR, TPR)", xlabel="anomaly score s", ylabel="density",
           ylim=(0, 0.62), xlim=(-4, 6))
    ax.legend(frameon=False, loc="upper left", fontsize=10.5)
    save(fig, "f_ad_scores.png")


def fig_ad_roc():
    ts = np.linspace(-8, 9, 800)
    fig, ax = plt.subplots(figsize=(5.8, 3.7))
    for m, c in ((0, GREY), (1, "#64B5CD"), (2, CLS["bbh"][1]), (3, NAVY)):
        a = ax.plot(1 - _Phi(ts), 1 - _Phi(ts - m), c=c, lw=2,
                    label=f"μ = {m}:  AUC = {_Phi(m / np.sqrt(2)):.2f}")
        if m == 2:
            ax.fill_between(1 - _Phi(ts), 1 - _Phi(ts - m), color=c, alpha=0.08, lw=0)
    ax.axhline(0.9, c="k", ls=":", lw=1)
    f2 = 1 - _Phi(2 - Z90)
    ax.plot(f2, 0.9, "o", c=CLS["bbh"][1], ms=7, zorder=5)
    ax.annotate(f"μ = 2, TPR = 0.9:\nFPR = {f2:.2f} → TNR = {1 - f2:.2f}", (f2, 0.9), xytext=(0.36, 0.52),
                fontsize=10.5, arrowprops=dict(arrowstyle="->", lw=1))
    ax.plot(0.9, 0.9, "o", c=GREY, ms=6, zorder=5)
    ax.text(0.88, 0.80, "random: TNR = 0.10", fontsize=10, ha="right", color="0.35")
    ax.set(title="ROC: sweep τ from high to low", xlabel="FPR (background flagged)",
           ylabel="TPR (signal caught)", xlim=(0, 1), ylim=(0, 1.01))
    ax.legend(frameon=False, loc="lower right", fontsize=10)
    save(fig, "f_ad_roc.png")


# ------------------------------------------------------------------ Method: toy figures for Transformer / tokens
def _toy_window(seed=3):
    rng = np.random.default_rng(seed)
    t = np.arange(200)
    sg = 3.2 * np.exp(-((t - 125) / 9.0) ** 2) * np.sin(2 * np.pi * (t - 125) / 14.0)
    h1 = rng.normal(0, 1, 200) + sg
    l1 = rng.normal(0, 1, 200) - np.roll(sg, 3)  # L1 roughly sign-flipped and shifted
    return np.stack([h1, l1])  # (2, 200)


def fig_transformer_toy():
    rng = np.random.default_rng(1)
    n = 12
    X = rng.normal(0, 0.35, (n, 2))
    sig = [3, 4, 8, 9]
    X[sig] = np.array([1.5, -1.4]) + rng.normal(0, 0.08, (4, 2))
    red = CLS["bbh"][1]
    fig, ax = plt.subplots(1, 3, figsize=(12, 2.95), gridspec_kw={"width_ratios": [1.3, 1, 1]})
    a = ax[0]
    for i, (x, y) in enumerate(X):
        c = red if i in sig else GREY
        a.annotate("", (x, y), (0, 0), arrowprops=dict(arrowstyle="->", color=c, lw=1.6))
        a.text(x * 1.12 + 0.04, y * 1.12, str(i + 1), fontsize=9.5, color=c, ha="center", va="center")
    a.plot([], [], c=red, lw=2, label="signal token")
    a.plot([], [], c=GREY, lw=2, label="noise token")
    a.legend(frameon=False, fontsize=9.5, loc="upper right")
    a.set(title="(a) 12 toy tokens xᵢ = (H1, L1)", xlabel="H1 value", ylabel="L1 value", xlim=(-1.2, 2.6),
          ylim=(-2.1, 1.3), aspect="equal")
    for a, f, t in [(ax[1], "mha.png", "(b) Multi-head attention (MHA)"),
                    (ax[2], "ffn.png", "(c) Feed-forward network (FFN)")]:
        a.imshow(plt.imread(HERE / "images" / f))
        a.set_title(t)
        a.axis("off")
    save(fig, "f_transformer_toy.png")


def fig_tokens():
    w = _toy_window()
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.2), gridspec_kw={"width_ratios": [1.7, 0.75, 1]})
    a = ax[0]
    for p in range(10):
        a.axvspan(p * 20 - 0.5, p * 20 + 19.5, color=NAVY if p % 2 == 0 else ORANGE, alpha=0.07, lw=0)
    a.plot(w[0] + 2.5, c=NAVY, lw=1.1, label="H1")
    a.plot(w[1] - 2.5, c=ORANGE, lw=1.1, label="L1")
    a.set(title="Toy window: 200 samples × 2 detectors", xlabel="sample index", yticks=[], xlim=(-0.5, 199.5))
    a.grid(False)
    a.annotate("signal", (125, 6.3), ha="center", fontsize=10.5, color=CLS["bbh"][1])
    a.legend(frameon=False, loc="lower left", ncol=2, fontsize=10)
    v = 3.0
    a = ax[1]
    a.imshow(w[:, 110:140], cmap="RdBu_r", vmin=-v, vmax=v, aspect="auto")
    a.set_yticks([0, 1], ["H1", "L1"])
    a.set_xticks([0, 10, 20, 29], ["111", "121", "131", "140"], fontsize=9.5)
    a.set(title="B0: 1 token = 1 sample", xlabel="token (tokens 111–140 of 200)")
    a.grid(False)
    a = ax[2]
    P = np.concatenate([w[0].reshape(10, 20).T, w[1].reshape(10, 20).T])  # (40 numbers, 10 tokens)
    im = a.imshow(P, cmap="RdBu_r", vmin=-v, vmax=v, aspect="auto")
    a.axhline(19.5, c="k", lw=1)
    a.set_yticks([9.5, 29.5], ["H1\n20 pts", "L1\n20 pts"])
    a.set_xticks(range(10), [str(i + 1) for i in range(10)], fontsize=9.5)
    a.set(title="B0-patch: 1 token = 1 patch", xlabel="token (all 10)")
    a.grid(False)
    fig.colorbar(im, ax=a, fraction=0.05, pad=0.03, label="strain / std")
    save(fig, "f_tokens.png")


def fig_c0_half(raw):
    lag_ms = np.arange(-40, 41) / 4096 * 1000
    fig, a1 = plt.subplots(figsize=(5.8, 3.0))
    for k in CLS:
        a1.plot(lag_ms, pearson_lag(raw[k][:1])[0], c=CLS[k][1], lw=2, label=CLS[k][0])
    a1.axhline(0, c="k", lw=0.6)
    a1.set(title="Pearson(H1, −L1) vs time shift", xlabel="shift δ [ms]", ylabel="correlation", xlim=(-10, 10))
    a1.legend(frameon=False, fontsize=10, ncol=3, loc="lower left")
    save(fig, "f_c0_half.png")


def fig_relu():
    z = np.linspace(-2.2, 2.2, 200)
    fig, ax = plt.subplots(figsize=(3.9, 2.75))
    ax.plot(z, z, ":", c=GREY, lw=1.5, label="linear: g(z) = z")
    ax.plot(z, np.maximum(0, z), c=NAVY, lw=2.5, label="ReLU(z) = max(0, z)")
    for zz, c in ((1, ORANGE), (-1, ORANGE), (0, CLS["bbh"][1])):
        ax.plot(zz, max(0, zz), "o", c=c, ms=7, zorder=5)
    ax.annotate("ReLU(1) = 1", (1, 1), xytext=(1.05, 0.35), fontsize=10)
    ax.annotate("ReLU(−1) = 0", (-1, 0), xytext=(-2.1, 0.35), fontsize=10)
    ax.annotate("ReLU(1 + (−1)) = 0", (0, 0), xytext=(-0.6, -1.0), fontsize=10, color=CLS["bbh"][1],
                arrowprops=dict(arrowstyle="->", lw=1, color=CLS["bbh"][1]))
    ax.set(title="ReLU is not linear", xlabel="z", xlim=(-2.2, 2.2), ylim=(-1.4, 2.2))
    ax.legend(frameon=False, fontsize=9.5, loc="upper left")
    save(fig, "f_relu.png")


def _toy_tokens():
    rng = np.random.default_rng(1)
    X = rng.normal(0, 0.35, (12, 2))
    sig = [3, 4, 8, 9]
    X[sig] = np.array([1.5, -1.4]) + rng.normal(0, 0.08, (4, 2))
    return X, sig


def fig_attn_small():
    X, sig = _toy_tokens()
    n, red = len(X), CLS["bbh"][1]
    fig, ax = plt.subplots(1, 2, figsize=(6.0, 2.75), gridspec_kw={"width_ratios": [1, 1.1]})
    a = ax[0]
    for i, (x, y) in enumerate(X):
        c = red if i in sig else GREY
        a.annotate("", (x, y), (0, 0), arrowprops=dict(arrowstyle="->", color=c, lw=1.4))
    a.plot([], [], c=red, lw=2, label="signal token")
    a.plot([], [], c=GREY, lw=2, label="noise token")
    a.legend(frameon=False, fontsize=9, loc="upper right", handlelength=1.2)
    a.set(xlim=(-1.2, 2.6), ylim=(-2.1, 1.4), aspect="equal")
    a.set_title("(a) 12 toy tokens", fontsize=12)
    a.set_xlabel("H1", fontsize=11)
    a.set_ylabel("L1", fontsize=11)
    a.tick_params(labelsize=9.5)
    a = ax[1]
    S = 1.6 * X @ X.T / np.sqrt(2)
    A = np.exp(S - S.max(1, keepdims=True))
    A /= A.sum(1, keepdims=True)
    im = a.imshow(A, cmap="Blues", vmin=0, vmax=A.max())
    ticks = [str(i + 1) for i in range(n)]
    a.set_xticks(range(n), ticks, fontsize=8)
    a.set_yticks(range(n), ticks, fontsize=8)
    for lab in a.get_xticklabels() + a.get_yticklabels():
        if int(lab.get_text()) - 1 in sig:
            lab.set_color(red)
            lab.set_fontweight("bold")
    a.set_title("(b) attention aᵢⱼ", fontsize=12)
    a.set_xlabel("key j", fontsize=11)
    a.set_ylabel("query i", fontsize=11)
    a.grid(False)
    cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=8.5)
    save(fig, "f_attn_small.png")


def fig_ffn_small():
    x = np.linspace(-3, 3, 400)
    W1, b1 = np.array([1.0, -1.2, 0.8, 1.5]), np.array([0.5, 0.3, -1.0, -2.0])
    W2, b2 = np.array([0.8, 0.7, -1.1, 1.3]), -0.4
    H = np.maximum(0, np.outer(x, W1) + b1)
    fig, a = plt.subplots(figsize=(5.0, 2.9))
    for k in range(4):
        a.plot(x, W2[k] * H[:, k], c=GREY, lw=1, alpha=0.7, label="one hidden unit (ReLU)" if k == 0 else None)
    a.plot(x, H @ W2 + b2, c=NAVY, lw=2.5, label="FFN(x) = sum of hidden units")
    a.plot(x, x, ":", c=ORANGE, lw=1.5, label="a linear map, for comparison")
    a.set(title="FFN on one token (1-d toy, 4 hidden units)", xlabel="token value x", ylabel="FFN(x)", ylim=(-3, 4.8))
    a.legend(frameon=False, fontsize=9.5, loc="upper left")
    save(fig, "f_ffn_small.png")


def fig_heads():
    rng = np.random.default_rng(4)
    n, red, blue = 12, CLS["bbh"][1], CLS["sglf"][1]
    X = rng.normal(0, 0.3, (n, 2))
    coinc, single = [2, 3], [7, 8]
    X[coinc] = np.array([1.4, -1.4]) + rng.normal(0, 0.08, (2, 2))   # in both detectors, L1 sign-flipped
    X[single] = np.array([1.5, 0.0]) + rng.normal(0, 0.08, (2, 2))   # loud in H1 only
    fig, ax = plt.subplots(1, 3, figsize=(12, 2.35), gridspec_kw={"width_ratios": [1, 1, 1]})
    a = ax[0]
    for i, (x, y) in enumerate(X):
        c = red if i in coinc else blue if i in single else GREY
        a.annotate("", (x, y), (0, 0), arrowprops=dict(arrowstyle="->", color=c, lw=1.5))
        a.text(x * 1.13 + 0.05, y * 1.13, str(i + 1), fontsize=9, color=c, ha="center", va="center")
    for u, c, lab in (((1, -1), red, "head 1 direction (H1 − L1)"), ((1, 1), blue, "head 2 direction (H1 + L1)")):
        u = np.array(u) / np.sqrt(2)
        a.plot([-1.6 * u[0], 2.3 * u[0]], [-1.6 * u[1], 2.3 * u[1]], ls="--", c=c, lw=1, alpha=0.7, label=lab)
    a.set(title="(a) tokens and head directions", xlabel="H1", ylabel="L1", xlim=(-1.2, 2.4), ylim=(-2.0, 1.7),
          aspect="equal")
    a.legend(frameon=False, fontsize=8.5, loc="upper left")
    for j, (u, cmap, title) in enumerate((((1, -1), "Reds", "(b) head 1: H1 vs −L1 (in both detectors)"),
                                           ((1, 1), "Blues", "(c) head 2: H1 + L1 (single detector)"))):
        u = np.array(u) / np.sqrt(2)
        pr = X @ u
        S = 3.0 * np.outer(pr, pr) / np.sqrt(2)  # q_i = k_i = sqrt(3) (u . x_i) u
        A = np.exp(S - S.max(1, keepdims=True))
        A /= A.sum(1, keepdims=True)
        a = ax[j + 1]
        im = a.imshow(A, cmap=cmap, vmin=0, vmax=A.max())
        t = [str(i + 1) for i in range(n)]
        a.set_xticks(range(n), t, fontsize=8.5)
        a.set_yticks(range(n), t, fontsize=8.5)
        for lab in a.get_xticklabels() + a.get_yticklabels():
            k = int(lab.get_text()) - 1
            if k in coinc:
                lab.set_color(red); lab.set_fontweight("bold")
            if k in single:
                lab.set_color(blue); lab.set_fontweight("bold")
        a.set(title=title, xlabel="key j", ylabel="query i")
        a.title.set_fontsize(12)
        a.grid(False)
        fig.colorbar(im, ax=a, fraction=0.046, pad=0.03).ax.tick_params(labelsize=8.5)
    save(fig, "f_heads.png")


def main():
    OUT.mkdir(exist_ok=True)
    runs = sorted((json.loads(p.read_text()) for p in (FP / "results").glob("results_seed*.json")),
                  key=lambda r: r["seed"])
    raw = load_raw()
    score = c0_score(raw)
    fig_data(raw)
    fig_patch(raw)
    fig_c0_lag(raw, score)
    fig_metric(score)
    fig_recon_err()
    fig_roc(runs)
    fig_tnr(runs)
    fig_patch_sweep(raw)
    fig_patch_hist()
    fig_patch_train()
    fig_train(runs[0])
    fig_b0_identity(runs)
    fig_recon_examples(runs[0])
    fig_svm(runs)
    fig_ad_scores()
    fig_ad_roc()
    fig_transformer_toy()
    fig_tokens()
    fig_c0_half(raw)
    fig_relu()
    fig_attn_small()
    fig_ffn_small()
    fig_heads()


if __name__ == "__main__":
    main()
