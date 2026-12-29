# 低光照图像增强（LLIE）相关研究进展综述（精简版）

> 由 `agent/agent.py` 自动生成；完整版（140 篇逐篇抽取 + 全量参考文献）见 `agent产生的相关进展综述.md`。
> 输入论文：Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex（CVPR 2026，arXiv:2604.10359）
> 数据来源：arXiv / OpenAlex 公开 API；大模型后端：deepseek-v4.1-flash-1214（仅基于检索结果写作）

## 摘要

围绕 Multinex 所在领域，Agent 用 8 组检索式检索并筛选出 **140 篇**相关文献（200 条原始命中 → 去重 151 → 相关 140），按 7 个主题分类综述并完成 4 个候选创新点的首轮查新。

检索到的 140 篇文献显示，低照度增强以 Retinex 分解与光照估计、端到端 CNN/Transformer/扩散模型为主，无监督/零参考与轻量化部署另有积累。研究空白集中在眩光与混合光源等复杂光谱（0 篇）、视频时序一致性（4 篇）以及多色彩空间与色度先验（13 篇）。据此给出候选创新点：C4「眩光与混合光源感知的先验掩码」直接命中零覆盖空白，新颖性最明确；C2「加性-乘性混合残差与过曝/HDR 扩展」已有一定基础，宜作补充方向。

## 1. 检索方法

| # | 检索目的 | arXiv 检索式 | 命中 |
|---|---|---|---|
| 1 | LLIE 核心检索 | `all:"low-light image enhancement"` | 15 |
| 2 | LLIE 变体写法 | `all:"low light image enhancement"` | 15 |
| 3 | Retinex 分解 | `all:"low-light" AND all:Retinex` | 15 |
| 4 | 轻量化 LLIE | `all:"low-light image enhancement" AND all:lightweight` | 15 |
| 5 | Transformer / 扩散 LLIE | `all:"low-light image enhancement" AND (all:transformer OR all:diffusion)` | 15 |
| 6 | 无监督 / 零参考 LLIE | `all:"low-light image enhancement" AND (all:unsupervised OR all:"zero-reference" OR all:"self-supervised")` | 15 |
| 7 | 曝光校正 / 欠曝增强 | `all:"exposure correction" OR all:"underexposed image enhancement"` | 15 |
| 8 | Retinex 图像增强 | `all:Retinex AND all:"image enhancement"` | 15 |

**类别分布**：Retinex 分解与光照估计 46 篇、端到端 CNN / Transformer / 扩散 46 篇、无监督 / 零参考 20 篇、轻量化与边缘部署 13 篇、其他 / 综合方法 9 篇、多色彩空间与先验引导 4 篇、综述与基准 2 篇。

**Agent 流程**：Plan（8 组检索式）→ Search（arXiv/OpenAlex）→ 去重/筛选 → Summarize（摘要抽取 + 规则分类）→ Compare（对比表）→ Gap（覆盖度统计）→ Propose & Verify（候选创新点反查）→ Write（LLM 生成中文综述 + 规则内容兜底）。

## 2. 领域背景与问题

低光照图像增强（LLIE）旨在恢复欠曝图像的自然可见度、色彩保真与结构细节。现有 SOTA 方法依赖大模型与多阶段训练， 难以部署到边缘设备；且多依赖单一色彩空间，造成亮度-颜色耦合、训练不稳定与曝光/色彩伪影。 Multinex 把 Retinex 从"重建输出"改写为"结构先验"：用 4 张解析亮度先验图与 5 张解析色度先验图组成多先验栈， 由双分支轻量融合网络分别预测亮度修正 ΔL 与颜色修正 ΔR，以加性残差 Î = I + ΔL ⊙ ΔR 输出增强结果， 以 45K（轻量版）与 0.7K（Nano 版）参数取得与重模型接近的效果。

**输入论文自述局限**：复杂光谱畸变、镜头眩光、人造光与自然光混合的场景仍较吃力；极暗场景下，解析先验可能放大传感器噪声；加性残差对过曝/高光裁剪与 HDR 恢复效果会变差。

## 3. 相关工作分类综述

### 综述与基准（2 篇）

该类别含两篇综述性工作。2020年IEEE Access的实验型综述梳理低光照图像增强方法，指出低光照图像存在亮度低、对比度低、灰度范围窄、颜色失真与噪声显著等问题，并强调其影响人眼主观视觉。2026年arXiv的NTIRE 2026挑战赛综述回顾参赛方案与最终结果，旨在筛选能输出更清晰图像的增强网络。前者为方法层面的实验性回顾，后者为赛事方案与结果汇总，共同构成该方向的综述与基准参照。检索片段仅呈现问题归纳与结果概览，未说明具体技术分类、数据集和评价指标，两篇工作的共同局限亦无法据此判断。

- **[14] Low Light Image Enhancement**（2026, arXiv）— Low Light Image Enhancement Challenge at NTIRE 2026 · [arXiv:2604.17669](https://arxiv.org/abs/2604.17669)
  - 方法：This paper presents a comprehensive review of the NTIRE 2026 Low Light Image Enhancement Challenge, highlighting the proposed solu…
- **[102] An Experiment-Based Review of**（2020, IEEE Access）— An Experiment-Based Review of Low-Light Image Enhancement Methods · [DOI:10.1109/access.2020.2992749](https://doi.org/10.1109/access.2020.2992749)
  - 方法：This paper reviews the main techniques of low-light image enhancement developed over the past decades.

### 无监督 / 零参考（20 篇）

无监督/零参考低光照增强的主要路线包括：针对真实含噪图像的解耦网络、以直方图均衡化为先验的无监督学习、自参考自适应曲线估计、零参考光照估计扩散模型，以及自监督与受控变换/非配对自条件框架；另有工作以隐式神经表示协同处理亮度退化与噪声。代表工作多通过消除配对数据依赖、构造自监督信号或引入先验与曲线 estimation 来提升真实场景适应性。共同局限是真实低光动态范围大，对比度退化与细节模糊差异显著，现有方法对未知退化桥接能力不足，且噪声抑制、细节恢复与指标/视觉友好之间难以兼顾；检索结果未说明统一量化比较。

- **[3] Toward Illumination-Guided Bilateral Grid**（2026, IEEE Access）— Toward Illumination-Guided Bilateral Grid Learning in Zero-Reference Low-Light Enhancement · [DOI:10.1109/access.2026.3659099](https://doi.org/10.1109/access.2026.3659099)
  - 方法：To address these challenges, we propose a zero-reference Retinex framework.
- **[4] CLIP-Guided Unsupervised Semantic-Aware Exposure**（2026, arXiv）— CLIP-Guided Unsupervised Semantic-Aware Exposure Correction · [arXiv:2601.19129](https://arxiv.org/abs/2601.19129)
  - 方法：To tackle the challenges, we propose a new unsupervised semantic-aware exposure correction network.

### Retinex 分解与光照估计（46 篇）

该类别主要沿Retinex分解与光照估计路线展开：Deep Retinex Decomposition（2018）将观测图像分解为反射率与光照，但依赖手工约束和参数；Structure-Revealing Robust Retinex（2018）将噪声纳入鲁棒Retinex模型；Deep Bilateral Retinex（2020）与半解耦分解（2020）关注可见性提升及视觉自然性保持；RetinexDIP（2021）尝试统一深度框架。近期工作转向无监督与解耦：2023年工作引入噪声估计、光照插值和自调节；Latent Disentanglement（2024）指出Retinex分解会引入损坏并限制增强性能；DI-Retinex（2024）强调噪声、量化误差、非线性和动态范围溢出对理论有效性的影响。共同局限在于分解假设与噪声、量化、非线性等因素不匹配，易产生分解损坏并影响细节与自然性；检索结果未说明统一数据集与定量比较结论，也未说明Multinex与该类工作的直接关系。

- **[5] Continuous Splatting meets Retinex**（2026, arXiv）— Continuous Splatting meets Retinex: Continuous Gaussian Splatting and Implicit Reflectance Modeling for Low-Li… · [arXiv:2606.16159](https://arxiv.org/abs/2606.16159)
  - 方法：This work establishes a novel continuous physical representation paradigm for low-light image enhancement.
- **[6] Dual‐Path Wavelet Transform Image**（2026, IET Image Processing）— Dual‐Path Wavelet Transform Image Exposure Correction Algorithm · [DOI:10.1049/ipr2.70312](https://doi.org/10.1049/ipr2.70312)
  - 方法：In the realm of machine vision systems, the high dynamic range environment presents numerous challenges.

### 轻量化与边缘部署（13 篇）

轻量化与边缘部署方向主要沿三条路线展开：一是以先验或预处理降低网络负担，如结合冻结预处理与深度可分离U-Net的两阶段框架、通道先验加伽马校正的轻量网络；二是从颜色空间与特征解耦切入，YUV视角的工作重新审视视觉质量与模型紧凑性的权衡；三是引入语义信息瓶颈等高效结构，缓解欠曝观测的歧义。面向移动与嵌入式设备的实时增强研究亦强调质量与算力的平衡。共同局限在于：轻量模型仍难兼顾感知质量与紧凑性，部分方法依赖标注数据或较大网络，边缘端实时性与泛化性尚待验证，检索结果未给出统一基准上的充分比较。

- **[1] Revisiting Lightweight Low-Light Image**（2026, arXiv）— Revisiting Lightweight Low-Light Image Enhancement: From a YUV Color Space Perspective · [DOI:10.48550/arxiv.2601.17349](https://doi.org/10.48550/arxiv.2601.17349)
  - 方法：Leveraging this finding, we propose a novel YUV-based paradigm that strategically restores channels using a Dual-Stream Global-Loc…
- **[2] Lightweight Low-Light Image Enhancement**（2026, arXiv）— Lightweight Low-Light Image Enhancement via Distribution-Normalizing Preprocessing and Depthwise U-Net · [DOI:10.48550/arxiv.2604.11071](https://doi.org/10.48550/arxiv.2604.11071)
  - 方法：We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achieves competitive perceptual quality w…

### 多色彩空间与先验引导（4 篇）

该类别主要沿两条路线展开：一是引入语义分割与HSV色彩空间等先验引导增强，代表工作将LIME、RetinexNet、EnlightenGAN、Zero-DCE与语义引导零样本方法SGZ进行比较，并以峰值信噪比等指标评估；二是从亮度分量入手进行曝光校正，提出亮度分量分析以区分亮度相关与亮度无关信息，另有工作将曝光问题划分为过曝与欠曝并学习校正。共同局限在于：亮度与非亮度信息的分离仍不充分，先验引导方法依赖分割或色彩空间假设；检索片段未说明其在复杂低光场景中的泛化表现与具体失败情形。

- **[45] Low-light image enhancement guided**（2024, Journal of Image and Graph…）— Low-light image enhancement guided by semantic segmentation and HSV color space · [DOI:10.11834/jig.230182](https://doi.org/10.11834/jig.230182)
  - 方法：Result The proposed method in this paper was compared with five methods,including low-light image enhancement(LIME),RetinexNet,Enl…
- **[55] Luminance Component Analysis for**（2024, arXiv）— Luminance Component Analysis for Exposure Correction · [arXiv:2411.16325](https://arxiv.org/abs/2411.16325)
  - 方法：Inspired by principal component analysis (PCA), this paper proposes an exposure correction method called luminance component analy…

### 端到端 CNN / Transformer / 扩散（46 篇）

该类别检索结果主要沿三条路线展开。其一是端到端CNN与注意力机制：CWAN引入颜色级注意力，Lightening Network将增强视为残差学习，Deep Hybrid Network采用双流混合结构，另有工作以自引导注意力加深特征提取。其二是物理启发与深度展开：Dual Degradation-Inspired Deep Unfolding强调增强模型的物理意义，Diff-Retinex则结合物理模型与生成扩散。其三是扩散模型：Wavelet-Based Diffusion试图缓解扩散恢复耗时、算力消耗大和不稳定问题。共同局限在于多数方法依赖黑盒网络、物理可解释性不足；扩散路线计算开销与稳定性仍受关注；部分任务还面临最优高光参考图像难以提供的问题。

- **[8] EAFM-Net**（2026, Diagnostics）— EAFM-Net: Exposure-Aware Feature Modulation Attention Network for Underexposed Fundus Images to Grade Diabetic… · [DOI:10.3390/diagnostics16234039](https://doi.org/10.3390/diagnostics16234039)
  - 方法：In this paper, an exposure-aware feature modulation attention network (EAFM-Net) is proposed.
- **[10] High-Quality Exposure Correction with**（2026, Accepted by IEEE Transacti…）— High-Quality Exposure Correction with Diffusion-Based Image Generation Priors · [arXiv:2608.08720](https://arxiv.org/abs/2608.08720)
  - 方法：In this paper, we propose DPEC (Diffusion Prior-based Exposure Correction), a novel framework for image exposure correction that u…

### 其他 / 综合方法（9 篇）

该类别呈现从单一亮度提升走向多因素与感知目标协同的综合路线：Decoupled Low-light Image Enhancement 关注低亮度、噪声、颜色失真等多重退化的解耦；Recognition-Oriented Low-Light Image Enhancement 以全局与像素级优化服务识别性能；ALL-E 引入美学偏好，The Loop Game 强调感知质量评估与优化闭环；曝光校正工作则分别面向空间非均匀退化及欠/过曝光统一处理。共同局限在于现有方法仍多侧重低光提升本身，对多退化耦合、人类偏好、感知质量评价和空间非均匀曝光误差考虑不足，识别场景下的增强仍具挑战。

- **[19] Rethinking Exposure Correction for**（2026, arXiv）— Rethinking Exposure Correction for Spatially Non-uniform Degradation · [arXiv:2604.04136](https://arxiv.org/abs/2604.04136)
  - 方法：To address these limitations, we propose a new exposure correction paradigm explicitly designed for spatial non-uniformity.
- **[40] Recognition-Oriented Low-Light Image Enhancement**（2025, arXiv）— Recognition-Oriented Low-Light Image Enhancement based on Global and Pixelwise Optimization · [arXiv:2501.04210](https://arxiv.org/abs/2501.04210)
  - 方法：In this paper, we propose a novel low-light image enhancement method aimed at improving the performance of recognition models.

## 4. 与 Multinex 的对比（代表性工作）

Multinex 特征：多先验解析栈 + 双分支轻量融合 + 加性 Retinex 残差（Î = I + ΔL ⊙ ΔR），45K 参数。

| 方法 | 年份 | 来源 | 类别 | 核心思路（摘要抽取） | 局限（摘要抽取） |
|---|---|---|---|---|---|
| [1] Revisiting Lightweight L… | 2026 | arXiv | 轻量化与边缘部署 | Leveraging this finding, we propose a novel YUV-based paradigm that strategicall… | 摘要未明确说明 |
| [2] Lightweight Low-Light Im… | 2026 | arXiv | 轻量化与边缘部署 | We present a lightweight two-stage framework for low-light image enhancement (LL… | 摘要未明确说明 |
| [3] Toward Illumination-Guid… | 2026 | IEEE Access | 无监督 / 零参考 | To address these challenges, we propose a zero-reference Retinex framework. | Supervised enhancement methods tend to overfit specific… |
| [4] CLIP-Guided Unsupervised… | 2026 | arXiv | 无监督 / 零参考 | To tackle the challenges, we propose a new unsupervised semantic-aware exposure… | 摘要未明确说明 |
| [5] Continuous Splatting mee… | 2026 | arXiv | Retinex 分解与光照估… | This work establishes a novel continuous physical representation paradigm for lo… | 摘要未明确说明 |
| [6] Dual‐Path Wavelet Transf… | 2026 | IET Image Processing | Retinex 分解与光照估… | In the realm of machine vision systems, the high dynamic range environment prese… | 摘要未明确说明 |
| [7] EA-IID | 2026 | Proceedings of the 3… | Retinex 分解与光照估… | Most existing methods directly learn an RGB-to-RGB mapping without explicitly se… | 摘要未明确说明 |
| [8] EAFM-Net | 2026 | Diagnostics | 端到端 CNN / Tran… | In this paper, an exposure-aware feature modulation attention network (EAFM-Net)… | 摘要未明确说明 |
| [9] EvLIR | 2026 | arXiv | Retinex 分解与光照估… | We propose EvLIR, a temporal-residual enhancement framework that learns illumina… | 摘要未明确说明 |
| [10] High-Quality Exposure Co… | 2026 | Accepted by IEEE Tra… | 端到端 CNN / Tran… | In this paper, we propose DPEC (Diffusion Prior-based Exposure Correction), a no… | However, their successful application to exposure corre… |

## 5. 研究空白（Gap）

| 研究方向 | 涉及论文 | 占比 |
|---|---|---|
| 极暗场景噪声放大 / 噪声感知增强 | 60/140 | 42.9% |
| 过曝 / 高光 / HDR 恢复 | 23/140 | 16.4% |
| 眩光 / 混合光源 / 复杂光谱 | 0/140 | 0.0% |
| 视频 / 时序一致性 | 4/140 | 2.9% |
| 轻量化 / 边缘部署 | 51/140 | 36.4% |
| 多色彩空间 / 色度先验 | 13/140 | 9.3% |

- 眩光/混合光源/复杂光谱：语料覆盖0/140，代表工作为空，属统计空白；与Multinex自述的镜头眩光、人造光与自然光混合、复杂光谱畸变吃力直接对应。
- 过曝/高光/HDR恢复：23/140，低于噪声感知60/140和轻量化51/140，覆盖相对不足；难以系统比较加性残差在过曝/高光裁剪与HDR恢复中的退化。
- 视频/时序一致性：4/140，覆盖极低；检索结果未说明Multinex在视频场景的表现，其暗场噪声与混合光局限能否保持时序稳定缺少证据。
- 多色彩空间/色度先验：13/140，覆盖有限；Multinex虽为代表工作，但检索结果未说明相关先验对复杂光谱与极暗噪声放大的缓解程度。

## 6. 候选创新点与查新结论

### C1：噪声感知的先验门控（面向极暗场景） —— 撞车风险高（建议调整）

- **空白**：极暗场景下解析先验会放大传感器噪声（Multinex 自述局限）
- **设想**：在光照/色度先验进入融合分支前，引入噪声估计图（高频残差或小波噪声估计）作为门控， 自适应衰减低信噪比区域的先验权重，并对亮度修正 ΔL 施加噪声感知的平滑约束， 使极暗场景下"提亮"与"抑噪"解耦。
- **查新**：`all:"low-light image enhancement" AND (all:noise OR all:denoising) AND all:prior`，命中 8 篇，最高关键词覆盖度 0.67
- **最相近工作**：Seeing Through the Noisy Dark: Towards Real-world Low-Light Image Enha…（2022, 覆盖度 0.67）；Single-Stage Signal Attenuation Diffusion Model for Low-Light Image En…（2026, 覆盖度 0.50）
- **LLM 分析**：1) 撞车判断：仅凭标题与关键词覆盖度不能判定。2022年工作覆盖度0.67，指向真实暗光增强与去噪联合，但检索结果未说明其是否以噪声估计图门控先验；两篇2026年论文分别涉及信号衰减扩散与颜色/亮度先验，是否在融合前衰减低信噪比区域权重亦未说明。不能确认撞车，亦不可排除。2) 差异点：本方案以噪声估计图为门控、在融合分支前衰减低信噪比区域先验权重、对ΔL施加噪声感知平滑，属先验准入控制，不同于上述端到端或扩散式联合增强去噪。可强化门控位置与噪声估计方式的界定，并与扩散类先验工作作方法级对比。3) 三性初评：新颖性初判可，需全文核查覆盖度最高文献；创造性取决于是否超出常规噪声/置信度加权，检索结果未说明；实用性有明确应用价值，效果数据检索结果未说明。

### C2：加性-乘性混合残差与过曝/HDR 扩展 —— 未发现高度相似工作

- **空白**：加性残差对过曝/高光裁剪与 HDR 恢复效果变差（Multinex 自述局限）
- **设想**：将单一加性残差推广为可学习的加性-乘性混合残差（低照度区域用加性、过曝/高光区域用乘性收缩）， 并引入高光掩码与 HDR tone-mapping 约束，把方法从欠曝增强扩展到过曝校正与 HDR 场景。
- **查新**：`all:"low-light image enhancement" AND (all:overexposure OR all:HDR OR all:highlight)`，命中 8 篇，最高关键词覆盖度 0.33
- **最相近工作**：Joint Correcting and Refinement for Balanced Low-Light Image Enhanceme…（2023, 覆盖度 0.33）；Continuous Splatting meets Retinex: Continuous Gaussian Splatting and…（2026, 覆盖度 0.17）
- **LLM 分析**：1) 撞车判断：三篇最相近工作标题与摘要片段均未明确出现“加性-乘性混合残差”“高光掩码”或HDR tone-mapping约束，检索结果未说明其是否已实现该组合；其中Joint Correcting and Refinement提及“校正与细化”及平衡增强，存在部分重叠可能，需核查全文，暂不能判定撞车。 2) 差异点与可强化之处：本方案的区别在于残差形式本身——低照度区加性、过曝/高光区乘性收缩，并以可学习门控与高光掩码显式切换，再叠加HDR约束；最相近工作关键词覆盖度仅0.33/0.17/0.17，主题偏Retinex、事件协作或数据集，未体现该机制。可强化为：明确掩码驱动分支激活规则、乘性收缩的物理动机及过曝/HDR消融实验，避免与一般“过曝校正”泛化区分。 3) 三性初评：新颖性上，检索结果未显示相同残差+掩码+HDR约束组合，初评具备一定新颖性，但需全文核查；创造性上，属对加性残差的结构性扩展，是否非显而易见检索结果未说明；实用性上，过曝校正与HDR场景需求明确，初评较好，但检索结果未给出效果数据，无法量化。

### C3：时序一致的视频低光增强残差 —— 撞车风险高（建议调整）

- **空白**：Multinex 仅处理单帧图像，视频逐帧增强会产生闪烁；论文 limitation 未涉及时序
- **设想**：把加性 Retinex 残差扩展到视频：以相邻帧的 ΔL/ΔR 时序一致性损失与光流对齐约束， 复用单帧先验栈并在时间维做残差平滑，实现轻量、无闪烁的视频低光增强。
- **查新**：`all:"low-light" AND all:video AND all:enhancement`，命中 8 篇，最高关键词覆盖度 1.00
- **最相近工作**：FastLLVE: Real-Time Low-Light Video Enhancement with Intensity-Aware L…（2023, 覆盖度 1.00）；TempRetinex: Retinex-based Unsupervised Enhancement for Low-light Vide…（2025, 覆盖度 0.80）
- **LLM 分析**：1) 撞车判断：FastLLVE 为查找表式实时增强，是否涉及时序一致性检索结果未说明；TempRetinex 同属 Retinex 视频增强，最接近，是否用加性残差与光流对齐未说明；Light-VQA 属质量评价。未见完整撞车，需补查 TempRetinex 全文。 2) 差异点：本方案把单帧加性 Retinex 残差扩展至视频，以帧间 ΔL/ΔR 一致性损失、光流对齐与时间维残差平滑抑制闪烁并复用单帧先验栈，区别于查找表与无监督 Retinex 路线。 3) 三性：新颖性——未见相同组合，属组合式改进；创造性——单帧残差先验迁移至视频是否非显而易见未说明；实用性——面向逐帧闪烁，可实施性较好，轻量性无数据支撑。

### C4：眩光与混合光源感知的先验掩码 —— 未发现高度相似工作

- **空白**：复杂光谱畸变、镜头眩光、人造光与自然光混合的场景仍较吃力（Multinex 自述局限）
- **设想**：在解析先验栈之外增加眩光/光源掩码分支：由高亮连通域与局部色温估计得到光源掩码， 对眩光区域与混合色温区域分别调制光照先验与色度先验的权重， 使轻量融合网络在复杂光源下不被局部过亮或色偏主导。
- **查新**：`all:"low-light" AND (all:glare OR all:flare OR all:"mixed light" OR all:"artificial light")`，命中 8 篇，最高关键词覆盖度 0.33
- **最相近工作**：Generate, Align, and Restore: MLLM-Empowered Diffusion for Generalizab…（2026, 覆盖度 0.33）；NDELS: A Novel Approach for Nighttime Dehazing, Low-Light Enhancement,…（2023, 覆盖度 0.33）
- **LLM 分析**：1) 撞车判断：三篇最相近工作关键词覆盖度均为0.33，且检索结果未给出其方法细节，是否已构建眩光/光源掩码并调制先验权重，检索结果未说明。仅从标题看，GAR 属 MLLM+扩散的通用低光增强，NDELS 含“光抑制”环节，Real Flare Removal 侧重眩光去除流水线与基准，均未显示与本方案相同的掩码—先验权重调制机制，暂不能判定撞车。 2) 差异点与可强化之处：本方案不做眩光去除或生成式恢复，而是在解析先验栈上增加掩码分支，由高亮连通域与局部色温估计生成光源掩码，对眩光区与混合色温区分别调制光照先验和色度先验权重，服务轻量融合网络。建议进一步明确掩码生成规则、两类区域的判定阈值与权重调制函数，并与 NDELS 的“光抑制”作逐项对比以拉开距离。 3) 三性初评：新颖性取决于是否已有“掩码调制先验权重”的公开方案，检索结果未说明，需补充检索；创造性需论证该组合非显而易见；实用性方面，针对复杂光源下低光增强有明确应用价值，初评偏正面。

## 7. 结论

- 检索筛选得到 140 篇相关文献，主流路线集中在 Retinex 分解、端到端 CNN/Transformer/扩散、无监督/零参考与轻量化。
- 覆盖度最低的方向：眩光/混合光源（0/140）、视频时序一致性（4/140）、多色彩空间（13/140）。
- 4 个候选创新点中，C2（加性-乘性混合残差 / 过曝-HDR）与 C4（眩光与混合光源先验掩码）通过首轮查新；C1、C3 撞车风险高、建议调整。
- 查新结论仅基于本次检索范围（arXiv/OpenAlex 公开文献），正式申报专利前需做专业专利检索。

## 参考文献（正文引用）

[1] Hailong Yan, Shice Liu, Xiangtao Zhang et al.. Revisiting Lightweight Low-Light Image Enhancement: From a YUV Color Space Perspective. *arXiv*, 2026. [DOI:10.48550/arxiv.2601.17349](https://doi.org/10.48550/arxiv.2601.17349)
[2] Shimon Murai, Teppei Kurita, Ryuta Satoh et al.. Lightweight Low-Light Image Enhancement via Distribution-Normalizing Preprocessing and Depthwise U-Net. *arXiv*, 2026. [DOI:10.48550/arxiv.2604.11071](https://doi.org/10.48550/arxiv.2604.11071)
[3] Shuiping Zhang, Zhuang Yin, Fanghao Tian et al.. Toward Illumination-Guided Bilateral Grid Learning in Zero-Reference Low-Light Enhancement. *IEEE Access*, 2026. [DOI:10.1109/access.2026.3659099](https://doi.org/10.1109/access.2026.3659099)
[4] Puzhen Wu, Han Weng, Quan Zheng et al.. CLIP-Guided Unsupervised Semantic-Aware Exposure Correction. *arXiv*, 2026. [arXiv:2601.19129](https://arxiv.org/abs/2601.19129)
[5] Yuhan Chen, Yicui Shi, Guofa Li et al.. Continuous Splatting meets Retinex: Continuous Gaussian Splatting and Implicit Reflectance Modeling for Low-Light Image Enhancement. *arXiv*, 2026. [arXiv:2606.16159](https://arxiv.org/abs/2606.16159)
[6] Kaicheng Xu, Xingchen Duan, Wei Zhao et al.. Dual‐Path Wavelet Transform Image Exposure Correction Algorithm. *IET Image Processing*, 2026. [DOI:10.1049/ipr2.70312](https://doi.org/10.1049/ipr2.70312)
[7] Hyunjun Koh, Hyunseo Koh, Heewon Kim. EA-IID: Exposure-Aware Intrinsic Image Decomposition for Exposure Correction. *Proceedings of the 37th British Machine Vision Conference (BMVC), 2026*, 2026. [arXiv:2612.23714](https://arxiv.org/abs/2612.23714)
[8] Roja Gurrapu, A. Siva Krishna Reddy. EAFM-Net: Exposure-Aware Feature Modulation Attention Network for Underexposed Fundus Images to Grade Diabetic Retinopathy Severity. *Diagnostics*, 2026. [DOI:10.3390/diagnostics16234039](https://doi.org/10.3390/diagnostics16234039)
[9] Haoxian Zhou, Chuanzhi Xu, Langyi Chen et al.. EvLIR: Learning Illumination Residuals from Ordered Events for Low-Light Image Enhancement. *arXiv*, 2026. [arXiv:2606.29430](https://arxiv.org/abs/2606.29430)
[10] Ziwen Li, Meng Cao, Jinpu Zhang et al.. High-Quality Exposure Correction with Diffusion-Based Image Generation Priors. *Accepted by IEEE Transactions on Multimedia (TMM)*, 2026. [arXiv:2608.08720](https://arxiv.org/abs/2608.08720)
[14] George Ciubotariu, Sharif S M A, Abdur Rehman et al.. Low Light Image Enhancement Challenge at NTIRE 2026. *arXiv*, 2026. [arXiv:2604.17669](https://arxiv.org/abs/2604.17669)
[19] Ao Li, Jiawei Sun, Le Dong et al.. Rethinking Exposure Correction for Spatially Non-uniform Degradation. *arXiv*, 2026. [arXiv:2604.04136](https://arxiv.org/abs/2604.04136)
[40] Seitaro Ono, Yuka Ogino, Takahiro Toizumi et al.. Recognition-Oriented Low-Light Image Enhancement based on Global and Pixelwise Optimization. *arXiv*, 2025. [arXiv:2501.04210](https://arxiv.org/abs/2501.04210)
[45] Hang Zhang, Jia Yan. Low-light image enhancement guided by semantic segmentation and HSV color space. *Journal of Image and Graphics*, 2024. [DOI:10.11834/jig.230182](https://doi.org/10.11834/jig.230182)
[55] Jingchao Peng, Thomas Bashford-Rogers, Jingkun Chen et al.. Luminance Component Analysis for Exposure Correction. *arXiv*, 2024. [arXiv:2411.16325](https://arxiv.org/abs/2411.16325)
[102] Wencheng Wang, Xiaojin Wu, Xiaohui Yuan et al.. An Experiment-Based Review of Low-Light Image Enhancement Methods. *IEEE Access*, 2020. [DOI:10.1109/access.2020.2992749](https://doi.org/10.1109/access.2020.2992749)

> 全部 140 篇文献与逐篇摘要抽取见完整版 `agent产生的相关进展综述.md` 及 `agent/outputs/papers.json`。
