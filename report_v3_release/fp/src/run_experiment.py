"""Train and evaluate the four methods for ONE seed; write results/results_seed{N}.json.

    python src/run_experiment.py --data-dir ../Dataset --seed 0

Methods
    B0   official Transformer AE (challenge notebook)  background only   score = reconstruction MSE
    B0-patch  same model and training, one token = one patch of 20 time steps -> Dense(32)   score = reconstruction MSE
    B0'  Patch-Transformer AE (ours)                    background only   score = reconstruction MAE
    C0   H1-L1 correlation, no neural network            background only   score = z(Pearson) + z(freq. corr.)
    A    GWAK: one AE per class + linear SVM             background + seen signals

Randomness
    split seed 42 (fixed): which windows go to which split -- identical for every run.
    --seed N: set right before every model (weights init, dropout, mini-batch order) and for the SVM,
              so a model's result does not depend on which other models ran before it.
    C0 has no randomness at all.

Splits, per class (100 000 windows each):
    tr  60 %  autoencoder training
    va  10 %  autoencoder early stopping
    fit 10 %  background statistics for C0 / fitting the linear SVM of A
    val  5 %  validation metrics
    te  15 %  test metrics (reported)
"""
import argparse, json, random, time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_curve, auc
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from models import OfficialTransformerAE, OfficialPatchAE, PatchTransformerAE, DenseAE, LSTMAE, n_params

DEV = "cuda" if torch.cuda.is_available() else "cpu"
SPLITS, FRACS = ("tr", "va", "fit", "val", "te"), (0.60, 0.10, 0.10, 0.05, 0.15)
SIGNALS = ("bbh", "sglf")
FILES = {"bg": "background.npz", "bbh": "bbh_for_challenge.npy", "sglf": "sglf_for_challenge.npy"}


# --------------------------------------------------------------------------- data
def load_and_normalize(path):
    """As in the official notebook: each window and detector divided by its std; output (N, 200, 2)."""
    arr = np.load(path)
    if isinstance(arr, np.lib.npyio.NpzFile):
        arr = arr["data"]
    arr = arr.astype(np.float32)
    arr = arr / np.std(arr, axis=-1, keepdims=True)
    return np.swapaxes(arr, 1, 2).copy()


def make_splits(data_dir):
    rng = np.random.default_rng(42)  # split seed: fixed for all runs
    S = {}
    for k, f in FILES.items():
        x = load_and_normalize(Path(data_dir) / f)
        idx = rng.permutation(len(x))
        cuts = np.cumsum([int(fr * len(x)) for fr in FRACS[:-1]])
        S[k] = {name: x[i] for name, i in zip(SPLITS, np.split(idx, cuts))}
    return S


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


# --------------------------------------------------------------------------- autoencoder training
def train_ae(model, x_tr, x_va, loss, lr, bs, epochs, patience=10, tag="", log=print):
    """Adam, mini-batches; early stopping on the validation loss, keeps the best weights."""
    model.to(DEV)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    lf = F.l1_loss if loss == "mae" else F.mse_loss
    xt = torch.from_numpy(x_tr).to(DEV)
    best, best_state, bad, hist, t0 = float("inf"), None, 0, [], time.time()
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(len(xt), device=DEV)
        tot = 0.0
        for i in range(0, len(xt), bs):
            xb = xt[perm[i:i + bs]]
            opt.zero_grad(set_to_none=True)
            l = lf(model(xb), xb)
            l.backward()
            opt.step()
            tot += l.item() * len(xb)
        va = float(np.mean(recon_error(model, x_va, loss)))
        hist.append((tot / len(xt), va))
        if va < best:
            best, bad = va, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
        if ep % 10 == 0:
            log(f"  [{tag}] epoch {ep + 1:3d}  train {hist[-1][0]:.4e}  val {va:.4e}  ({time.time() - t0:.0f}s)")
        if bad >= patience:
            break
    model.load_state_dict(best_state)
    info = dict(epochs_run=len(hist), best_val=best, train_time_s=time.time() - t0, params=n_params(model))
    log(f"  [{tag}] done: {info['epochs_run']} epochs, best val {best:.4e}, {info['train_time_s']:.0f}s")
    return info, hist


@torch.no_grad()
def reconstruct(model, x, bs=4096):
    model.eval()
    return np.concatenate([model(torch.from_numpy(x[i:i + bs]).to(DEV)).cpu().numpy()
                           for i in range(0, len(x), bs)])


def recon_error(model, x, loss):
    r = reconstruct(model, x)
    e = np.abs(r - x) if loss == "mae" else (r - x) ** 2
    return e.mean(axis=(1, 2))


# --------------------------------------------------------------------------- features
def freq_overlap(a, b):
    """|sum_f FFT(a) * conj(FFT(b))|  (GWAK paper sec. 3.4)."""
    A, B = np.fft.rfft(a, axis=-1), np.fft.rfft(b, axis=-1)
    return np.abs(np.sum(A * np.conj(B), axis=-1))


@torch.no_grad()
def pearson_max(x, max_shift=40):
    """Max over time shifts |d| <= 40 samples (10 ms) of the Pearson correlation of H1 and -L1 (sec. 3.5)."""
    H = torch.from_numpy(x[:, :, 0]).to(DEV)
    L = -torch.from_numpy(x[:, :, 1]).to(DEV)
    T = H.shape[1]
    best = torch.full((H.shape[0],), -2.0, device=DEV)
    for d in range(-max_shift, max_shift + 1):
        h, l = (H[:, d:], L[:, :T - d]) if d >= 0 else (H[:, :T + d], L[:, -d:])
        h = h - h.mean(1, keepdim=True)
        l = l - l.mean(1, keepdim=True)
        best = torch.maximum(best, (h * l).sum(1) / (h.norm(dim=1) * l.norm(dim=1) + 1e-8))
    return best.cpu().numpy()


def correlation_features(x):
    return {"freq_corr_HL": freq_overlap(x[:, :, 0], x[:, :, 1]), "pearson": pearson_max(x)}


def ae_features(model, x, cls):
    r = reconstruct(model, x)
    return {f"{cls}_freq_H": freq_overlap(x[:, :, 0], r[:, :, 0]),
            f"{cls}_freq_L": freq_overlap(x[:, :, 1], r[:, :, 1])}


# --------------------------------------------------------------------------- metrics
def metrics(s_bg, s_sig):
    """Scores: larger = more signal-like.  TNR @ TPR = 0.9 is the course metric."""
    y = np.r_[np.zeros(len(s_bg)), np.ones(len(s_sig))]
    fpr, tpr, _ = roc_curve(y, np.r_[s_bg, s_sig])
    grid = np.logspace(-4, 0, 400)
    return ({"auc": float(auc(fpr, tpr)), "tnr@tpr=0.9": float(1 - np.interp(0.9, tpr, fpr))},
            [grid.tolist(), np.interp(grid, fpr, tpr).tolist()])


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parents[1] / "results"))
    ap.add_argument("--quick", action="store_true", help="smoke test: 2 epochs, 3000 training windows")
    ap.add_argument("--methods", default="B0,B0patch,B0p,C0,A",
                    help="comma list; a subset is merged into an existing results_seed{N}.json")
    args = ap.parse_args()
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    full = set(args.methods.split(",")) == {"B0", "B0patch", "B0p", "C0", "A"}
    logf = open(out / f"log_seed{args.seed}.txt", "w" if full else "a")  # a subset is appended

    def log(*a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    S = make_splits(args.data_dir)
    if args.quick:
        for k in S:
            S[k]["tr"] = S[k]["tr"][:3000]
    log(f"seed={args.seed} device={DEV} " + (torch.cuda.get_device_name(0) if DEV == "cuda" else ""))
    examples = np.stack([S["bg"]["te"][0], S["bbh"]["te"][0], S["sglf"]["te"][0]])
    R = {"seed": args.seed, "metrics": {}, "roc": {}, "train": {}, "history": {}, "recon": {},
         "svm_coef": {}, "examples": examples.tolist()}
    run = set(args.methods.split(","))
    res_file = out / f"results_seed{args.seed}.json"
    if not full and res_file.exists():
        R = json.loads(res_file.read_text())  # every model is seeded on its own: safe to add / redo a subset

    err_file = out / f"recon_err_seed{args.seed}.npz"
    ERR = dict(np.load(err_file)) if (not full and err_file.exists()) else {}

    def evaluate(name, score_fn, signals=SIGNALS):
        """score_fn(cls, split) -> anomaly scores; evaluated on val and te."""
        s_bg = {sp: score_fn("bg", sp) for sp in ("val", "te")}
        for sig in signals:
            for sp in ("val", "te"):
                m, roc = metrics(s_bg[sp], score_fn(sig, sp))
                R["metrics"].setdefault(name, {})[f"{sig}_{sp}"] = m
                if sp == "te":
                    R["roc"][f"{name}|{sig}"] = roc
            m = R["metrics"][name][f"{sig}_te"]
            log(f"  -> {name:22s} {sig:5s} TNR@TPR=0.9 te {m['tnr@tpr=0.9']:.4f}  AUC te {m['auc']:.4f}")

    def train(name, ctor, cls, **kw):
        set_seed(args.seed)
        model = ctor()
        if args.quick:
            kw["epochs"] = 2
        info, hist = train_ae(model, S[cls]["tr"], S[cls]["va"], tag=name, log=log, **kw)
        R["train"][name], R["history"][name] = info, hist
        R["recon"][name] = reconstruct(model, examples).tolist()
        # per-window test reconstruction error (training loss) on every class, for the error histograms
        for k in S:
            ERR[f"{name}|{k}"] = recon_error(model, S[k]["te"], kw["loss"]).astype(np.float32)
        return model

    # ---------------------------------------------------------------- B0: official baseline, as released
    # notebook settings: MSE, Adam lr 1e-4, batch 32, 50 epochs, early stopping patience 10
    if "B0" in run:
        log("\n=== B0 official Transformer AE ===")
        m = train("B0", OfficialTransformerAE, "bg", loss="mse", lr=1e-4, bs=32, epochs=50)
        evaluate("B0", lambda k, sp: recon_error(m, S[k][sp], "mse"))

    # ---------------------------------------------------------------- B0-patch: B0 with patch tokens
    if "B0patch" in run:  # identical training to B0
        log("\n=== B0-patch official Transformer AE, one token = one patch ===")
        m = train("B0patch", OfficialPatchAE, "bg", loss="mse", lr=1e-4, bs=32, epochs=50)
        evaluate("B0patch", lambda k, sp: recon_error(m, S[k][sp], "mse"))

    # ---------------------------------------------------------------- B0': Patch-Transformer AE
    if "B0p" in run:
        log("\n=== B0' Patch-Transformer AE ===")
        m = train("B0p", PatchTransformerAE, "bg", loss="mae", lr=1e-3, bs=256, epochs=100)
        evaluate("B0p", lambda k, sp: recon_error(m, S[k][sp], "mae"))

    # ---------------------------------------------------------------- C0: correlation, background only
    if "C0" in run or "A" in run:
        corr = {k: {sp: correlation_features(S[k][sp]) for sp in ("fit", "val", "te")} for k in S}
    if "C0" in run:
        log("\n=== C0 H1-L1 correlation (no training) ===")
        cols = ("pearson", "freq_corr_HL")
        stats = {c: (corr["bg"]["fit"][c].mean(), corr["bg"]["fit"][c].std()) for c in cols}
        evaluate("C0", lambda k, sp: sum((corr[k][sp][c] - stats[c][0]) / stats[c][1] for c in cols))

    # ---------------------------------------------------------------- A: GWAK
    # paper architectures: background = dense AE, BBH = LSTM AE (bottleneck 4), SG = LSTM AE (bottleneck 8)
    if "A" in run:
        log("\n=== A GWAK: one autoencoder per class ===")
        feat = {k: {sp: dict(corr[k][sp]) for sp in ("fit", "val", "te")} for k in S}
        ctors = {"bg": lambda: DenseAE(bottleneck=8), "bbh": lambda: LSTMAE(bottleneck=4),
                 "sglf": lambda: LSTMAE(bottleneck=8)}
        for cls, ctor in ctors.items():
            m = train(f"A_AE_{cls}", ctor, cls, loss="mae", lr=1e-3, bs=256, epochs=100)
            for k in S:
                for sp in ("fit", "val", "te"):
                    feat[k][sp].update(ae_features(m, S[k][sp], cls))
            del m
            torch.cuda.empty_cache()

        # known: AEs and SVM use both signals.  unknown_X: no AE for X and X is not in the SVM fit.
        scenarios = {"known": (["bg", "bbh", "sglf"], ["bbh", "sglf"], SIGNALS),
                     "unknown_bbh": (["bg", "sglf"], ["sglf"], ("bbh",)),
                     "unknown_sglf": (["bg", "bbh"], ["bbh"], ("sglf",))}
        for variant, use_corr in (("A", True), ("A_nocorr", False)):  # A_nocorr: ablation, AE features only
            for scen, (ae_cls, fit_sig, eval_sig) in scenarios.items():
                c = [f"{a}_freq_{d}" for a in ae_cls for d in "HL"] + (["freq_corr_HL", "pearson"] if use_corr else [])
                X = lambda k, sp, c=c: np.stack([feat[k][sp][f] for f in c], axis=1)
                scaler = StandardScaler().fit(X("bg", "fit"))  # paper: normalise with background statistics
                Xb, Xs = X("bg", "fit"), np.concatenate([X(s, "fit") for s in fit_sig])
                set_seed(args.seed)
                clf = LinearSVC(C=1.0, class_weight="balanced", max_iter=20000, random_state=args.seed)
                clf.fit(scaler.transform(np.r_[Xb, Xs]), np.r_[np.zeros(len(Xb)), np.ones(len(Xs))])
                name = f"{variant}|{scen}"
                R["svm_coef"][name] = dict(zip(c, clf.coef_[0].tolist()))
                evaluate(name, lambda k, sp, X=X, s=scaler, f=clf: f.decision_function(s.transform(X(k, sp))), eval_sig)

    with open(res_file, "w") as f:
        json.dump(R, f)
    np.savez_compressed(err_file, **ERR)
    log(f"\nsaved results_seed{args.seed}.json")


if __name__ == "__main__":
    main()
