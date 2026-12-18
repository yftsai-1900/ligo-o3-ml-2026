"""Appendix sweep: B0-patch (models.OfficialPatchAE) for several patch sizes and d_model.

Same model and training as B0-patch in src/run_experiment.py (official notebook settings: MSE, Adam lr 1e-4,
batch 32, max 50 epochs, early stopping patience 10 keeping the best weights; train_ae is reused).
Same data, split and normalisation.  Seeds 0, 1, 2, 3.  Score = per-window MSE on the test split.

    python patch_sweep/sweep.py --data-dir ../../Dataset --grid 20:32,50:32,50:16,50:8 --seeds 0,1,2,3
Output: patch_sweep/out/<tag>.png, out/summary.json, out/scores_<tag>_seed<N>.npz
"""
import argparse, json, sys, time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from models import OfficialPatchAE, n_params                       # noqa: E402
from run_experiment import make_splits, set_seed, train_ae, DEV     # noqa: E402


@torch.no_grad()
def mse_per_window(model, x, bs=4096):
    model.eval()
    out = []
    for i in range(0, len(x), bs):
        xb = torch.from_numpy(x[i:i + bs]).to(DEV)
        out.append(((model(xb) - xb) ** 2).mean(dim=(1, 2)).cpu().numpy())
    return np.concatenate(out)


def plot(tag, title, runs, path):
    """runs: {seed: dict(s=scores, hist=..., auc=...)}.  ROC/history: all seeds; histogram: first seed."""
    fig, ax = plt.subplots(1, 4, figsize=(28, 5.5))
    names = {"bbh": "Black Hole Binary Merger (BBH)", "sglf": "Stellar Mergers (SGLF)"}
    seeds = list(runs)
    for a, k in zip(ax[:2], ("bbh", "sglf")):
        for sd in seeds:
            s = runs[sd]["s"]
            y = np.r_[np.zeros(len(s["bg"])), np.ones(len(s[k]))]
            fpr, tpr, _ = roc_curve(y, np.r_[s["bg"], s[k]])
            a.plot(fpr, tpr, label=f"seed {sd} (auc = {100 * runs[sd]['auc'][k]:.1f}%)")
        v = np.array([runs[sd]["auc"][k] for sd in seeds])
        a.plot([0, 1], [0, 1], "--", color="0.7")
        a.set(title=f"ROC for {names[k]}: AUC {100 * v.mean():.1f} ± {100 * v.std(ddof=1) if len(v) > 1 else 0:.1f}%",
              xlabel="False Positive Rate", ylabel="True Positive Rate")
        a.grid(alpha=0.5); a.legend(loc="lower right")
    s = runs[seeds[0]]["s"]
    lo, hi = min(v.min() for v in s.values()), max(v.max() for v in s.values())
    bins = np.linspace(lo, hi, 150)
    for k, lab in (("bg", "Background"), ("bbh", "BBH Signal"), ("sglf", "SGLF Signal")):
        ax[2].hist(s[k], bins=bins, density=True, alpha=0.3, label=lab)
    ax[2].set(yscale="log", title=f"Score: {tag}, seed {seeds[0]}", xlabel="Reconstruction Error (MSE)",
              ylabel="Density")
    ax[2].legend()
    for i, sd in enumerate(seeds):
        h = np.array(runs[sd]["hist"])
        ax[3].plot(h[:, 0], color=f"C{i}", label=f"train, seed {sd}")
        ax[3].plot(h[:, 1], color=f"C{i}", ls="--", label=f"val, seed {sd}")
    ax[3].set(title="Training History", xlabel="Epochs", ylabel="Loss (MSE)"); ax[3].legend(ncol=2, fontsize=8)
    fig.suptitle(title, fontsize=14)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def tnr_at_tpr(s_bg, s_sig, tpr_target=0.9):
    thr = np.quantile(s_sig, 1 - tpr_target)   # 90 % of signals score above thr
    return float((s_bg < thr).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="../Dataset")
    ap.add_argument("--grid", default="20:32,50:8,50:16,50:32", help="patch:d_model,...")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--seeds", default="0,1,2,3")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-plot", action="store_true", help="skip the per-config png (e.g. when only adding scores)")
    args = ap.parse_args()
    out = HERE / "out"; out.mkdir(exist_ok=True)

    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    t0 = time.time()
    S = make_splits(args.data_dir)
    print(f"data loaded ({time.time() - t0:.0f}s), device={DEV}", flush=True)
    x_tr, x_va = S["bg"]["tr"], S["bg"]["va"]
    if args.quick:
        x_tr, args.epochs = x_tr[:3000], 2

    out_json = out / ("summary_quick.json" if args.quick else "summary.json")
    summary = json.load(open(out_json)) if out_json.exists() else {}
    seeds = [int(x) for x in args.seeds.split(",")]
    for item in args.grid.split(","):
        p, d = map(int, item.split(":"))
        tag = f"patch{p}_d{d}"
        runs = {}
        for sd in seeds:
            set_seed(sd)
            m = OfficialPatchAE(patch=p, d_model=d)
            print(f"\n=== {tag} seed {sd}: {m.n} tokens, {n_params(m):,} params ===", flush=True)
            info, hist = train_ae(m, x_tr, x_va, loss="mse", lr=1e-4, bs=32, epochs=args.epochs, tag=f"{tag} s{sd}")
            t_train = info["train_time_s"]
            s = {k: mse_per_window(m, S[k]["te"]) for k in ("bg", "bbh", "sglf")}
            aucs, tnrs = {}, {}
            for k in ("bbh", "sglf"):
                y = np.r_[np.zeros(len(s["bg"])), np.ones(len(s[k]))]
                fpr, tpr, _ = roc_curve(y, np.r_[s["bg"], s[k]])
                aucs[k], tnrs[k] = float(auc(fpr, tpr)), tnr_at_tpr(s["bg"], s[k])
            runs[sd] = dict(s=s, hist=hist, auc=aucs)
            np.savez_compressed(out / f"scores_{tag}_seed{sd}.npz", **s)   # per-window test MSE, for the slide figures
            summary.setdefault(tag, {"patch": p, "d_model": d, "params": n_params(m), "seeds": {}})
            summary[tag]["seeds"][str(sd)] = dict(train_time_s=t_train, epochs_run=info["epochs_run"],
                                                  best_val=info["best_val"], auc=aucs, tnr_at_tpr90=tnrs, hist=hist)
            print(f"  {tag} seed {sd}: AUC bbh {aucs['bbh']:.3f} sglf {aucs['sglf']:.3f} | "
                  f"TNR@TPR0.9 bbh {tnrs['bbh']:.3f} sglf {tnrs['sglf']:.3f} | {t_train:.0f}s", flush=True)
            json.dump(summary, open(out_json, "w"), indent=1)
        title = (f"Patch Size: {p}, d_model: {d}, num_heads: 2, ff_dim: 64, Seeds: {args.seeds}  "
                 "(test split)")
        if not args.no_plot:
            plot(tag, title, runs, out / f"{tag}.png")
        print(f"  DONE {tag} -> {out / (tag + '.png')}", flush=True)


if __name__ == "__main__":
    main()
