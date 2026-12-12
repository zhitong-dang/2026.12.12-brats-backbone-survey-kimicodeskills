#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图4：三种全局建模机制对比（手写 SVG，fireworks-tech-graph Style 1 视觉规范）。

三面板：(a) CNN 固定核局部加权；(b) Transformer 全局注意力；(c) Mamba 序列化扫描。
运行：python scripts/make_fig4.py（工作目录为综述根目录）
输出：figures/fig7_mechanism_comparison.svg（规范产物），PNG/PDF 由 Edge 无头浏览器导出。
"""
import io
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "figures"

C = {"cnn": "#0072B2", "tf": "#E69F00", "mamba": "#009E73"}
GRID_LINE = "#d1d5db"
TEXT_MAIN = "#111827"
TEXT_SUB = "#6b7280"

N = 9                 # 9×9 体素网格
CELL = 52
GRID = N * CELL       # 468
PANEL_W = GRID + 80   # 面板宽（含内边距）
GAP = 44
MARGIN = 40
TITLE_Y = 46
GRID_TOP = 150
W = MARGIN * 2 + PANEL_W * 3 + GAP * 2
H = GRID_TOP + GRID + 60

FONT = ("'Helvetica Neue', Helvetica, Arial, 'PingFang SC', 'Microsoft YaHei', "
        "'Microsoft JhengHei', 'SimHei', sans-serif")


def grid_lines(x0, y0):
    out = []
    for i in range(N + 1):
        out.append(f'<line x1="{x0}" y1="{y0 + i * CELL}" x2="{x0 + GRID}" y2="{y0 + i * CELL}" '
                   f'stroke="{GRID_LINE}" stroke-width="1"/>')
        out.append(f'<line x1="{x0 + i * CELL}" y1="{y0}" x2="{x0 + i * CELL}" y2="{y0 + GRID}" '
                   f'stroke="{GRID_LINE}" stroke-width="1"/>')
    return "\n".join(out)


def cell_rect(x0, y0, col, row, fill, opacity=1.0, stroke="none", sw=0):
    return (f'<rect x="{x0 + col * CELL}" y="{y0 + row * CELL}" width="{CELL}" height="{CELL}" '
            f'fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{sw}"/>')


def panel_titles(x0, letter, title, subtitle):
    return (
        f'<text x="{x0}" y="{TITLE_Y}" font-size="21" font-weight="600" fill="{TEXT_MAIN}">'
        f'({letter}) {title}</text>\n'
        f'<text x="{x0}" y="{TITLE_Y + 34}" font-size="17" fill="{TEXT_SUB}">{subtitle}</text>'
    )


def panel_cnn(x0):
    y0 = GRID_TOP
    parts = [panel_titles(x0, "a", "CNN：固定核局部加权", "感受野有限，O(k²) 邻域")]
    # 3×3 卷积邻域（浅蓝）+ 中心体素（深蓝），位于网格中部
    for r in range(3, 6):
        for c in range(3, 6):
            parts.append(cell_rect(x0 + 40, y0, c, r, C["cnn"], opacity=0.22))
    parts.append(grid_lines(x0 + 40, y0))
    parts.append(cell_rect(x0 + 40, y0, 4, 4, C["cnn"], opacity=0.95, stroke="#ffffff", sw=2))
    parts.append(f'<text x="{x0 + 40 + 4.5 * CELL}" y="{y0 + GRID + 34}" font-size="15" '
                 f'text-anchor="middle" fill="{TEXT_SUB}">3×3(×3) 卷积核在体素邻域内加权求和</text>')
    return "\n".join(parts)


def panel_tf(x0):
    y0 = GRID_TOP
    cx = x0 + 40 + 4.5 * CELL
    cy = y0 + 4.5 * CELL
    parts = [panel_titles(x0, "b", "Transformer：全局注意力", "任意两体素直接交互，O(n²)")]
    # 先画放射状注意力连线（中心体素 → 全部其他体素）
    lines = []
    for r in range(N):
        for c in range(N):
            if (r, c) == (4, 4):
                continue
            lines.append(f'<line x1="{cx}" y1="{cy}" x2="{x0 + 40 + (c + 0.5) * CELL}" '
                         f'y2="{y0 + (r + 0.5) * CELL}" stroke="{C["tf"]}" stroke-width="1" '
                         f'stroke-opacity="0.28"/>')
    parts.append("\n".join(lines))
    parts.append(grid_lines(x0 + 40, y0))
    parts.append(cell_rect(x0 + 40, y0, 4, 4, C["tf"], opacity=0.95, stroke="#ffffff", sw=2))
    parts.append(f'<text x="{cx}" y="{y0 + GRID + 34}" font-size="15" '
                 f'text-anchor="middle" fill="{TEXT_SUB}">中心体素与全体素计算注意力权重</text>')
    return "\n".join(parts)


def panel_mamba(x0):
    y0 = GRID_TOP
    gx = x0 + 40
    parts = [panel_titles(x0, "c", "Mamba：序列化扫描", "上下文压缩进递归状态，O(n)")]
    # 蛇形扫描路径：逐行往返，顶点在体素中心
    pts = []
    for r in range(N):
        cols = range(N) if r % 2 == 0 else range(N - 1, -1, -1)
        for c in cols:
            pts.append((gx + (c + 0.5) * CELL, y0 + (r + 0.5) * CELL))
    path = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    parts.append(grid_lines(gx, y0))
    parts.append(f'<path d="{path}" fill="none" stroke="{C["mamba"]}" stroke-width="2.4" '
                 f'stroke-linejoin="round" stroke-opacity="0.85"/>')
    # 终点箭头单独绘制（扫描路径是图内容而非连边，不占用边的转弯预算）
    ex, ey = pts[-1]
    parts.append(f'<polygon points="{ex + 1},{ey - 6} {ex + 1},{ey + 6} {ex + 13},{ey}" '
                 f'fill="{C["mamba"]}"/>')
    # 行首/行尾转折点标记
    turn_pts = [pts[0]] + [p for i, p in enumerate(pts) if i % N == N - 1]
    for x, y in turn_pts:
        parts.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{C["mamba"]}" stroke="#ffffff" '
                     f'stroke-width="1.5"/>')
    parts.append(f'<text x="{gx + GRID / 2}" y="{y0 + GRID + 34}" font-size="15" '
                 f'text-anchor="middle" fill="{TEXT_SUB}">体素按蛇形顺序扫描，递归状态 '
                 f'h<tspan baseline-shift="sub" font-size="11">t</tspan> 逐步传递</text>')
    return "\n".join(parts)


panels = []
for i, fn in enumerate((panel_cnn, panel_tf, panel_mamba)):
    x0 = MARGIN + i * (PANEL_W + GAP)
    panels.append(f'<g id="panel-{chr(97 + i)}">\n{fn(x0)}\n</g>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>
text {{ font-family: {FONT}; }}
</style>
<rect width="{W}" height="{H}" fill="#ffffff"/>
{chr(10).join(panels)}
</svg>'''

out = FIGURES / "fig7_mechanism_comparison.svg"
out.write_text(svg, encoding="utf-8")
print("written:", out, f"{W}x{H}")
