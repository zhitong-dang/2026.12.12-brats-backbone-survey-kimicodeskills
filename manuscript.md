# 脑肿瘤分割骨干网络研究进展综述

> **版本**：v0.4（按评审意见修订：图表按引用顺序重编号，补充 2025–2026 年文献，修正事实性问题，待作者审定）
> **说明**：参考文献条目经 Crossref/arXiv 接口逐条核实（核实日期 2026-12-12），均附 DOI；定量数据取自各方法原文报告值，出处见表注。图 1–8 已绘制（figures/ 目录）。

---

**摘要**：脑肿瘤（尤其是胶质瘤）的精确分割直接服务于临床诊断、治疗规划与疗效评估。基于深度学习的分割方法已成为主流，而骨干网络（backbone）作为特征提取的核心部件，是影响分割模型性能上限的关键因素之一。本文以骨干网络的架构演进为主线，系统综述了脑肿瘤 MRI 分割领域十余年的发展脉络：从以 U-Net 为代表的卷积神经网络骨干，到引入自注意力机制的 Transformer 骨干，再到以线性复杂度建模长程依赖的状态空间模型（Mamba）骨干，以及 2023 年以来的基础模型与预训练骨干。本文提出按骨干范式划分的分类体系，梳理了各类代表工作的架构设计、创新点与局限，总结了 BraTS 等公开数据集与评价协议，并在统一口径下汇总了代表性方法在 BraTS 基准上原文报告的分割性能与效率数据。最后，本文讨论了模态缺失鲁棒性、三维计算成本、预训练范式、模型可解释性等开放问题，为脑肿瘤分割骨干网络的选型与进一步研究提供参考。

**关键词**：脑肿瘤分割；骨干网络；深度学习；卷积神经网络；Transformer；状态空间模型；基础模型；磁共振成像

---

## 1 引言

脑肿瘤是严重威胁人类健康的疾病之一。据 CBTRUS（美国脑肿瘤登记中心）统计报告，原发恶性脑及其他中枢神经系统肿瘤发病率虽不及常见实体瘤，但致死率高、预后差，其中胶质母细胞瘤在人群登记数据中的中位生存期仅约 8 个月[1]。2021 年发布的世界卫生组织中枢神经系统肿瘤分类（WHO CNS5）进一步将 IDH 突变、1p/19q 共缺失、MGMT 启动子甲基化等分子病理特征纳入胶质瘤诊断与分型标准[2]，对影像学评估提出了更高要求。磁共振成像（MRI）凭借优异的软组织对比度和无电离辐射的优势，是脑肿瘤诊疗的首选影像手段。临床常规采集 T1 加权、增强 T1 加权（T1ce/T1c）、T2 加权和液体衰减反转恢复（FLAIR）四种序列，各序列从不同物理对比角度刻画肿瘤组织，互为补充[3]。

在临床流程中，脑肿瘤分割承担着多重角色：术前用于肿瘤定位与体积测量，放疗中用于靶区勾画，随访中用于定量评估肿瘤进展与治疗反应。脑肿瘤分割旨在从多模态 MRI 中自动勾画出肿瘤的各子区域：增强肿瘤（ET）、肿瘤核心（TC）和全肿瘤（WT）[4]。然而，人工勾画三维病灶耗时费力，且不同医师、不同机构间的标注一致性有限，主观误差可直接传导至治疗决策。因此，高精度、可复现的自动分割算法具有明确的临床价值。

自全卷积网络（FCN）[5]和 U-Net[6]开创端到端语义分割范式以来，深度学习迅速主导了脑肿瘤分割研究，BraTS 挑战赛自 2012 年起持续推动该方向的算法迭代[3,7]。在一个典型的编码器–解码器分割网络中，编码器部分承担特征提取职能，被称为**骨干网络**（backbone）：它将输入图像逐级转化为由低层纹理到高层语义的多尺度特征表示，解码器再据此恢复像素级预测。骨干网络的表征能力是影响分割性能上限的关键因素之一，其架构演进也牵引着整个领域的发展：从 AlexNet[8]、VGG[9]、ResNet 等经典卷积骨干的迁移应用，到 Vision Transformer[10]所代表的纯注意力骨干，再到 2023 年以来 Mamba 状态空间模型[11]与"分割一切模型"（SAM）[12]所代表的基础模型范式，脑肿瘤分割骨干网络已历经四次明显的范式更替。

需要指出的是，已有综述多从任务角度出发梳理脑肿瘤分割方法[7]，或聚焦模态缺失等特定临床挑战[13]，尚缺乏以骨干网络架构演进为主线的系统性梳理。本文的贡献如下：

1. 提出按骨干范式划分的脑肿瘤分割方法分类体系，涵盖 CNN、Transformer、状态空间模型、基础模型与预训练四大类；
2. 对各类代表性工作逐一剖析其架构设计、创新点与局限，并给出横向对比；
3. 总结 BraTS 等公开数据集与评价协议，在统一口径下汇总代表性方法原文报告的性能与效率数据；
4. 结合临床落地需求，讨论模态缺失鲁棒性、计算效率、预训练范式等开放问题与未来方向。

本文其余部分组织如下：第 2 节给出检索策略、分类体系与背景知识；第 3 节按类别详述代表性骨干网络；第 4 节介绍数据集与评价指标；第 5 节汇总定量性能；第 6 节讨论挑战与展望；第 7 节总结全文。

## 2 分类体系与检索策略

### 2.1 检索策略

本文文献检索覆盖 PubMed、IEEE Xplore、SpringerLink、Google Scholar 与 arXiv 等数据库，检索关键词组合包括 "brain tumor segmentation"、"BraTS"、"backbone"、"encoder"、"U-Net"、"Transformer"、"Mamba/state space model"、"foundation model"、"pre-training" 等。纳入标准为：（1）与脑肿瘤 MRI 分割直接相关、且核心贡献在于特征提取骨干或整体架构设计的同行评审论文或高影响力预印本；（2）发表时间为 2015 年 1 月至 2026 年 12 月；（3）在 BraTS 等公开基准上报告了实验结果。排除标准为：仅改动损失函数、训练策略或后处理而未涉及骨干设计的纯技巧性工作。按上述标准去重与筛选后，最终纳入文献 61 篇。所有纳入文献的书目信息与 DOI 均经 Crossref/arXiv 接口逐条核实（检索与核实日期：2026-12-12）。

### 2.2 分类体系

按骨干网络的特征提取范式，本文将脑肿瘤分割方法划分为四类（如图 1 所示）：

- **CNN 骨干**：以卷积的局部连接与权值共享为归纳偏置，代表工作包括 U-Net 系列、ResNet/DenseNet 编码器、nnU-Net、MedNeXt 等；
- **Transformer 骨干**：以自注意力建模全局依赖，代表工作包括 UNETR、SwinUNETR、TransBTS、nnFormer、CoTr、UNETR++ 等；
- **状态空间模型（Mamba）骨干**：以选择性状态空间模型实现线性复杂度的长序列建模，代表工作包括 U-Mamba、SegMamba、Mamba-UNet 等；
- **基础模型与预训练骨干**：依赖大规模预训练获得通用表征，再适配至分割任务，代表工作包括 Med3D、Models Genesis、SAM-Med3D、MedSAM 等。

四类范式的提出时间与演进脉络见图 2。

![图1 脑肿瘤分割骨干网络分类树](figures/fig1_taxonomy.png)

**图 1** 脑肿瘤分割骨干网络分类树。按特征提取范式分为四类，叶节点为代表方法及提出年份。

### 2.3 背景知识

**2.3.1 多模态 MRI 序列。** BraTS 基准统一提供四种经配准、重采样至 1 mm³ 各向同性分辨率并做颅骨剥离的 MRI 序列[3,14]：T1 加权像脂肪呈高信号，用于显示解剖结构；T1ce 经钆对比剂增强，凸显血脑屏障破坏区域，对应增强肿瘤；T2 加权像水呈高信号，适合显示水肿；FLAIR 抑制脑脊液信号，使瘤周水肿与脑脊液的区分更清晰。四种模态的互补性是多模态分割网络设计的基础，也是模态缺失问题在临床中真实存在的原因：任一序列都可能因扫描协议、对比剂禁忌或伪影而缺失[13]。

**2.3.2 肿瘤子区域与评价协议。** BraTS 标注包含增强肿瘤（ET）、坏死/非增强肿瘤与瘤周水肿三类组织，通常组合为三个嵌套子区域进行评价：增强肿瘤（ET）、肿瘤核心（TC = ET + 坏死/非增强肿瘤）与全肿瘤（WT = TC + 水肿）[4]。主流工作均报告这三个子区域上的 Dice 相似系数与 95% Hausdorff 距离（HD95）。

**2.3.3 骨干网络的三种基本构件。** 卷积神经网络通过堆叠卷积层逐级扩大感受野，残差连接[15]与稠密连接[16]缓解了深层网络的梯度消失，其空间归纳偏置在小数据上具有天然优势。自注意力机制[17]以内容相关的全局交互替代局部卷积，其核心计算为

$$\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\!\left(\frac{QK^{\top}}{\sqrt{d_k}}\right)V,$$

其中 $Q,K,V$ 分别为查询、键、值矩阵，$d_k$ 为键向量维度；其计算复杂度随序列长度平方增长。Vision Transformer[10]将该机制引入视觉领域，Swin Transformer[18]进一步以移位窗口实现层级化高效计算。状态空间模型源于控制理论，连续形式为 $h'(t)=Ah(t)+Bx(t)$、$y(t)=Ch(t)$；Mamba[11]通过输入相关的选择性参数与硬件感知扫描算法，在保持线性复杂度 $O(n)$ 的同时获得长程建模能力。卷积、注意力与状态空间三种机制构成了当前骨干网络设计的三大基石。

## 3 骨干网络方法分类详述

以下各小节逐一剖析四类骨干的代表工作，并分别给出其通用结构图。

### 3.1 CNN 骨干

CNN 骨干是脑肿瘤分割的奠基性范式。DeepMedic 较早将多尺度三维 CNN 用于脑损伤分割，通过双通路结构兼顾局部细节与较大感受野，并配合三维条件随机场做后处理[19]。真正奠定该领域架构基调的是 U-Net[6]：其对称的编码器–解码器结构配合跳跃连接，使浅层空间细节与深层语义特征得以融合；弹性形变等强数据增强策略使其在小样本医学影像上表现优异。U-Net 的成功确立了"编码器下采样提语义、解码器上采样复细节、跳跃连接跨层融合"这一延续至今的分割架构范式。3D U-Net 将其推广至体数据，以三维卷积直接建模层间上下文，并支持从稀疏标注进行训练[20]；V-Net 进一步引入残差结构与 Dice 损失，直接优化分割重叠指标以缓解前景–背景类别不平衡[21]。CNN 骨干的通用结构如图 3 所示：四模态 MRI 体数据堆叠输入，编码器经卷积块逐级下采样压缩为高层语义特征，瓶颈层衔接后由解码器逐级上采样恢复分辨率，同层跳跃连接将编码器细节特征融合进解码器，最终输出三个肿瘤亚区的分割图。

![图3 CNN 骨干通用结构](figures/fig3_cnn_structure.png)

**图 3** CNN 骨干的通用结构（以 U-Net 范式为例）。层叠薄片表示特征图块；编码器逐层收窄（下采样）、解码器逐层放宽（上采样），构成梯形轮廓；虚线为同层跳跃连接。

在编码器强化方面，研究者将 ImageNet 时代的经典骨干迁移至分割编码器：ResNet 的残差块[15]、DenseNet 的稠密连接[16]分别被用于构建 ResUNet、DenseUNet 类结构；UNet++ 以嵌套稠密跳跃路径缓解编码器与解码器特征图之间的语义鸿沟[22]；Attention U-Net 在跳跃连接中引入注意力门控，使网络在融合浅层特征前抑制无关背景响应[23]。KiU-Net 则反其道而行，采用过完备（上采样）编码器强化小目标细节，与 U-Net 构成互补的双分支结构[24]。DeepLabv3+ 的空洞卷积与编码器–解码器设计也为部分脑肿瘤分割方案所借鉴[25]。

在 BraTS 竞赛实践中，Myronenko 提出的 SegResNet 以 ResNet 式编码器配合变分自编码器正则化分支，夺得 BraTS 2018 冠军，成为后续多年竞赛方案的事实模板[26]。

该范式的集大成者是 nnU-Net[27]。它并未提出新骨干，而是将 U-Net 类骨干与数据驱动的自动配置（预处理、重采样间距、patch 尺寸、网络拓扑、训练超参）相结合，在包括 BraTS 在内的众多分割基准上无需人工调参即达到领先水平，成为标准基线与训练框架。nnU-Net 的成功提示：在中等规模医学数据上，训练流程设计的边际收益可能大于骨干架构本身的改动。另一条路线是 CNN 骨干的"现代化"：ConvNeXt 系统性地将 Transformer 时代的设计语言（大卷积核、倒置瓶颈、少激活函数）回植到纯卷积网络，证明经现代化改造的卷积骨干在精度上可与层级化 Transformer 相当[28]；3D UX-Net 将这一思想三维化，以 7×7×7 大核卷积块模拟层级化 Transformer 的行为[29]；MedNeXt 同样借鉴大卷积核、通道扩展与深度可分离卷积改造 ConvNeXt 式块，并支持大核上采样，在 BraTS 2021 同设置对比中反超全部 Transformer 基线（详见第 5 节）[30]。

**小结**：CNN 骨干凭借局部归纳偏置在小数据上训练稳定、推理高效，生态成熟；其不足在于卷积的局部性使感受野受限，对肿瘤整体形态与远距离上下文的建模能力不足，需依赖堆叠下采样或多尺度技巧间接扩大感受野。

### 3.2 Transformer 骨干

自注意力机制的全局建模能力为突破 CNN 感受野限制提供了路径。UNETR 是较早将纯 ViT 编码器用于三维医学分割的代表工作：将三维体块切分为 patch 序列直接输入 Transformer 编码器，并通过跨层跳跃连接与 CNN 解码器相连，在大器官分割任务上验证了纯注意力骨干的可行性[31]。然而纯 ViT 缺乏层级结构、计算代价随序列长度平方增长，对三维高分辨率输入尤为沉重：BraTS 数据 240×240×155 的体尺寸意味着全量自注意力在实践中不可行。Transformer 骨干的通用结构如图 4 所示：体数据切分为 patch 并嵌入为 token 序列，经多级自注意力块提取特征后，跨层特征送入 CNN 解码器恢复像素级预测。

![图4 Transformer 骨干通用结构](figures/fig4_transformer_structure.png)

**图 4** Transformer 骨干的通用结构。体块经 patch 切分与嵌入形成 token 序列，自注意力块（×N）建模全局依赖；虚线表示跨层抽取的注意力特征送入 CNN 解码器。

针对效率问题，Swin-Unet 率先构建了纯 Transformer 的 U 形网络，以移位窗口块同时充当编码器与解码器[32]；MISSFormer 进一步提出增强型 Transformer 块，以更深的通道卷积前馈结构弥补注意力对局部纹理刻画的不足[33]。SwinUNETR 将 Swin Transformer 的移位窗口自注意力引入三维分割编码器，把全局注意力约束在局部窗口内并通过窗口移位实现跨窗信息交换，在 BraTS 2021 挑战赛验证阶段位居前列[14]；其后续工作进一步证明，在大规模三维医学影像上对 Swin 骨干做自监督预训练可带来额外收益[34]。TransBTS 采用"CNN 提特征 + Transformer 建模全局"的混合路线：先用三维 CNN 将体数据压缩到低分辨率特征图，再以 Transformer 编码器捕获长程依赖，兼顾了局部细节与全局建模[35]。nnFormer 提出体素级交错注意力，在局部窗口注意力与广义的体素级全局注意力之间交替，并以可学习的查询向量压缩全局计算[36]。CoTr 则以可变形注意力桥接 CNN 与 Transformer，只对少量关键采样位置计算注意力，降低三维注意力的计算开销[37]。UNETR++ 引入高效的成对注意力（EPA）模块，将注意力分解为空间与通道两个分支共享权重，在精度与效率间取得更好平衡[38]。

**小结**：Transformer 骨干将全局上下文建模引入三维分割，在 BraTS 等基准上普遍超越纯 CNN 骨干；代价是显存与计算量大幅上升，对预训练与数据规模更敏感，且三维场景下的窗口划分、序列化方式等设计选择直接影响性能。

### 3.3 状态空间模型（Mamba）骨干

2023 年提出的 Mamba 以选择性状态空间模型实现了线性复杂度的长序列建模[11]，迅速被引入三维医学分割以缓解 Transformer 的平方复杂度瓶颈。其核心思想是让状态空间模型的参数随输入变化（选择性机制），从而以 $O(n)$ 的代价实现对长序列的内容感知建模；对展平后长度可达数十万的三维体数据而言，这一性质尤为关键。Mamba 骨干的通用结构如图 5 所示：卷积块先提取局部纹理，SSM 块以选择性扫描在线性复杂度下建模全局上下文，混合块重复堆叠后接解码器输出分割图。

![图5 Mamba 骨干通用结构](figures/fig5_mamba_structure.png)

**图 5** Mamba 骨干的通用结构。卷积块提取局部特征，SSM 块（内嵌蛇形扫描示意）以线性复杂度完成全局序列化建模；二者组成混合块重复 N 次后接解码器。

U-Mamba 将 Mamba 块嵌入 U-Net 编码器，采用"卷积提局部特征 + SSM 建模长程依赖"的混合块设计，并支持类似 nnU-Net 的自配置训练流程，在多种二维与三维生物医学分割任务上验证了有效性[39]。SegMamba 面向三维体数据设计了三向 Mamba（ToM）模块以增强三维特征的序列化建模，辅以门控空间卷积（GSC）模块与特征级不确定性估计（FUE）模块；在 BraTS 2023 上达到优于同设置重训的 CNN 与 Transformer 基线的精度[40]。效率方面，SegMamba 原文在 128³ 输入（展平序列长度约 26 万）下的消融实验显示：以其 TSMamba 为核心模块时训练显存约 17.6 GB，明显低于以 SwinTransformer 为核心模块的约 33.2 GB，而标准全局自注意力在该分辨率下因显存溢出（OOM）无法运行[40]。Mamba-UNet 则探索纯 Mamba 编码器–解码器结构，验证 SSM 完全替代卷积与注意力的可行性[41]。2025 年以来，该方向的改进重心开始转向效率与鲁棒性：DRBD-Mamba 针对多空间轴序列计算带来的额外开销做了轻量化改进，并系统评估了不同 BraTS 数据划分下的鲁棒性[42]；MMRINet 以轻量化 Mamba 模块配合双路径细化，面向低场强与低资源临床场景（如撒哈拉以南非洲的低场 MRI）实现可部署的脑肿瘤分割[43]；MHMamba 提出多头 Mamba 结构，针对三维 MRI 分块间上下文不连贯与计算开销问题改进三维脑肿瘤分割[44]。

**小结**：Mamba 骨干以线性复杂度统一了局部与全局建模，是三维高分辨率分割的新兴方向；但该范式提出时间短，三维体数据的序列化方式（扫描方向、顺序）对性能的影响尚缺乏系统研究，在大规模多中心数据上的稳定性、与预训练范式的结合也有待检验。

### 3.4 基础模型与预训练骨干

另一条演进路线是"预训练–适配"范式：先在大规模数据上预训练骨干，再迁移至脑肿瘤分割。Med3D 将三维 ResNet 在多中心异构医学影像数据上预训练，验证了跨域、跨任务迁移的可行性[45]；Models Genesis 提出以图像恢复式自监督任务直接从目标域无标注图像学习通用三维表征，无需外部数据[46]；掩码自编码器（MAE）[47]的掩码重建思想随后被广泛用于医学影像骨干预训练，前述 Swin 骨干的三维自监督预训练即为典型例证[34]。基础模型骨干的通用范式如图 6 所示：先在大规模影像数据上预训练通用编码器，再经权重迁移，以冻结、参数高效微调或提示方式适配到脑肿瘤分割任务。

![图6 基础模型骨干通用范式](figures/fig6_foundation_structure.png)

**图 6** 基础模型与预训练骨干的通用范式。上为预训练阶段（大规模影像 + 自监督任务），下为适配阶段（预训练骨干经冻结/高效微调，配合提示或适配器，接分割解码器输出）。

基础模型方面，SAM[12]以提示驱动的大规模掩码预训练证明了分割通用泛化能力。MedSAM 在大规模医学影像掩码数据集上对 SAM 做适配微调，在多种影像模态与病灶类型上展现通用分割能力[48]；SAM-Med3D 进一步将 SAM 范式三维化，在大规模三维医学图像上预训练三维提示编码器与掩码解码器，支持以点提示驱动的体数据分割[49]。对脑肿瘤分割而言，基础模型骨干的价值在于缓解标注稀缺、提升跨中心泛化；但其与任务的适配方式（提示设计、全量/参数高效微调）本身仍是开放问题，且三维基础模型在 BraTS 等精细亚区分割任务上相比专用网络的优势尚不明确。

**小结**：预训练骨干将性能瓶颈从架构设计部分转移到数据规模与预训练策略，代表了从"设计骨干"到"训练骨干"的范式转变；如何与三维专用架构结合是下一步关键。

### 3.5 横向比较与讨论

表 1 从特征建模机制、代表工作、优势与局限四个维度对四类骨干进行对照。

**表 1 脑肿瘤分割骨干网络分类对照表**

| 类别 | 特征建模机制 | 代表工作 | 优势 | 局限 |
|---|---|---|---|---|
| CNN 骨干 | 局部卷积，归纳偏置强 | U-Net[6]、3D U-Net[20]、V-Net[21]、DeepMedic[19]、UNet++[22]、KiU-Net[24]、SegResNet[26]、nnU-Net[27]、3D UX-Net[29]、MedNeXt[30] | 小数据上训练稳定；推理高效；生态成熟（nnU-Net 自动配置） | 感受野有限，长程依赖建模不足 |
| Transformer 骨干 | 全局/窗口自注意力 | Swin-Unet[32]、MISSFormer[33]、UNETR[31]、SwinUNETR[14]、TransBTS[35]、nnFormer[36]、CoTr[37]、UNETR++[38] | 全局上下文建模强；BraTS 上普遍优于纯 CNN | 三维输入下显存与计算开销大；更依赖预训练与数据规模 |
| Mamba 骨干 | 选择性状态空间扫描，线性复杂度 | U-Mamba[39]、SegMamba[40]、Mamba-UNet[41] | 长程建模与线性复杂度兼得；训练显存明显低于同级 Transformer | 范式较新，三维序列化方式影响未明；大规模多中心验证不足 |
| 基础模型与预训练骨干 | 大规模（自）监督预训练 + 适配 | Med3D[45]、Models Genesis[46]、MedSAM[48]、SAM-Med3D[49] | 缓解标注稀缺；跨任务/跨中心泛化潜力大 | 适配方式（提示/微调）尚无定论；三维医学基础模型仍在早期 |

纵观四代范式（图 2），可以观察到三条规律：其一，感受野建模手段从局部卷积、全局注意力到线性扫描依次演进，计算复杂度从 $O(k^3 n)$（三维卷积核 $k$）、$O(n^2)$ 到 $O(n)$ 呈阶梯式优化；其二，性能增益的来源逐渐从架构创新转向训练范式创新（自动配置、自监督、大规模预训练）；其三，四类骨干并非简单替代关系：在 BraTS 级别的中等规模数据上，设计优良的 CNN（如 MedNeXt）与 Transformer/Mamba 骨干的差距远小于直觉预期（详见第 5 节），架构选择应与数据规模、计算资源和临床约束联合决策。

进一步从设计维度拆解（表 2），三类全局建模机制的核心差异在于**信息混合方式**：卷积通过固定核在邻域内做位置不变的加权求和；自注意力通过内容相关的 pairwise 交互实现全局混合；状态空间模型则将全局上下文压缩进递归状态。三维化时的关键工程选择（体素序列化方式（光栅序、三向扫描）、窗口划分（固定窗、移位窗）、混合比例（局部块与全局块的配比））对最终性能的影响往往不亚于机制本身，这也是同类骨干内部变体众多的原因（图 7）。

**表 2 三类全局建模机制的设计维度对比**

| 维度 | CNN（卷积） | Transformer（自注意力） | Mamba（选择性 SSM） |
|---|---|---|---|
| 信息混合方式 | 固定核邻域加权 | 内容相关全局交互 | 递归状态压缩传播 |
| 复杂度（序列长 $n$） | $O(k^3 n)$ | $O(n^2)$（窗口化后近似线性） | $O(n)$ |
| 长程依赖 | 需堆叠下采样间接获得 | 天然全局 | 天然全局（受扫描顺序影响） |
| 三维化关键设计 | 核大小、空洞率 | patch 尺寸、窗口划分 | 序列化/扫描方向 |
| 小数据适应性 | 强 | 弱（依赖预训练） | 中等 |
| 代表构件 | 残差块[15]、大核块[28] | 移位窗口[18]、成对注意力[38] | 选择性扫描[11]、三向扫描[40] |

![图2 骨干网络演进时间线](figures/fig2_timeline.png)

**图 2** 脑肿瘤分割骨干网络演进时间线（2015–2024），按范式着色。

![图7 三种全局建模机制对比](figures/fig7_mechanism_comparison.png)

**图 7** 三种全局建模机制对比示意。(a) CNN 以固定核在局部邻域加权；(b) Transformer 中任意两体素直接交互；(c) Mamba 将体数据序列化扫描，把上下文压缩进递归状态。

## 4 数据集与评价指标

### 4.1 BraTS 数据集

BraTS（Multimodal Brain Tumor Image Segmentation Benchmark）自 2012 年起随 MICCAI 会议发起并持续发布，是脑肿瘤分割的标准基准[3]。数据集提供经配准、重采样至 1 mm³ 各向同性分辨率、颅骨剥离后的 T1、T1ce、T2、FLAIR 四个序列，体数据尺寸为 240×240×155，以及专家标注的增强肿瘤、水肿、坏死/非增强肿瘤标签[4,14]。数据来自多机构、多厂商扫描仪，具有真实的临床异质性。历届挑战赛的分析表明，集成策略与训练流程对成绩的影响不亚于架构本身，凸显了统一评测的重要性[7]。2021 年起 BraTS 与 RSNA-ASNR 合作，训练集规模扩展至 1251 例、验证集 219 例，并引入 MGMT 启动子甲基化状态预测等基因组学任务[50,14]；近年版本进一步扩展至儿童肿瘤、治疗反应评估、非洲人群低场强 MRI 等子任务（各年份确切样本量以官方发布为准）。

### 4.2 其他相关数据集与基准

医学分割十项全能（MSD）挑战赛包含脑肿瘤子任务（484 例训练数据），常被用于验证骨干的跨任务通用性[51]。FeTS 提供了大规模多机构联邦学习场景下的胶质瘤数据，是隐私保护训练方向的重要基准[52]。ISLES 2015 则为缺血性卒中病灶分割提供多序列 MRI 基准，常被用于跨病种验证[53]。各数据集的规模、模态与标注协议汇总于表 3。

**表 3 常用数据集汇总表**

| 数据集 | 规模 | 模态 | 说明 | 引用 |
|---|---|---|---|---|
| BraTS 2018 | 285 例（210 高级别 + 75 低级别胶质瘤） | T1、T1ce、T2、FLAIR | 经典版本，大量方法的比较基准 | [3,4,13] |
| BraTS 2019 | 335 例（259 高级别 + 76 低级别） | 同上 | 规模扩大 | [13] |
| BraTS 2020 | 369 例 | 同上 | 规模进一步扩大 | [13] |
| BraTS 2021 | 1251 例训练 + 219 例验证 | 同上 | 与 RSNA-ASNR 合作，引入 MGMT 分子标志物任务 | [50,14] |
| BraTS 2023 | 1251 例三维 MRI（成年胶质瘤子任务） | 同上 | 扩展至儿童肿瘤、低场强 MRI 等多子任务 | [40] |
| MSD（脑肿瘤子任务） | 484 例训练 / 266 例测试 | T1、T1ce、T2、FLAIR | 医学分割十项全能，检验骨干通用性 | [51,13] |
| FeTS | 大规模多机构联邦胶质瘤数据 | 多模态 MRI | 联邦学习场景，隐私保护训练基准 | [52] |
| ISLES 2015 | SISS：28 训练 / 36 测试；SPES：30 训练 / 20 测试 | FLAIR、T1、T2、DWI 等 | 缺血性卒中病灶分割，跨病种验证 | [53,13] |

图 8 给出 BraTS 2020 训练集中一例高级别胶质瘤的四模态影像与专家标注示例，可直观看到各模态对不同肿瘤组织的敏感性差异。

![图8 BraTS 数据示例](figures/fig8_brats_example.png)

**图 8** BraTS 2020 训练集示例（BraTS20_Training_001，轴位第 67 层，数据来自 BraTS 2020 公开训练集[3]）。左起依次为 T1、T1ce、T2、FLAIR 及叠加专家标注的 FLAIR。标注中：<span style="color:#D55E00">■</span>、<span style="color:#009E73">■</span>、<span style="color:#CC79A7">■</span> 分别代表坏死/非增强肿瘤、瘤周水肿与增强肿瘤。

### 4.3 评价指标

脑肿瘤分割的主流指标为 Dice 相似系数[54]与 95% Hausdorff 距离（HD95）。对预测分割 $P$ 与真值 $G$，Dice 定义为

$$\mathrm{Dice}(P,G)=\frac{2|P\cap G|}{|P|+|G|},$$

衡量预测与真值的体积重叠程度，对小目标天然敏感；HD95 为预测与真值表面点集间距离的 95 分位数，刻画边界误差且较 HD100 对离群点更稳健。Taha 与 Hanbury 系统分析了三维医学分割指标的选择依据，指出应根据任务目的组合使用重叠类与边界类指标[55]；Maier-Hein 等进一步提出了图像分析验证的指标选择规范[56]。此外，参数量、FLOPs、训练/推理显存与推理时延常用于衡量骨干效率，MONAI[57]等开源框架为统一评测提供了工具基础。

## 5 定量性能综述

为保证可比性，本节仅汇总各方法**原文报告**的 Dice 分数，并逐一注明数据集版本、评测协议与数值出处。需要强调：不同论文的数据划分与训练协议并不完全一致，跨表数值不构成严格同条件对比，仅供横向参考。

**表 4 代表性骨干网络在 BraTS 基准上的 Dice（%）对比**

*表 4a：BraTS 2021 训练集五折交叉验证（数据引自 SwinUNETR 原文[14]表 2，各方法在同划分下由原作者复现）*

| 方法 | 骨干类别 | ET | WT | TC | 平均 |
|---|---|---|---|---|---|
| SwinUNETR[14] | Transformer | 89.1 | 93.3 | 91.7 | 91.3 |
| nnU-Net[27] | CNN | 88.3 | 92.7 | 91.3 | 90.8 |
| SegResNet[26] | CNN | 88.3 | 92.7 | 91.3 | 90.7 |
| TransBTS[35] | Transformer | 86.8 | 91.1 | 89.8 | 89.1 |

*表 4b：BraTS 2019/2020 验证集（数据引自 TransBTS 原文[35]表 1、表 2；TransBTS 含测试时增强）*

| 方法 | 骨干类别 | BraTS 2019 ET/WT/TC | BraTS 2020 ET/WT/TC |
|---|---|---|---|
| 3D U-Net[20] | CNN | 70.86 / 87.38 / 72.48 | 68.76 / 84.11 / 79.06 |
| V-Net[21] | CNN | 73.89 / 88.73 / 76.56 | 61.79 / 84.63 / 75.26 |
| Attention U-Net[23] | CNN | 75.96 / 88.81 / 77.20 | — |
| TransBTS[35] | Transformer | 78.93 / 90.00 / 81.94 | 78.73 / 90.09 / 81.73 |

注：TransBTS 参数量 32.99M、FLOPs 333G；其轻量版仅 15.14M 参数、208G FLOPs，性能仅轻微下降[35]。

*表 4c：BraTS 2023（数据引自 SegMamba 原文[40]表 2，各方法在同设置下由原作者重训）*

| 方法 | 骨干类别 | WT | TC | ET | 平均 | HD95（平均） |
|---|---|---|---|---|---|---|
| SegMamba[40] | Mamba | 93.61 | 92.65 | 87.71 | 91.32 | 3.56 |
| SwinUNETR-V2 | Transformer | 93.35 | 89.65 | 85.17 | 89.39 | 4.51 |
| 3D UX-Net[29] | CNN | 93.13 | 90.03 | 85.91 | 89.69 | 4.81 |
| SwinUNETR[14] | Transformer | 92.71 | 87.79 | 84.21 | 88.23 | 4.70 |
| MedNeXt[30] | CNN | 92.41 | 87.75 | 83.96 | 88.04 | 4.72 |
| UNETR[31] | Transformer | 92.19 | 86.39 | 84.48 | 87.68 | 5.49 |
| SegResNet[26] | CNN | 92.02 | 89.10 | 83.66 | 88.26 | 4.01 |

*表 4d：BraTS 2021 五折交叉验证平均 DSC（数据引自 MedNeXt 原文[30]，为三个子区域 DSC 的平均值，各方法由原作者在同设置下训练；该表与表 4a 同名方法的数值差异源于两篇原文采用不同的折划分与训练配置，两表不构成同一基准）*

| 方法 | 骨干类别 | 平均 DSC |
|---|---|---|
| MedNeXt-M[30] | CNN | 91.57 |
| nnU-Net[27] | CNN | 91.23 |
| TransBTS[35] | Transformer | 90.66 |
| 3D-UX-Net[29] | CNN | 90.63 |
| SwinUNETR[14] | Transformer | 90.48 |
| nnFormer[36] | Transformer | 90.42 |
| UNETR[31] | Transformer | 89.65 |

效率维度上，除表注中 TransBTS 的参数量数据外，SegMamba 原文的消融实验（128³ 输入）显示 Mamba 核心模块的训练显存（约 17.6 GB）不足同级 SwinTransformer 模块（约 33.2 GB）的六成，而标准全局自注意力在该分辨率下无法运行[40]；这印证了线性复杂度骨干在三维高分辨率场景的实际意义。

从上述已核实数据可以观察到三点规律：

1. **范式间差距小于直觉预期。** 在 BraTS 2021 同划分对比中，纯 CNN 的 nnU-Net（90.8%）与 Transformer 骨干 SwinUNETR（91.3%）的平均 Dice 差距不足 1 个百分点[14]；在 MedNeXt 的同设置实验中，现代化 CNN 骨干 MedNeXt-M（91.57%）甚至反超了全部 Transformer 基线（注意其实验协议与表 4a 不同，见表 4d 注）[30]。这说明在中等规模的 BraTS 数据上，训练策略与工程细节的贡献可与架构创新相当。
2. **效率优势是新一代骨干的核心卖点。** Mamba 骨干 SegMamba 在 BraTS 2023 同设置重训对比中以 91.32% 的平均 Dice 位居榜首，且训练显存明显低于同级 Transformer 模块[40]；轻量版 TransBTS 以不到一半的参数量维持了几乎不变的精度[35]。
3. **ET 子区域区分度最高。** 各表中 ET 的方法间差距普遍大于 WT（如表 4c 中 WT 极差约 1.6 个百分点，而 ET 极差约 4 个百分点），提示增强肿瘤这一小目标区域是检验骨干表征能力的关键场景。

## 6 挑战与展望

### 6.1 模态缺失场景下的骨干鲁棒性

临床实际中常因扫描协议差异、对比剂禁忌或伪影导致部分序列缺失[13]。HeMIS 通过逐模态编码加统计量（均值与方差）融合实现缺失容忍[58]；特征解耦与门控融合[59]、风格匹配知识蒸馏（SMU-Net）[60]、掩码自编码预训练（M3AE）[61]等工作分别从特征、蒸馏与自监督角度缓解该问题。已有系统综述表明，融合多种补偿策略是更稳健的方向[13]。面向模态缺失场景设计"天生鲁棒"的骨干（如逐模态独立编码 + 任意子集融合的架构），并使 Transformer/Mamba 骨干具备对缺失 token 的天然容忍性，是架构层面尚未充分解决的问题。

### 6.2 三维计算成本与轻量化

三维高分辨率输入使 Transformer 与 Mamba 骨干的显存开销成为临床部署的现实约束：全局自注意力在 128³ 输入下即已显存溢出[40]。轻量化方向包括高效注意力变体[38]、混合 CNN–SSM 块[39]、轻量骨干设计[35]，以及知识蒸馏与网络压缩。如何在精度、显存与推理时延之间取得平衡，需要更多面向部署的系统性评测与统一报告规范。

### 6.3 预训练范式与跨中心泛化

自监督预训练[34]与基础模型[49]显示了数据规模红利，但医学影像的跨中心域偏移（设备、场强、协议）会削弱预训练收益。联邦学习[52]为多中心训练提供了隐私保护路径。面向脑肿瘤分割的领域自适应预训练骨干、以及预训练目标与分割任务的匹配性研究，值得深入探索。

### 6.4 可解释性与临床可信度

分割网络的黑箱特性阻碍临床采纳。注意力图、特征可视化虽可提供线索，但与放射科医师的语义体系仍存在鸿沟。将影像组学先验与分子病理标志物（如 IDH、MGMT，参见 WHO CNS5[2]）引入骨干设计，使中间特征对应可解释的影像语义，是提升可解释性与临床价值的潜在方向。

### 6.5 评测规范与可复现性

不同工作的数据划分、预处理与集成策略差异明显，削弱了横向对比的有效性。nnU-Net[27]与 MONAI[57]等框架以及指标选择规范[56]为标准化评测奠定了基础；呼吁社区在报告 Dice 的同时统一公布数据划分、参数量、FLOPs、显存与推理时延，并优先采用同设置重训的对比方式。

## 7 总结

本文以骨干网络架构演进为主线，将脑肿瘤 MRI 分割方法划分为 CNN、Transformer、Mamba 状态空间模型与基础模型/预训练四大范式，系统梳理了各范式的代表工作、创新点与局限，总结了公开数据集与评价协议，并在统一口径下汇总了原文报告的性能与效率数据。分析表明：全局建模能力与计算效率的权衡是骨干演进的核心驱动力，而预训练范式正在重塑性能增益的来源；在中等规模数据上，架构差距小于训练策略的影响。面向未来，模态缺失鲁棒性、轻量化部署、跨中心泛化与可解释性将是脑肿瘤分割骨干网络研究的关键议题。

---

## 参考文献



[1] Ostrom Q T, Price M, Neff C, 等. CBTRUS Statistical Report: Primary Brain and Other Central Nervous System Tumors Diagnosed in the United States in 2016—2020[J]. Neuro-Oncology, 2023, 25(Supplement_4): iv1-iv99. DOI: 10.1093/neuonc/noad149.

[2] Louis D N, Perry A, Wesseling P, 等. The 2021 WHO Classification of Tumors of the Central Nervous System: a summary[J]. Neuro-Oncology, 2021, 23(8): 1231-1251. DOI: 10.1093/neuonc/noab106.

[3] Menze B H, Jakab A, Bauer S, 等. The Multimodal Brain Tumor Image Segmentation Benchmark (BRATS)[J]. IEEE Transactions on Medical Imaging, 2015, 34(10): 1993-2024. DOI: 10.1109/tmi.2014.2377694.

[4] Bakas S, Akbari H, Sotiras A, 等. Advancing The Cancer Genome Atlas glioma MRI collections with expert segmentation labels and radiomic features[J]. Scientific Data, 2017, 4(1). DOI: 10.1038/sdata.2017.117.

[5] Long J, Shelhamer E, Darrell T. Fully convolutional networks for semantic segmentation[C]//2015 IEEE Conference on Computer Vision and Pattern Recognition (CVPR). 2015: 3431-3440. DOI: 10.1109/cvpr.2015.7298965.

[6] Ronneberger O, Fischer P, Brox T. U-Net: Convolutional Networks for Biomedical Image Segmentation[C]//Lecture Notes in Computer Science. 2015: 234-241. DOI: 10.1007/978-3-319-24574-4_28.

[7] Bakas S, Reyes M, Jakab A, 等. Identifying the Best Machine Learning Algorithms for Brain Tumor Segmentation, Progression Assessment, and Overall Survival Prediction in the BRATS Challenge[EB/OL]. (2018)[2026-12-12]. https://arxiv.org/abs/1811.02629. DOI: 10.48550/arXiv.1811.02629.

[8] Krizhevsky A, Sutskever I, Hinton G E. ImageNet classification with deep convolutional neural networks[J]. Communications of the ACM, 2017, 60(6): 84-90. DOI: 10.1145/3065386.

[9] Simonyan K, Zisserman A. Very Deep Convolutional Networks for Large-Scale Image Recognition[EB/OL]. (2014)[2026-12-12]. https://arxiv.org/abs/1409.1556. DOI: 10.48550/arXiv.1409.1556.

[10] Dosovitskiy A, Beyer L, Kolesnikov A, 等. An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale[EB/OL]. (2020)[2026-12-12]. https://arxiv.org/abs/2010.11929. DOI: 10.48550/arXiv.2010.11929.

[11] Gu A, Dao T. Mamba: Linear-Time Sequence Modeling with Selective State Spaces[EB/OL]. (2023)[2026-12-12]. https://arxiv.org/abs/2312.00752. DOI: 10.48550/arXiv.2312.00752.

[12] Kirillov A, Mintun E, Ravi N, 等. Segment Anything[C]//2023 IEEE/CVF International Conference on Computer Vision (ICCV). 2023: 3992-4003. DOI: 10.1109/iccv51070.2023.00371.

[13] Azad R, Dehghanmanshadi M, Khosravi N, 等. Addressing Missing Modality Challenges in MRI Images: A Comprehensive Review[J]. Computational Visual Media, 2025, 11(2): 241-268. DOI: 10.26599/cvm.2025.9450399.

[14] Hatamizadeh A, Nath V, Tang Y, 等. Swin UNETR: Swin Transformers for Semantic Segmentation of Brain Tumors in MRI Images[C]//Lecture Notes in Computer Science. 2022: 272-284. DOI: 10.1007/978-3-031-08999-2_22.

[15] He K, Zhang X, Ren S, 等. Deep Residual Learning for Image Recognition[C]//2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR). 2016: 770-778. DOI: 10.1109/cvpr.2016.90.

[16] Huang G, Liu Z, Van D M L, 等. Densely Connected Convolutional Networks[C]//2017 IEEE Conference on Computer Vision and Pattern Recognition (CVPR). 2017: 2261-2269. DOI: 10.1109/cvpr.2017.243.

[17] Vaswani A, Shazeer N, Parmar N, 等. Attention Is All You Need[EB/OL]. (2017)[2026-12-12]. https://arxiv.org/abs/1706.03762. DOI: 10.48550/arXiv.1706.03762.

[18] Liu Z, Lin Y, Cao Y, 等. Swin Transformer: Hierarchical Vision Transformer using Shifted Windows[C]//2021 IEEE/CVF International Conference on Computer Vision (ICCV). 2021: 9992-10002. DOI: 10.1109/iccv48922.2021.00986.

[19] Kamnitsas K, Ledig C, Newcombe V F, 等. Efficient multi-scale 3D CNN with fully connected CRF for accurate brain lesion segmentation[J]. Medical Image Analysis, 2017, 36: 61-78. DOI: 10.1016/j.media.2016.10.004.

[20] Çiçek Ö, Abdulkadir A, Lienkamp S S, 等. 3D U-Net: Learning Dense Volumetric Segmentation from Sparse Annotation[C]//Lecture Notes in Computer Science. 2016: 424-432. DOI: 10.1007/978-3-319-46723-8_49.

[21] Milletari F, Navab N, Ahmadi S. V-Net: Fully Convolutional Neural Networks for Volumetric Medical Image Segmentation[C]//2016 Fourth International Conference on 3D Vision (3DV). 2016: 565-571. DOI: 10.1109/3dv.2016.79.

[22] Zhou Z, Rahman S M M, Tajbakhsh N, 等. UNet++: A Nested U-Net Architecture for Medical Image Segmentation[C]//Lecture Notes in Computer Science. 2018: 3-11. DOI: 10.1007/978-3-030-00889-5_1.

[23] Oktay O, Schlemper J, Folgoc L L, 等. Attention U-Net: Learning Where to Look for the Pancreas[EB/OL]. (2018)[2026-12-12]. https://arxiv.org/abs/1804.03999. DOI: 10.48550/arXiv.1804.03999.

[24] Valanarasu J M J, Sindagi V A, Hacihaliloglu I, 等. KiU-Net: Towards Accurate Segmentation of Biomedical Images Using Over-Complete Representations[C]//Lecture Notes in Computer Science. 2020: 363-373. DOI: 10.1007/978-3-030-59719-1_36.

[25] Chen L, Zhu Y, Papandreou G, 等. Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation[C]//Lecture Notes in Computer Science. 2018: 833-851. DOI: 10.1007/978-3-030-01234-2_49.

[26] Myronenko A. 3D MRI Brain Tumor Segmentation Using Autoencoder Regularization[C]//Lecture Notes in Computer Science. 2019: 311-320. DOI: 10.1007/978-3-030-11726-9_28.

[27] Isensee F, Jaeger P F, Kohl S A A, 等. nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation[J]. Nature Methods, 2020, 18(2): 203-211. DOI: 10.1038/s41592-020-01008-z.

[28] Liu Z, Mao H, Wu C, 等. A ConvNet for the 2020s[C]//2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). 2022: 11966-11976. DOI: 10.1109/cvpr52688.2022.01167.

[29] Lee H H, Bao S, Huo Y, 等. 3D UX-Net: A Large Kernel Volumetric ConvNet Modernizing Hierarchical Transformer for Medical Image Segmentation[EB/OL]. (2022)[2026-12-12]. https://arxiv.org/abs/2209.15076. DOI: 10.48550/arXiv.2209.15076.

[30] Roy S, Koehler G, Ulrich C, 等. MedNeXt: Transformer-Driven Scaling of ConvNets for Medical Image Segmentation[C]//Lecture Notes in Computer Science. 2023: 405-415. DOI: 10.1007/978-3-031-43901-8_39.

[31] Hatamizadeh A, Tang Y, Nath V, 等. UNETR: Transformers for 3D Medical Image Segmentation[C]//2022 IEEE/CVF Winter Conference on Applications of Computer Vision (WACV). 2022: 1748-1758. DOI: 10.1109/wacv51458.2022.00181.

[32] Cao H, Wang Y, Chen J, 等. Swin-Unet: Unet-like Pure Transformer for Medical Image Segmentation[EB/OL]. (2021)[2026-12-12]. https://arxiv.org/abs/2105.05537. DOI: 10.48550/arXiv.2105.05537.

[33] Huang X, Deng Z, Li D, 等. MISSFormer: An Effective Medical Image Segmentation Transformer[EB/OL]. (2021)[2026-12-12]. https://arxiv.org/abs/2109.07162. DOI: 10.48550/arXiv.2109.07162.

[34] Tang Y, Yang D, Li W, 等. Self-Supervised Pre-Training of Swin Transformers for 3D Medical Image Analysis[C]//2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). 2022: 20698-20708. DOI: 10.1109/cvpr52688.2022.02007.

[35] Wang W, Chen C, Ding M, 等. TransBTS: Multimodal Brain Tumor Segmentation Using Transformer[C]//Lecture Notes in Computer Science. 2021: 109-119. DOI: 10.1007/978-3-030-87193-2_11.

[36] Zhou H, Guo J, Zhang Y, 等. nnFormer: Interleaved Transformer for Volumetric Segmentation[EB/OL]. (2021)[2026-12-12]. https://arxiv.org/abs/2109.03201. DOI: 10.48550/arXiv.2109.03201.

[37] Xie Y, Zhang J, Shen C, 等. CoTr: Efficiently Bridging CNN and Transformer for 3D Medical Image Segmentation[C]//Lecture Notes in Computer Science. 2021: 171-180. DOI: 10.1007/978-3-030-87199-4_16.

[38] Shaker A, Maaz M, Rasheed H, 等. UNETR++: Delving Into Efficient and Accurate 3D Medical Image Segmentation[J]. IEEE Transactions on Medical Imaging, 2024, 43(9): 3377-3390. DOI: 10.1109/tmi.2024.3398728.

[39] Ma J, Li F, Wang B. U-Mamba: Enhancing Long-range Dependency for Biomedical Image Segmentation[EB/OL]. (2024)[2026-12-12]. https://arxiv.org/abs/2401.04722. DOI: 10.48550/arXiv.2401.04722.

[40] Xing Z, Ye T, Yang Y, 等. SegMamba: Long-Range Sequential Modeling Mamba for 3D Medical Image Segmentation[C]//Lecture Notes in Computer Science. 2024: 578-588. DOI: 10.1007/978-3-031-72111-3_54.

[41] Wang Z, Zheng J, Zhang Y, 等. Mamba-UNet: UNet-Like Pure Visual Mamba for Medical Image Segmentation[EB/OL]. (2024)[2026-12-12]. https://arxiv.org/abs/2402.05079. DOI: 10.48550/arXiv.2402.05079.

[42] Ali D, Mian A, Akhtar N, 等. DRBD-Mamba for Robust and Efficient Brain Tumor Segmentation with Analytical Insights[EB/OL]. (2025)[2026-12-12]. https://arxiv.org/abs/2510.14383. DOI: 10.48550/arXiv.2510.14383.

[43] Elsayed A, Jaheen A, Yaqub M. MMRINet: Efficient Mamba-Based Segmentation with Dual-Path Refinement for Low-Resource MRI Analysis[EB/OL]. (2025)[2026-12-12]. https://arxiv.org/abs/2511.12193. DOI: 10.48550/arXiv.2511.12193.

[44] Tao H, Wang H, Zhang F. MHMamba: Multi-Head Mamba for 3D Brain Tumor Segmentation[EB/OL]. (2026)[2026-12-12]. https://arxiv.org/abs/2605.16464. DOI: 10.48550/arXiv.2605.16464.

[45] Chen S, Ma K, Zheng Y. Med3D: Transfer Learning for 3D Medical Image Analysis[EB/OL]. (2019)[2026-12-12]. https://arxiv.org/abs/1904.00625. DOI: 10.48550/arXiv.1904.00625.

[46] Zhou Z, Sodha V, Rahman S M M, 等. Models Genesis: Generic Autodidactic Models for 3D Medical Image Analysis[C]//Lecture Notes in Computer Science. 2019: 384-393. DOI: 10.1007/978-3-030-32251-9_42.

[47] He K, Chen X, Xie S, 等. Masked Autoencoders Are Scalable Vision Learners[C]//2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). 2022: 15979-15988. DOI: 10.1109/cvpr52688.2022.01553.

[48] Ma J, He Y, Li F, 等. Segment anything in medical images[J]. Nature Communications, 2024, 15(1). DOI: 10.1038/s41467-024-44824-z.

[49] Wang H, Guo S, Ye J, 等. SAM-Med3D: Towards General-purpose Segmentation Models for Volumetric Medical Images[EB/OL]. (2023)[2026-12-12]. https://arxiv.org/abs/2310.15161. DOI: 10.48550/arXiv.2310.15161.

[50] Baid U, Ghodasara S, Mohan S, 等. The RSNA-ASNR-MICCAI BraTS 2021 Benchmark on Brain Tumor Segmentation and Radiogenomic Classification[EB/OL]. (2021)[2026-12-12]. https://arxiv.org/abs/2107.02314. DOI: 10.48550/arXiv.2107.02314.

[51] Simpson A L, Antonelli M, Bakas S, 等. A large annotated medical image dataset for the development and evaluation of segmentation algorithms[EB/OL]. (2019)[2026-12-12]. https://arxiv.org/abs/1902.09063. DOI: 10.48550/arXiv.1902.09063.

[52] Pati S, Baid U, Edwards B, 等. Federated learning enables big data for rare cancer boundary detection[J]. Nature Communications, 2022, 13(1). DOI: 10.1038/s41467-022-33407-5.

[53] Maier O, Menze B H, von D G J, 等. ISLES 2015 - A public evaluation benchmark for ischemic stroke lesion segmentation from multispectral MRI[J]. Medical Image Analysis, 2017, 35: 250-269. DOI: 10.1016/j.media.2016.07.009.

[54] Dice L R. Measures of the Amount of Ecologic Association Between Species[J]. Ecology, 1945, 26(3): 297-302. DOI: 10.2307/1932409.

[55] Taha A A, Hanbury A. Metrics for evaluating 3D medical image segmentation: analysis, selection, and tool[J]. BMC Medical Imaging, 2015, 15(1). DOI: 10.1186/s12880-015-0068-x.

[56] Maier-Hein L, Reinke A, Godau P, 等. Metrics reloaded: recommendations for image analysis validation[J]. Nature Methods, 2024, 21(2): 195-212. DOI: 10.1038/s41592-023-02151-z.

[57] Cardoso M J, Li W, Brown R, 等. MONAI: An open-source framework for deep learning in healthcare[EB/OL]. (2022)[2026-12-12]. https://arxiv.org/abs/2211.02701. DOI: 10.48550/arXiv.2211.02701.

[58] Havaei M, Guizard N, Chapados N, 等. HeMIS: Hetero-Modal Image Segmentation[C]//Lecture Notes in Computer Science. 2016: 469-477. DOI: 10.1007/978-3-319-46723-8_54.

[59] Chen C, Dou Q, Jin Y, 等. Robust Multimodal Brain Tumor Segmentation via Feature Disentanglement and Gated Fusion[C]//Lecture Notes in Computer Science. 2019: 447-456. DOI: 10.1007/978-3-030-32248-9_50.

[60] Azad R, Khosravi N, Dehghanmanshadi M, 等. SMU-Net: Style matching U-Net for brain tumor segmentation with missing modalities[EB/OL]. (2022)[2026-12-12]. https://arxiv.org/abs/2204.02961. DOI: 10.48550/arXiv.2204.02961.

[61] Liu H, Wei D, Lu D, 等. M3AE: Multimodal Representation Learning for Brain Tumor Segmentation with Missing Modalities[J]. Proceedings of the AAAI Conference on Artificial Intelligence, 2023, 37(2): 1657-1665. DOI: 10.1609/aaai.v37i2.25253.