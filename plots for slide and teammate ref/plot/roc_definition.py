"""ROC definition figure: confusion matrix -> TPR/FPR -> ROC curve.

Panel b is an illustrative binormal toy model (noise scores ~ N(0,1),
signal scores ~ N(1.5,1)), not LIGO data. Writes roc_definition.png
next to this script.
"""
import math
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams.update({
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8,
    "axes.titlelocation": "left", "axes.titleweight": "regular",
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "savefig.dpi": 400, "savefig.bbox": "tight",
    "pdf.fonttype": 42, "ps.fonttype": 42,
})

BLUE, BLUE_L, BLUE_T = "#0072B2", "#CFE3F2", "#005A8C"   # positive class (y=1)
ORNG, ORNG_L, ORNG_T = "#E69F00", "#F7DDB0", "#8A5200"   # negative class (y=0)
GREY = "#6B6B6B"

# Binormal toy model
d = 1.5
Phi = np.vectorize(lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2))))
tau = np.linspace(-5, 6.5, 600)
fpr = 1 - Phi(tau)
tpr = 1 - Phi(tau - d)
auc = float(Phi(d / math.sqrt(2)))          # AUC = Phi(d / sqrt 2) for equal variances
tau0 = 1.0
fpr0, tpr0 = float(1 - Phi(tau0)), float(1 - Phi(tau0 - d))

fig = plt.figure(figsize=(7.2, 5.0))
gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 0.75], hspace=0.45, wspace=0.45)
axA = fig.add_subplot(gs[0, 0]); axC = fig.add_subplot(gs[0, 1]); axB = fig.add_subplot(gs[1, :])

# a: confusion matrix
cells = [(0, 1, "TP", "true positive", BLUE_L), (1, 1, "FN", "false negative", BLUE_L),
         (0, 0, "FP", "false positive", ORNG_L), (1, 0, "TN", "true negative", ORNG_L)]
for cx, cy, lab, sub, col in cells:
    axA.add_patch(Rectangle((cx, cy), 1, 1, facecolor=col, edgecolor="white", lw=2))
    axA.text(cx + 0.5, cy + 0.58, lab, ha="center", va="center", fontsize=9, fontweight="bold")
    axA.text(cx + 0.5, cy + 0.3, sub, ha="center", va="center", fontsize=7)
axA.set_xlim(0, 2); axA.set_ylim(0, 2)
axA.set_xticks([0.5, 1.5]); axA.set_xticklabels([r"$s(x)\geq\tau$" + "\n(flag)", r"$s(x)<\tau$" + "\n(pass)"])
axA.set_yticks([1.5, 0.5]); axA.set_yticklabels(["$y=1$\n(signal)", "$y=0$\n(noise)"])
axA.xaxis.tick_top(); axA.xaxis.set_label_position("top")
axA.set_xlabel("Predicted", labelpad=4)
axA.set_ylabel("True class")
axA.tick_params(length=0)
for sp in axA.spines.values():
    sp.set_visible(False)
axA.set_aspect("equal")
axA.set_title("Confusion matrix at one threshold $\\tau$", pad=10)

# b: illustrative ROC curve
axC.fill_between(fpr, tpr, color=BLUE, alpha=0.12, lw=0)
axC.plot([0, 1], [0, 1], ls="--", color=GREY, lw=1)
axC.plot(fpr, tpr, color=BLUE, lw=1.8)
axC.plot([fpr0], [tpr0], "o", color=BLUE, mec="white", ms=6, zorder=5)
axC.annotate(f"$\\tau=1$\n({fpr0:.2f}, {tpr0:.2f})", xy=(fpr0, tpr0), xytext=(0.20, 0.53),
             fontsize=8, va="center", arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
axC.annotate(r"$\tau\to-\infty$", xy=(1.0, 1.0), xytext=(1.0, 0.74), fontsize=7, ha="right", va="center",
             arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6))
axC.text(0.10, 0.015, r"$\tau\to+\infty$", fontsize=7, ha="left", va="bottom")
axC.text(0.70, 0.45, "random, AUC = 0.5", fontsize=7, color=GREY, rotation=45,
         rotation_mode="anchor", ha="center", va="top")
axC.text(0.42, 0.13, f"AUC = {auc:.2f}", fontsize=8, color=BLUE_T)
axC.set_xlim(-0.02, 1.02); axC.set_ylim(-0.02, 1.02)
axC.set_xticks([0, 0.5, 1]); axC.set_yticks([0, 0.5, 1])
axC.set_xlabel("False positive rate (FPR)")
axC.set_ylabel("True positive rate (TPR)")
axC.set_aspect("equal")
axC.set_title("ROC curve: sweep $\\tau$ from $+\\infty$ to $-\\infty$", pad=10)

# c: definitions
axB.axis("off")
axB.set_xlim(0, 1); axB.set_ylim(0, 1)
axB.set_title("Each rate is normalised within one true-class row", pad=4)
col1 = [
    (0.86, r"$\hat{y}(x)=1 \;\Leftrightarrow\; s(x)\geq\tau$", "black"),
    (0.58, r"$\mathrm{TPR}(\tau)=\dfrac{TP}{TP+FN}=P(s\geq\tau\,|\,y=1)$", BLUE_T),
    (0.22, r"$\mathrm{FPR}(\tau)=\dfrac{FP}{FP+TN}=P(s\geq\tau\,|\,y=0)$", ORNG_T),
]
col2 = [
    (0.86, r"$\mathrm{ROC}=\{(\mathrm{FPR}(\tau),\,\mathrm{TPR}(\tau)) : \tau\in\mathbb{R}\}$", "black"),
    (0.52, r"$\mathrm{AUC}=\int_0^1\mathrm{TPR}\;d(\mathrm{FPR})=P(s^{+}>s^{-})$", "black"),
    (0.16, "TPR = sensitivity (recall);  FPR = 1 − specificity", GREY),
]
for y, s, c in col1:
    axB.text(0.0, y, s, ha="left", va="center", fontsize=9, color=c, transform=axB.transAxes)
for y, s, c in col2:
    axB.text(0.55, y, s, ha="left", va="center", fontsize=9 if c != GREY else 7, color=c,
             transform=axB.transAxes)

# panel letters level with each title, at each panel's left edge
fig.canvas.draw()
inv = fig.transFigure.inverted()
r = fig.canvas.get_renderer()
for ax, letter in ((axA, "a"), (axC, "b"), (axB, "c")):
    tb = inv.transform(ax.title.get_window_extent(r))
    left = min(inv.transform(ax.get_tightbbox(r))[0, 0], tb[0, 0])
    fig.text(left - 0.03, tb[0, 1], letter, fontsize=10, fontweight="bold", ha="left", va="bottom")

fig.savefig(Path(__file__).with_name("roc_definition.png"))
plt.close(fig)
