#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""为 TikZ 结构图生成素材：BraTS20_Training_001 第 67 层的四模态缩略图与标注叠加图。

运行：python scripts/make_fig_assets.py（工作目录为综述根目录）
输出：figures/assets/{t1,t1ce,t2,flair,seg_overlay}.png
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

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures" / "assets"
OUT.mkdir(exist_ok=True)

CASE = r"D:\AIinBiomedicine\D1_脑肿瘤分割\数据集\BraTS2020\BraTS2020_TrainingData\MICCAI_BraTS2020_TrainingData\BraTS20_Training_001"
SL = 67  # 与图8同一切片

mods = {m: nib.load(f"{CASE}\\BraTS20_Training_001_{m}.nii").get_fdata() for m in ["t1", "t1ce", "t2", "flair"]}
seg = nib.load(f"{CASE}\\BraTS20_Training_001_seg.nii").get_fdata()

def save(img, name, overlay=None):
    fig = plt.figure(figsize=(2, 2), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    img = np.rot90(img)
    lo, hi = np.percentile(img[img > 0], [0.5, 99.5])
    ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
    if overlay is not None:
        s = np.rot90(overlay)
        for lab, color in [(1, "#D55E00"), (2, "#009E73"), (4, "#CC79A7")]:
            mask = np.ma.masked_where(s != lab, s)
            ax.imshow(mask, cmap=matplotlib.colors.ListedColormap([color]),
                      alpha=0.8, interpolation="nearest", vmin=0, vmax=1)
    ax.axis("off")
    fig.savefig(OUT / name)
    plt.close(fig)
    print("asset:", name)

for m in ["t1", "t1ce", "t2", "flair"]:
    save(mods[m][:, :, SL], f"{m}.png")
save(mods["flair"][:, :, SL], "seg_overlay.png", overlay=seg[:, :, SL])
print("done")
