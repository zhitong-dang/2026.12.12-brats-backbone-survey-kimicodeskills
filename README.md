# 脑肿瘤分割骨干网络研究进展综述

中文综述稿件及其全部生产材料：正文、61 条经接口核实的参考文献、8 张插图及其源文件、两轮模拟同行评审记录。

- 成稿：[`manuscript.md`](manuscript.md)
- 源稿（修改入口）：[`manuscript_source.md`](manuscript_source.md)，文献以 `[@key]` 占位，`python scripts/finalize.py .` 重新生成成稿
- 文献库：[`references.json`](references.json)（Crossref / arXiv / OpenAlex 逐条核实，均附 DOI）

## 产出过程

本文由作者主导、借助 **Kimi Code**（交互式 AI 研究助手）及其 skill 体系完成，体例参照 Azad 等 2025 年的模态缺失综述（DOI: 10.26599/cvm.2025.9450399）。两条硬性原则：

1. **文献零捏造**：全部参考文献的元数据与 DOI 经 Crossref / arXiv / OpenAlex 接口逐条核实；定量数据仅汇总各方法原文报告值，出处逐表注明。
2. **修改走管线**：正文改源稿后经脚本重新生成；插图改源文件（脚本 / TikZ），不手改产物。

流程：选题讨论 → 大纲并经作者审定（`outline.md`）→ 文献检索与核实 → 正文撰写 → 插图三轮迭代（matplotlib 初稿 → fireworks / sci-figures 规范重绘 → LaTeX+TikZ 结构图）→ 第一轮模拟同行评审并修改 → 全文润色 → 第二轮复审并修复 → 整理归档。

## 各环节使用的 skills（按时间顺序）

| # | 环节 | skill / 工具 | 产出 |
|---|---|---|---|
| 1 | 选题与范围确定 | 人工决策（与 Kimi Code 讨论） | 题目与研究范围 |
| 2 | 大纲撰写 | `scientific-writing` | `outline.md` |
| 3 | 文献检索、元数据与 DOI 核实 | `paper-lookup`（Crossref / arXiv / OpenAlex 等 18 个学术 API） | `references.json`（61 条） |
| 4 | 正文撰写 | `scientific-writing` | `manuscript_source.md` |
| 5 | 初版插图 | `scientific-visualization`、`scientific-schematics` | 图 1–4 初稿 |
| 6 | 插图规范重绘：时间线、数据图 | `sci-figures`（Nature 风格规范） | 图 2、图 8 |
| 7 | 插图规范重绘：分类树、机制对比 | `fireworks-tech-graph`（SVG + 构图/碰撞检查） | 图 1、图 7 |
| 8 | 四类骨干结构图 | LaTeX + TikZ + 真实 BraTS 切片素材 | 图 3–6 |
| 9 | **第一轮模拟同行评审** | `peer-review`（intake 校验、声明-证据矩阵、引用审计、评审 lint） | `review/round1.md`（4 主要 + 6 次要意见） |
| 10 | 按一审意见修改 | `paper-lookup`、`fireworks-tech-graph` | 图表重编号、3 篇 2025–2026 新文献、事实性修正 |
| 11 | 全文润色 | `unslop-academic-writing`（量化扫描 + 人工润色） | slop index 3.0 → 1.6 |
| 12 | **第二轮模拟同行评审（复审）** | `peer-review` | `review/round2.md`（2 条新发现，均已修复） |

## 目录结构

```
├── manuscript.md            # 成稿（脚本生成，勿手改）
├── manuscript_source.md     # 正文源稿（修改入口）
├── outline.md               # 大纲
├── references.json          # 61 条已核实文献
├── figures/                 # 图 1–8（PNG/PDF；图 1、7 附 SVG）
│   ├── assets/              # BraTS 真实切片素材
│   └── tikz/                # 图 3–6 的 LaTeX+TikZ 源文件
├── scripts/                 # finalize.py 及各图生成/文献核实脚本
└── review/                  # 两轮模拟同行评审报告
```

## 复现

- 成稿：`python scripts/finalize.py .`
- 图 2：`python scripts/fig2_timeline.py`；图 7：`python scripts/fig7_mechanism.py`；图 8 与 MRI 素材：`python scripts/fig8_brats_example.py`、`python scripts/make_assets.py`（需本地 BraTS 2020 数据）
- 图 1：`scripts/fig1_taxonomy.json` 经 fireworks-tech-graph 渲染
- 图 3–6：`xelatex figures/tikz/fig*.tex`（需 LaTeX 环境，如 TinyTeX）

## 作者本人的观点

画图很差！
