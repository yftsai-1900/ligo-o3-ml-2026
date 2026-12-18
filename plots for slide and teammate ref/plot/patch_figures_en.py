"""English versions of two slide figures for the patch-Transformer autoencoder.

    patch_tokenization_en.png    -- how one (200, 2) window becomes 20 tokens of 20 values
    autoencoder_schematic_en.png -- input -> encoder -> 8-dim bottleneck -> decoder -> reconstruction

Run from anywhere:  python patch_figures_en.py
The sample shown is x_train[0] of HDR_Challenge_LIGO_patch-transformer.ipynb
(train_test_split(..., test_size=0.2, random_state=42), each detector divided by its own std).
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch

HERE = Path(__file__).resolve().parent
LIGO = HERE.parents[1]                      # .../LIGO
DATA = LIGO / "Datasets" / "background.npz"

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "regular", "axes.titlelocation": "left",
    "xtick.direction": "out", "ytick.direction": "out",
    "savefig.dpi": 400, "savefig.bbox": "tight",
})
C_H1, C_L1 = "#1F5FA8", "#B8322A"


def load_sample():
    bg = np.load(DATA)["data"]                              # (100000, 2, 200)
    # same split as sklearn's train_test_split(test_size=0.2, random_state=42)
    perm = np.random.RandomState(42).permutation(len(bg))
    s = bg[perm[int(np.ceil(0.2 * len(bg)))]]
    s = s / np.std(s, axis=-1, keepdims=True)
    return s[0], s[1]                                       # H1, L1


def tokenization_figure(H1, L1, out):
    P, N = 10, 20
    x = np.stack([H1, L1], axis=1)                                   # (200, 2)
    tokens = x.reshape(N, P, 2).transpose(0, 2, 1).reshape(N, 2 * P)  # same as the notebook's patchify
    mat = tokens.T

    fig = plt.figure(figsize=(7.2, 4.6))
    gs = GridSpec(2, 2, height_ratios=[1.15, 1], width_ratios=[1, 0.022],
                  hspace=0.62, wspace=0.03, figure=fig)
    ax1, ax2, cax = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

    off, t = 4.5, np.arange(200)
    for k in range(N):
        if k % 2 == 0:
            ax1.axvspan(k * P - 0.5, (k + 1) * P - 0.5, color="#EDEDED", lw=0, zorder=0)
        ax1.text((k + 0.5) * P - 0.5, 1.0, str(k), transform=ax1.get_xaxis_transform(),
                 ha="center", va="bottom", fontsize=7, color="#6B6B6B")
    ax1.plot(t, H1 + off, color=C_H1, lw=0.8)
    ax1.plot(t, L1 - off, color=C_L1, lw=0.8)
    ax1.set_yticks([off, -off]); ax1.set_yticklabels(["H1", "L1"])
    for lab, c in zip(ax1.get_yticklabels(), [C_H1, C_L1]):
        lab.set_color(c)
    ax1.tick_params(axis="y", length=0); ax1.spines["left"].set_visible(False)
    ax1.set_xlim(-0.5, 199.5); ax1.set_ylim(-off - 4.2, off + 4.2)
    ax1.set_xticks(np.arange(0, 201, 25)); ax1.set_xlabel("Time sample")
    ax1.set_title("Input window: 200 samples per detector, cut into 20 patches of 10 samples", pad=14)

    vmax = np.ceil(np.abs(mat).max() * 2) / 2
    im = ax2.imshow(mat, aspect="auto", cmap="RdBu_r", vmin=-vmax, vmax=vmax,
                    extent=(-0.5, N - 0.5, 2 * P - 0.5, -0.5), interpolation="nearest")
    ax2.axhline(P - 0.5, color="black", lw=0.8)
    ax2.set_yticks([(P - 1) / 2, P + (P - 1) / 2])
    ax2.set_yticklabels(["H1\n10 samples", "L1\n10 samples"])
    for lab, c in zip(ax2.get_yticklabels(), [C_H1, C_L1]):
        lab.set_color(c)
    ax2.tick_params(axis="y", length=0)
    ax2.set_xticks(range(N)); ax2.set_xlabel("Token index")
    ax2.set_title("Tokens: each column is one patch, H1 and L1 stacked into a 20-value vector", pad=6)
    for s in ax2.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, cax=cax, ticks=[-3, -2, -1, 0, 1, 2, 3])
    cb.set_label("Strain / std"); cb.outline.set_visible(False)
    fig.savefig(out); plt.close(fig)


def schematic_figure(out):
    FILL, EDGE = "#E6ECF3", "#4A5A6E"
    ZFILL, ZEDGE, RED = "#FBE3E3", "#C0392B", "#B03A2E"
    fig, ax = plt.subplots(figsize=(6.0, 1.6))
    ax.set_xlim(0, 12.4); ax.set_ylim(0.35, 3.05); ax.set_aspect("equal"); ax.axis("off")
    cy = 1.75

    def box(x0, w, h, fc, ec):
        ax.add_patch(FancyBboxPatch((x0, cy - h / 2), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.0))

    def trap(x0, w, hl, hr):
        ax.add_patch(Polygon([(x0, cy - hl / 2), (x0 + w, cy - hr / 2), (x0 + w, cy + hr / 2),
                              (x0, cy + hl / 2)], closed=True, fc=FILL, ec=EDGE, lw=1.0))

    def arrow(xa, xb):
        ax.add_patch(FancyArrowPatch((xa, cy), (xb, cy), arrowstyle="-|>", mutation_scale=9,
                                     lw=1.0, color="#333333", shrinkA=0, shrinkB=0))

    box(0.1, 1.7, 2.3, FILL, EDGE)
    ax.text(0.95, cy, "Input\n$\\mathbf{x}$\n400-dim", ha="center", va="center", linespacing=1.5)
    arrow(1.85, 2.3)
    trap(2.3, 2.2, 2.3, 1.0); ax.text(3.4, cy, "Encoder", ha="center", va="center")
    arrow(4.5, 5.0)
    box(5.0, 1.0, 0.95, ZFILL, ZEDGE)
    ax.text(5.5, cy, "$\\mathbf{z}$\n8-dim", ha="center", va="center", linespacing=1.4)
    ax.text(5.5, cy - 0.7, "bottleneck", ha="center", va="top", fontsize=8, color=RED)
    arrow(6.05, 6.5)
    trap(6.5, 2.2, 1.0, 2.3); ax.text(7.6, cy, "Decoder", ha="center", va="center")
    arrow(8.7, 9.2)
    box(9.2, 3.0, 2.3, FILL, EDGE)
    ax.text(10.7, cy, "Reconstruction\n$\\hat{\\mathbf{x}}$\n400-dim", ha="center", va="center",
            linespacing=1.5)
    fig.savefig(out); plt.close(fig)


if __name__ == "__main__":
    H1, L1 = load_sample()
    tokenization_figure(H1, L1, HERE / "patch_tokenization_en.png")
    schematic_figure(HERE / "autoencoder_schematic_en.png")
    print("saved to", HERE)
