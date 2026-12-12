# 评审工作草案（第二轮） — REVIEW-BRATS-BACKBONE-001-R2

> 私人工作文档。稿件：《脑肿瘤分割骨干网络研究进展综述》（作者自有稿，润色后复审）。
> 第一轮评审意见已全部落实；本轮重点复核修改的正确性与润色引入的副作用。
> 本评审不含、也不应被解读为编辑决定。

## Intake 记录

- 与第一轮相同：作者请求的自评，授权、冲突（无）、AI 辅助披露等登记不变（intake.json）。
- 本轮材料：润色后的终稿（v0.4 源稿重新生成），参考文献 61 条。

# Comments to authors

## Evidence-bounded summary

本轮复审在润色版稿件上进行。润色内容：删除空洞强调（"具有重要意义""值得注意""现象级""巨大潜力"）、虚化程度词（4 处"显著"分别改为具体表述或删除）、"事实上"改为直述；6 处破折号改为冒号/括号；MedNeXt 论断改为引用具体对比结果；"近年来"改为"2023 年以来"。工具侧复核：slop index 3.0 → 1.6（clean），无主张缺失段落（--claims 为 0）。

## 第一轮意见落实复核（逐条验证通过）

- M1 图表编号：图序 1–8、表序 1–4 与首次引用顺序一致（脚本验证）。
- M2 GBM 生存期：已改为"人群登记数据中位生存期约 8 个月"，与 CBTRUS 报告一致。
- M3 覆盖：已补充 DRBD-Mamba、MMRINet、MHMamba 三篇 2025–2026 年工作（arXiv 元数据已核实，含 DOI）。
- M4 表 4d：表注已补充协议差异说明，规律 1 已加限定。
- m1–m6：图 2 图注年份、BraTS 起始年份、卷期页码、强表述弱化、源文件清理、筛选计数，均已落实。
- 引用一致性审计：61/61，编号连续，无孤儿。

## Major comments

无新发现。

## Minor comments

### Minor comment r2-m1

**润色引入的前向引用（复审中已修复）**

- Location: 第 3.1 节（MedNeXt 句）
- Observation: 润色时将论断具体化为"（表 4d）"，导致表 4d 在第 3.1 节被引用，先于表 1–3 的首次出现，违反表序规则。
- Evidence or criterion: 图表按首次引用顺序编号的通行规范；第一轮 M1 的同一规则。
- Why it matters: 与第一轮 M1 同类的问题由润色重新引入，说明每次文字修改后都应重跑图表顺序检查。
- Requested action: 已改为"（详见第 5 节）"并重新生成，表序恢复 1–4 连续。无需进一步操作。

### Minor comment r2-m2

**图内术语统一（复审中已修复）**

- Location: 图 3（TikZ 源文件）
- Observation: 图 3 使用"反卷积块"，图 4–6 使用"上采样块"，同一构件两个名称。
- Evidence or criterion: 术语一致性；"转置卷积"不等于严格意义的反卷积，"上采样"更准确。
- Why it matters: 读者会疑惑二者是否为不同构件。
- Requested action: 图 3 已统一为"上采样块"并重新编译导出。无需进一步操作。

## Methods, statistics, and reproducibility

- 润色未改变任何数值、论断强度或引用归属（逐句对照原则执行；工具复核通过）。
- 图 3 重新编译后构图无回归（目视检查通过）。

## Ethics, transparency, figures, tables, and citations

- 无新问题。图 8 图内图例按作者要求移除，颜色释义由图注承载（"■、■、■ 分别代表……"），图注与图内配色一致。

## Limitations of this review

- 与第一轮相同：未独立复现实验；中文润色判断以通用学术写作规范为准，最终语言风格由作者定夺。
- 本草案由 AI 辅助生成，事实性内容需作者核实。

# Confidential comments to editor

> 仍为作者自评场景，无实际指派编辑。

## Reviewer disclosures

- 利益冲突：无。工具使用：同第一轮登记（Kimi Code + peer-review/unslop skill 本地工具）。

## Editorial-process or integrity concerns

- 无。
