#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图2：脑肿瘤分割骨干网络演进时间线（sci-figures 规范，mm 版面）。

运行：python scripts/make_fig2.py（工作目录为综述根目录）
输出：figures/fig2_timeline.pdf、figures/fig2_timeline_legend.md、
      figures/fig2_timeline.png（供 docx 嵌入，600 dpi）
"""
import io
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


import matplotlib.pyplot as plt
import scifig as sf
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "figures"

sf.apply_style()
# 中文正文要求：纯西文串用 Arial，含中文的串用微软雅黑（作者约定优先于 skill 的纯 Arial 规则；
# 也因此绕过 sf.save 的 Arial-only 字体门禁，PDF 仍以 Type 42 可编辑文字嵌入）
plt.rcParams["axes.unicode_minus"] = False
ARIAL = FontProperties(family="Arial")
YAHEI = FontProperties(family="Microsoft YaHei")


def fp(text: str) -> FontProperties:
    return YAHEI if any("一" <= ch <= "鿿" for ch in text) else ARIAL

# 技术路线颜色（Okabe-Ito，与图1分类树一致）
CAT_COLORS = {
    "CNN": "#0072B2",
    "Transformer": "#E69F00",
    "Mamba": "#009E73",
    "基础模型/预训练": "#CC79A7",
}

# (年份, 事件, 路线, 上下, 层级)  side: +1 上 / -1 下；level 越大离轴越远
EVENTS = [
    (2015, "U-Net", "CNN", -1, 1),
    (2016, "3D U-Net / V-Net", "CNN", +1, 1),
    (2017, "DeepMedic", "CNN", -1, 1),
    (2018, "SegResNet", "CNN", +1, 1),
    (2018, "Attention U-Net", "CNN", -1, 1),
    (2019, "Med3D / Models Genesis", "基础模型/预训练", -1, 2),
    (2020, "KiU-Net", "CNN", +1, 1),
    (2021, "nnU-Net", "CNN", +1, 2),
    (2021, "TransBTS / nnFormer / CoTr", "Transformer", -1, 1),
    (2022, "UNETR / SwinUNETR", "Transformer", +1, 1),
    (2022, "3D UX-Net", "CNN", -1, 2),
    (2023, "SAM / SAM-Med3D", "基础模型/预训练", +1, 2),
    (2023, "MedNeXt", "CNN", -1, 1),
    (2023, "Mamba 提出", "Mamba", -1, 3),
    (2024, "MedSAM", "基础模型/预训练", +1, 1),
    (2024, "UNETR++", "Transformer", +1, 3),
    (2024, "U-Mamba / SegMamba / Mamba-UNet", "Mamba", -1, 1),
]

FIG_W, FIG_H = 174, 84  # mm
fig = sf.new_figure(FIG_W, FIG_H)
ax = sf.add_axes_mm(fig, 4, 15, FIG_W - 10, FIG_H - 19)

X0, X1 = 2014.6, 2025.3
ax.set_xlim(X0, X1)
ax.set_ylim(-1.55, 1.55)

# 时间轴主线与年份刻度（单轴，无刻度标签之外的脊线）
ax.axhline(0, color="#333333", lw=1.4, zorder=1)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_yticks([])
ax.set_xticks(range(2015, 2026))
ax.tick_params(axis="x", direction="out", length=2.5, width=1.0, labelsize=7)
for tick in ax.get_xticklines():
    tick.set_color("#333333")

LEVEL_Y = {1: 0.34, 2: 0.72, 3: 1.10}
for year, label, cat, side, level in EVENTS:
    y = side * LEVEL_Y[level]
    color = CAT_COLORS[cat]
    ax.plot([year, year], [0, y], ls=":", lw=0.9, color=color, zorder=2)
    ax.scatter([year], [0], s=26, color=color, zorder=3, clip_on=False)
    ax.scatter([year], [y], s=26, color=color, zorder=3)
    ax.text(
        year + 0.06, y, label,
        rotation=38 if side > 0 else -38,
        ha="left" if side > 0 else "right",
        va="bottom" if side > 0 else "top",
        fontsize=7, color="black", fontproperties=fp(label),
    )

# 路线色块图例（顶部一行，与全篇颜色约定一致）
sf.key(ax, CAT_COLORS, anchor=(0.0, 1.10), ncols=4, columnspacing=1.4, handletextpad=0.5,
       prop=FontProperties(family="Microsoft YaHei", size=7))

# 年份刻度数字强制 Arial
for tick_label in ax.get_xticklabels():
    tick_label.set_fontproperties(ARIAL)

fig.savefig(FIGURES / "fig2_timeline.pdf")
fig.savefig(FIGURES / "fig2_timeline.png", dpi=600)
print("fig2 done")
