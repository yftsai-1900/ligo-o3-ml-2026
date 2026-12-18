"""Draw the method comparison table (B0, B0-patch, B0-patch-TF AE, C0, A).

    python method_comparison.py          # both versions
    python method_comparison.py en       # English only -> method_comparison_en.png
    python method_comparison.py zh       # Chinese only -> method_comparison.png

Needs matplotlib and, for the Chinese version, a Traditional Chinese font
(Noto Sans CJK TC, or PingFang TC on macOS). PNGs are written next to this script.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

plt.rcParams.update({"axes.unicode_minus": False, "savefig.dpi": 400,
                     "savefig.bbox": "tight", "pdf.fonttype": 42})

EN = {'head': 'Method',
 'none': 'None',
 'hl': 'Latent space',
 'methods': ['B0', 'B0-patch', 'B0-patch-TF AE', 'C0', 'A'],
 'subtitle': ['Official\nTransformer AE',
              'B0, no\nlatent space',
              'Patch-\nTransformer AE',
              'H1–L1\ncorrelation',
              'GWAK\nreproduction'],
 'rows': [('Sees signals in\ntraining?', ['No', 'No', 'No', 'No', 'Yes (background +\nseen signal classes)']),
          ('Model',
           ['Transformer AE',
            'Transformer AE',
            'Patch-Transformer\nAE',
            'No neural\nnetwork',
            '3 AEs +\nlinear SVM']),
          ('Input',
           ['Raw strain\n200 × 2',
            'Raw strain\n200 × 2',
            'Raw strain\n200 × 2',
            '2 H1–L1\ncorrelation\nfeatures',
            'AE features +\n2 correlation\nfeatures (8 or 6)']),
          ('Preprocessing',
           ['Per-window,\nper-detector\nstd division',
            'Per-window,\nper-detector\nstd division',
            'Per-window,\nper-detector\nstd division',
            'Per-window,\nper-detector\nstd division',
            'Per-window,\nper-detector\nstd division']),
          ('Data split',
           ['Shared split\n(seed 42)',
            'Shared split\n(seed 42)',
            'Shared split\n(seed 42)',
            'Shared split\n(seed 42)',
            'Shared split\n(seed 42)']),
          ('Architecture',
           ['2 Transformer\nblocks (2 heads,\nFFN 64)\n+ dense\n400→64×3→400\n+ input skip',
            '2 Transformer\nblocks (2 heads,\nFFN 64)\n+ dense\n400→64×3→400\n+ input skip',
            '20 patches → 64-d,\n2 enc. + 2 dec.\nlayers\n(4 heads,\nFFN 128)',
            '',
            'Bkg: dense\nBBH/SGLF: LSTM\n(hidden 4, 2 layers)']),
          ('Latent space',
           ['64-dim\n(dense layer)',
            'None',
            '8-dim\n(tanh)',
            'None',
            'Bkg AE: 8-dim\nBBH AE: 4-dim\nSGLF AE: 8-dim']),
          ('Anomaly score',
           ['Reconstruction\nMSE',
            'Reconstruction\nMSE',
            'Reconstruction\nMAE',
            'z(Pearson)\n+ z(freq. corr.)',
            'SVM decision\nfunction wᵀf + b']),
          ('Seeds', ['0, 1, 2', '0, 1, 2', '0, 1, 2', 'Not seed-\ndependent', '0, 1, 2'])]}

ZH = {'head': '方法',
 'none': '無',
 'hl': 'Latent space',
 'methods': ['B0', 'B0-patch', 'B0-patch-TF AE', 'C0', 'A'],
 'subtitle': ['官方\nTransformer AE', 'B0 拿掉\nlatent space', 'Patch-\nTransformer AE', 'H1–L1\n相關', 'GWAK\n重現'],
 'rows': [('看過訊號？', ['否', '否', '否', '否', '是（背景＋\n已知訊號類別）']),
          ('模型', ['Transformer AE', 'Transformer AE', 'Patch-Transformer\nAE', '無神經網路', '3 個 AE ＋\n線性 SVM']),
          ('輸入',
           ['原始應變\n200 × 2',
            '原始應變\n200 × 2',
            '原始應變\n200 × 2',
            '2 個 H1–L1\n相關特徵',
            'AE 特徵＋\n2 個相關特徵\n（8 或 6 個）']),
          ('前處理',
           ['每筆、每台\n偵測器除以 std',
            '每筆、每台\n偵測器除以 std',
            '每筆、每台\n偵測器除以 std',
            '每筆、每台\n偵測器除以 std',
            '每筆、每台\n偵測器除以 std']),
          ('資料切分',
           ['共同切分\n（seed 42）', '共同切分\n（seed 42）', '共同切分\n（seed 42）', '共同切分\n（seed 42）', '共同切分\n（seed 42）']),
          ('架構',
           ['2 個 Transformer\nblock（2 heads，\nFFN 64）\n＋ dense\n400→64×3→400\n＋輸入捷徑',
            '2 個 Transformer\nblock（2 heads，\nFFN 64）\n＋ dense\n400→64×3→400\n＋輸入捷徑',
            '20 個 patch\n→ 64 維；\nencoder 2 層\n＋ decoder 2 層\n（4 heads，\nFFN 128）',
            '',
            '背景：dense\nBBH／SGLF：LSTM\n（hidden 4，2 層）']),
          ('Latent space',
           ['64 維\n（dense 層）', '無', '8 維\n（tanh）', '無', '背景 AE：8 維\nBBH AE：4 維\nSGLF AE：8 維']),
          ('異常分數', ['重建 MSE', '重建 MSE', '重建 MAE', 'z(Pearson)\n+ z(頻域相關)', 'SVM 決策函數\nwᵀf + b']),
          ('Seeds', ['0, 1, 2', '0, 1, 2', '0, 1, 2', '不受 seed 影響', '0, 1, 2'])]}

COLW = [1.0, 1.2, 1.2, 1.2, 1.1, 1.5]


def draw(L, out, col_w=COLW):
    have = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams["font.family"] = [f for f in ("Noto Sans CJK TC", "PingFang TC", "Heiti TC", "Arial", "DejaVu Sans")
                                   if f in have] or ["DejaVu Sans"]
    W = sum(col_w)
    line_h, pad = 0.15, 0.07
    head_h = 3 * line_h + 2 * pad
    nl = lambda s: s.count("\n") + 1 if s else 1
    row_h = [max([nl(c) for c in cells] + [nl(lab)]) * line_h + 2 * pad for lab, cells in L["rows"]]
    H = head_h + sum(row_h)
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    xs = [sum(col_w[:i]) for i in range(len(col_w) + 1)]
    GREY_BG, HL_BG, RULE, META = "#EDEDED", "#DCE9F7", "#4D4D4D", "#6B6B6B"

    ax.add_patch(Rectangle((0, 0), W, head_h, facecolor=GREY_BG, edgecolor="none"))
    ax.text(xs[0] + 0.07, head_h / 2, L["head"], ha="left", va="center", fontsize=9, fontweight="bold")
    for j, (m, s) in enumerate(zip(L["methods"], L["subtitle"])):
        cx = (xs[j + 1] + xs[j + 2]) / 2
        ax.text(cx, pad + line_h * 0.5, m, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.text(cx, pad + line_h * 2, s, ha="center", va="center", fontsize=7, color=META, linespacing=1.2)

    y = head_h
    for (lab, cells), h in zip(L["rows"], row_h):
        hl = lab == L["hl"]
        if hl:
            ax.add_patch(Rectangle((0, y), W, h, facecolor=HL_BG, edgecolor="none"))
        ax.text(xs[0] + 0.07, y + h / 2, lab, ha="left", va="center", fontsize=8, linespacing=1.3,
                fontweight="bold" if hl else "normal")
        for j, c in enumerate(cells):
            if c:   # an empty cell: the method has no such setting
                cx = (xs[j + 1] + xs[j + 2]) / 2
                ax.text(cx, y + h / 2, c, ha="center", va="center", fontsize=8, linespacing=1.3,
                        fontweight="bold" if hl and c != L["none"] else "normal")
        y += h
        ax.plot([0, W], [y, y], color="#C8C8C8", lw=0.5)

    for yy, lw in ((0, 1.0), (head_h, 0.6), (H, 1.0)):
        ax.plot([0, W], [yy, yy], color=RULE, lw=lw, solid_capstyle="butt")
    ax.plot([xs[1], xs[1]], [0, H], color="#C8C8C8", lw=0.5)
    fig.savefig(Path(__file__).with_name(out))
    plt.close(fig)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("en", "both"):
        draw(EN, "method_comparison_en.png")
    if which in ("zh", "both"):
        draw(ZH, "method_comparison.png")
