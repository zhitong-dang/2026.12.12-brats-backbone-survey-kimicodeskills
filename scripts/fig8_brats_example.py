#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图3：BraTS2020 四模态 MRI 与专家标注示例（sci-figures 规范，mm 版面）。

数据：本地 BraTS20_Training_001，取肿瘤面积最大的轴位切片；线性灰度显示。
运行：python scripts/make_fig3.py（工作目录为综述根目录）
"""
import io
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
import scifig as sf
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "figures"

sf.apply_style()
plt.rcParams["axes.unicode_minus"] = False
ARIAL = FontProperties(family="Arial")
YAHEI = FontProperties(family="Microsoft YaHei")


def fp(text: str) -> FontProperties:
    return YAHEI if any("一" <= ch <= "鿿" for ch in text) else ARIAL


CASE = r"D:\AIinBiomedicine\D1_脑肿瘤分割\数据集\BraTS2020\BraTS2020_TrainingData\MICCAI_BraTS2020_TrainingData\BraTS20_Training_001"
mods = {m: nib.load(f"{CASE}\\BraTS20_Training_001_{m}.nii").get_fdata() for m in ["t1", "t1ce", "t2", "flair"]}
seg = nib.load(f"{CASE}\\BraTS20_Training_001_seg.nii").get_fdata()

# 肿瘤面积最大的轴位切片
sl = int(np.argmax((seg > 0).sum(axis=(0, 1))))
print("slice:", sl, "tumor voxels:", int((seg[:, :, sl] > 0).sum()))

# BraTS 标签：1=坏死/非增强肿瘤，2=水肿，4=增强肿瘤（Okabe-Ito 调色板）
LABEL_STYLE = {1: ("#D55E00", "坏死/非增强肿瘤"), 2: ("#009E73", "水肿"), 4: ("#CC79A7", "增强肿瘤")}

TITLES = ["T1", "T1ce", "T2", "FLAIR", "FLAIR + 专家标注"]
KEYS = ["t1", "t1ce", "t2", "flair", "flair"]
LETTERS = ["a", "b", "c", "d", "e"]

# mm 版面：五张 30 mm 见方的图，间隔 4 mm
IMG = 30.0
GAP = 4.0
TOP = 10.0
FIG_W = 5 * IMG + 4 * GAP + 4
FIG_H = TOP + IMG + 2

fig = sf.new_figure(FIG_W, FIG_H)
for i, (key, title, letter) in enumerate(zip(KEYS, TITLES, LETTERS)):
    left = 2 + i * (IMG + GAP)
    ax = sf.add_axes_mm(fig, left, TOP, IMG, IMG)
    img = np.rot90(mods[key][:, :, sl])
    # 线性显示，0.5%–99.5% 百分位定窗
    lo, hi = np.percentile(img[img > 0], [0.5, 99.5])
    ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
    if letter == "e":
        s = np.rot90(seg[:, :, sl])
        for lab, (color, _) in LABEL_STYLE.items():
            mask = np.ma.masked_where(s != lab, s)
            ax.imshow(mask, cmap=matplotlib.colors.ListedColormap([color]),
                      alpha=0.75, interpolation="nearest", vmin=0, vmax=1)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    sf.panel_letter(fig, letter, left, TOP - 2.5)
    ax.set_title(title, fontsize=7, fontproperties=fp(title), pad=2)
    if letter == "a":
        # BraTS2020 已重采样至 1 mm 各向同性：50 像素 = 50 mm
        sf.scale_bar(ax, 50, "mm", data_unit_size=1, color="white")

# 颜色说明由图注承载，图内不再放图例

fig.savefig(FIGURES / "fig8_brats_example.pdf")
fig.savefig(FIGURES / "fig8_brats_example.png", dpi=600)
print("fig3 done")
