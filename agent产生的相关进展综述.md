# 低光照图像增强（LLIE）相关研究进展综述

> **生成方式**：本文件由 `agent/agent.py` 自动生成（Plan → 检索 → 去重筛选 → 分类 → 摘要抽取 → 对比 → 空白分析 → 候选创新点查新 → 写稿），非人工撰写。
> **输入论文**：Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex（CVPR 2026，arXiv:2604.10359）
> **生成时间**：2026-12-28 21:04:15　**运行耗时**：203.6 s
> **运行命令**：`python agent/agent.py --config agent/config.yaml`
> **数据来源**：arXiv API、OpenAlex API（公开元数据；摘要为原文抽取，未做改写）
> **大模型后端**：deepseek-v4.1-flash-1214（仅基于本次检索结果生成中文综述与差异化分析，禁止编造文献；规则抽取内容仍完整保留）

## 摘要（TL;DR）

本综述围绕 Multinex 所在的研究领域（低光照图像增强，LLIE），从 8 组检索式出发，检索并去重后保留 **140 篇**相关文献（200 条原始命中 → 去重 151 条 → 筛选后 140 条），按 7 个主题分类归纳，并与输入论文做对比。
检索语料中覆盖最少的方向是：**眩光 / 混合光源 / 复杂光谱**（0/140 篇）、**视频 / 时序一致性**（4/140 篇）。
结合输入论文自述的局限性，本综述给出 4 个候选创新点并完成首轮查新，其中 2 个未发现高度相似工作、2 个因撞车风险较高被建议调整（详见第 6 节）。

**大模型综述摘要（LLM 生成）**：检索到的 140 篇文献显示，低照度增强以 Retinex 分解与光照估计、端到端 CNN/Transformer/扩散模型为主，无监督/零参考与轻量化部署另有积累。研究空白集中在眩光与混合光源等复杂光谱（0 篇）、视频时序一致性（4 篇）以及多色彩空间与色度先验（13 篇）。据此给出候选创新点：C4「眩光与混合光源感知的先验掩码」直接命中零覆盖空白，新颖性最明确；C2「加性-乘性混合残差与过曝/HDR 扩展」已有一定基础，宜作补充方向。

## 1. 综述范围与检索方法

### 1.1 检索源

| 来源 | 作用 | 说明 |
|---|---|---|
| arXiv API | 主力检索源 | 预印本，覆盖 CVPR/ICCV/ICLR/NeurIPS 等会议论文的 arXiv 版本 |
| OpenAlex API | 补充元数据 | 补充会议/期刊来源与引用数 |
| Semantic Scholar | 可选 | 本次默认关闭（匿名接口限流 429），配置中可开启 |

### 1.2 检索式与命中情况

| # | 检索目的 | arXiv 检索式 | arXiv 命中 | OpenAlex 检索式 | OpenAlex 命中 |
|---|---|---|---|---|---|
| 1 | LLIE 核心检索 | `all:"low-light image enhancement"` | 15 | low-light image enhancement | 10 |
| 2 | LLIE 变体写法 | `all:"low light image enhancement"` | 15 | low light image enhancement | 10 |
| 3 | Retinex 分解 | `all:"low-light" AND all:Retinex` | 15 | low-light Retinex image enhancement | 10 |
| 4 | 轻量化 LLIE | `all:"low-light image enhancement" AND all:lightweight` | 15 | lightweight low-light image enhancement | 10 |
| 5 | Transformer / 扩散 LLIE | `all:"low-light image enhancement" AND (all:transformer OR all:diffusion)` | 15 | transformer diffusion low-light image enhancement | 10 |
| 6 | 无监督 / 零参考 LLIE | `all:"low-light image enhancement" AND (all:unsupervised OR all:"zero-reference" OR all:"self-supervised")` | 15 | unsupervised zero-reference low-light image enhancement | 10 |
| 7 | 曝光校正 / 欠曝增强 | `all:"exposure correction" OR all:"underexposed image enhancement"` | 15 | exposure correction underexposed image enhancement | 10 |
| 8 | Retinex 图像增强 | `all:Retinex AND all:"image enhancement"` | 15 | Retinex image enhancement | 10 |

### 1.3 去重、筛选与分布

- 原始命中：**200** 条（多检索式、多来源存在重复）
- 去重后：**151** 条（按 arXiv ID / 规范化标题合并）
- 相关性筛选后：**140** 条（标题或摘要须含 LLIE/Retinex/曝光校正等领域词，且年份 ≥ 2017；剔除 11 条）

| 主题类别 | 篇数 | 占比 |
|---|---|---|
| 综述与基准 | 2 | 1.4% |
| 无监督 / 零参考 | 20 | 14.3% |
| Retinex 分解与光照估计 | 46 | 32.9% |
| 轻量化与边缘部署 | 13 | 9.3% |
| 多色彩空间与先验引导 | 4 | 2.9% |
| 端到端 CNN / Transformer / 扩散 | 46 | 32.9% |
| 其他 / 综合方法 | 9 | 6.4% |

### 1.4 Agent 工作流（仿 HW2 AIDE 的 Plan → 执行 → 反馈 → 评估骨架）

| 阶段 | 对应 HW2 元素 | 本 Agent 的实现 |
|---|---|---|
| Plan | 规划器 | 按配置的 8 组检索式规划检索；覆盖核心词、Retinex、轻量、Transformer/扩散、无监督、曝光校正等子方向 |
| Search | Coding / Execute operator | 调用 arXiv / OpenAlex API 拉取候选论文，失败自动重试 |
| Summarize | Feedback | 从摘要抽取问题/方法/结果/局限句，按规则分类 |
| Compare & Gap | Evaluator | 统计各方向覆盖度，与输入论文 limitation 对照，定位研究空白 |
| Propose & Verify | Solution tree + 评估器 | 针对空白提出候选创新点，再用候选关键词反查 arXiv，按关键词覆盖度判定撞车风险 |
| Write | — | 自动生成本 Markdown 综述与原始 JSON 证据 |

## 2. 领域背景与问题定义

低光照图像增强（LLIE）旨在恢复欠曝图像的自然可见度、色彩保真与结构细节。现有 SOTA 方法依赖大模型与多阶段训练， 难以部署到边缘设备；且多依赖单一色彩空间，造成亮度-颜色耦合、训练不稳定与曝光/色彩伪影。 Multinex 把 Retinex 从"重建输出"改写为"结构先验"：用 4 张解析亮度先验图与 5 张解析色度先验图组成多先验栈， 由双分支轻量融合网络分别预测亮度修正 ΔL 与颜色修正 ΔR，以加性残差 Î = I + ΔL ⊙ ΔR 输出增强结果， 以 45K（轻量版）与 0.7K（Nano 版）参数取得与重模型接近的效果。

**输入论文（Multinex）自述的局限性（来自论文第 5 节，是本次查新与候选创新点的主要出发点）：**

- 复杂光谱畸变、镜头眩光、人造光与自然光混合的场景仍较吃力
- 极暗场景下，解析先验可能放大传感器噪声
- 加性残差对过曝/高光裁剪与 HDR 恢复效果会变差

## 3. 相关工作分类综述

> 每条包含：**问题 / 方法 / 结果 / 局限** 四类句子，均从论文摘要原文抽取（未改写），保证可溯源；分类为关键词规则自动归类。

### 3.1 综述与基准（2 篇）

> **本节综述（LLM 生成）**：该类别含两篇综述性工作。2020年IEEE Access的实验型综述梳理低光照图像增强方法，指出低光照图像存在亮度低、对比度低、灰度范围窄、颜色失真与噪声显著等问题，并强调其影响人眼主观视觉。2026年arXiv的NTIRE 2026挑战赛综述回顾参赛方案与最终结果，旨在筛选能输出更清晰图像的增强网络。前者为方法层面的实验性回顾，后者为赛事方案与结果汇总，共同构成该方向的综述与基准参照。检索片段仅呈现问题归纳与结果概览，未说明具体技术分类、数据集和评价指标，两篇工作的共同局限亦无法据此判断。

#### [14] Low Light Image Enhancement — Low Light Image Enhancement Challenge at NTIRE 2026

*2026 / arXiv · [arXiv:2604.17669](https://arxiv.org/abs/2604.17669)*

- **问题**：The objective of this challenge is to identify effective networks capable of producing clearer and visually compelling images in diverse and challenging conditions by learning representative visual cues with the purpose of restoring …
- **方法**：This paper presents a comprehensive review of the NTIRE 2026 Low Light Image Enhancement Challenge, highlighting the proposed solutions and final results.
- **结果**：This paper thoroughly evaluates the state-of-the-art advances in (joint denoising and) low-light image enhancement, showcasing the significant progress in the field, while leveraging samples of our novel dataset.
- **局限**：摘要未明确说明

#### [102] An Experiment-Based Review of — An Experiment-Based Review of Low-Light Image Enhancement Methods

*2020 / IEEE Access · [DOI:10.1109/access.2020.2992749](https://doi.org/10.1109/access.2020.2992749)*

- **问题**：Images captured under poor illumination conditions often exhibit characteristics such as low brightness, low contrast, a narrow gray range, and color distortion, as well as considerable noise, which seriously affect the subjective visual …
- **方法**：This paper reviews the main techniques of low-light image enhancement developed over the past decades.
- **结果**：The role of low-light image enhancement is to improve the visual effect of such images for the benefit of subsequent processing.
- **局限**：摘要未明确说明

### 3.2 无监督 / 零参考（20 篇）

> **本节综述（LLM 生成）**：无监督/零参考低光照增强的主要路线包括：针对真实含噪图像的解耦网络、以直方图均衡化为先验的无监督学习、自参考自适应曲线估计、零参考光照估计扩散模型，以及自监督与受控变换/非配对自条件框架；另有工作以隐式神经表示协同处理亮度退化与噪声。代表工作多通过消除配对数据依赖、构造自监督信号或引入先验与曲线 estimation 来提升真实场景适应性。共同局限是真实低光动态范围大，对比度退化与细节模糊差异显著，现有方法对未知退化桥接能力不足，且噪声抑制、细节恢复与指标/视觉友好之间难以兼顾；检索结果未说明统一量化比较。

#### [3] Toward Illumination-Guided Bilateral Grid — Toward Illumination-Guided Bilateral Grid Learning in Zero-Reference Low-Light Enhancement

*2026 / IEEE Access · [DOI:10.1109/access.2026.3659099](https://doi.org/10.1109/access.2026.3659099)*

- **问题**：Images captured in low-light conditions often suffer from overexposure, amplified noise, and uneven illumination.
- **方法**：To address these challenges, we propose a zero-reference Retinex framework.
- **结果**：Extensive experiments across multiple public datasets further confirm the strong PSNR, SSIM, and LPIPS performance of our method over state-of-the-art approaches.
- **局限**：Supervised enhancement methods tend to overfit specific scenes, while unsupervised ones struggle to model degradations without reference images.

#### [4] CLIP-Guided Unsupervised Semantic-Aware Exposure — CLIP-Guided Unsupervised Semantic-Aware Exposure Correction

*2026 / arXiv · [arXiv:2601.19129](https://arxiv.org/abs/2601.19129)*

- **问题**：Improper exposure often leads to severe loss of details, color distortion, and reduced contrast.
- **方法**：To tackle the challenges, we propose a new unsupervised semantic-aware exposure correction network.
- **结果**：Comprehensive experimental results illustrate the effectiveness of our method in correcting real-world exposure images and outperforms state-of-the-art unsupervised methods both numerically and visually.
- **局限**：摘要未明确说明

#### [29] Wavelet-Guided Zero-Reference Diffusion for — Wavelet-Guided Zero-Reference Diffusion for Unsupervised Low-Light Image Enhancement

*2025 / Electronics · [DOI:10.3390/electronics14224460](https://doi.org/10.3390/electronics14224460)*

- **问题**：Low-light image enhancement (LLIE) remains a challenging task due to the scarcity of paired training data and the complex signal-dependent noise inherent in low-light scenes.
- **方法**：To address these issues, this paper proposes a fully unsupervised framework named Wavelet-Guided Zero-Reference Diffusion (WZD) for natural low-light image restoration.
- **结果**：Comprehensive experiments on the LOL-v1, LOL-v2, and LSRW datasets demonstrate that WZD achieves a superior or competitive performance, surpassing all referenced unsupervised methods.
- **局限**：摘要未明确说明

#### [30] Dynamic feature mapping network — Dynamic feature mapping network for unsupervised low-light image enhancement

*2025 / Journal of Electronic Imagin… · [DOI:10.1117/1.jei.34.2.023004](https://doi.org/10.1117/1.jei.34.2.023004)*

- **问题**：However, due to the accumulation of results during the iterative process, Zero-DCE often leads to excessive enhancement.
- **方法**：However, due to the accumulation of results during the iterative process, Zero-DCE often leads to excessive enhancement.
- **结果**：Use dynamic feature mapping and color adjustment techniques in each iteration to achieve more accurate image enhancement.
- **局限**：摘要未明确说明

#### [34] Brightness Perceiving for Recursive — Brightness Perceiving for Recursive Low-Light Image Enhancement

*2025 / IEEE Transactions on Artific… · [arXiv:2504.02362](https://arxiv.org/abs/2504.02362)*

- **问题**：Due to the wide dynamic range in real low-light scenes, there will be large differences in the degree of contrast degradation and detail blurring of captured images, making it difficult for existing end-to-end methods to enhance low-light …
- **方法**：Finally, in order to coordinate ACT-Net and BP-Net, we design a novel unsupervised training strategy to facilitate the training procedure.
- **结果**：Compared with eleven existing representative methods, the proposed method achieves new SOTA performance on six reference and no reference metrics.
- **局限**：摘要未明确说明

#### [38] LoopExpose — LoopExpose: An Unsupervised Framework for Arbitrary-Length Exposure Correction

*2025 / arXiv · [arXiv:2511.06066](https://arxiv.org/abs/2511.06066)*

- **问题**：Exposure correction is essential for enhancing image quality under challenging lighting conditions.
- **方法**：To address this limitation, we propose a pseudo label-based unsupervised method called LoopExpose for arbitrary-length exposure correction.
- **结果**：Extensive experiments on different benchmark datasets demonstrate that LoopExpose achieves superior exposure correction and fusion performance, outperforming existing state-of-the-art unsupervised methods.
- **局限**：摘要未明确说明

*该类其余 14 篇见附录 A。*

### 3.3 Retinex 分解与光照估计（46 篇）

> **本节综述（LLM 生成）**：该类别主要沿Retinex分解与光照估计路线展开：Deep Retinex Decomposition（2018）将观测图像分解为反射率与光照，但依赖手工约束和参数；Structure-Revealing Robust Retinex（2018）将噪声纳入鲁棒Retinex模型；Deep Bilateral Retinex（2020）与半解耦分解（2020）关注可见性提升及视觉自然性保持；RetinexDIP（2021）尝试统一深度框架。近期工作转向无监督与解耦：2023年工作引入噪声估计、光照插值和自调节；Latent Disentanglement（2024）指出Retinex分解会引入损坏并限制增强性能；DI-Retinex（2024）强调噪声、量化误差、非线性和动态范围溢出对理论有效性的影响。共同局限在于分解假设与噪声、量化、非线性等因素不匹配，易产生分解损坏并影响细节与自然性；检索结果未说明统一数据集与定量比较结论，也未说明Multinex与该类工作的直接关系。

#### [5] Continuous Splatting meets Retinex — Continuous Splatting meets Retinex: Continuous Gaussian Splatting and Implicit Reflectance Modeling for Low-Light Image Enhancement

*2026 / arXiv · [arXiv:2606.16159](https://arxiv.org/abs/2606.16159)*

- **问题**：However, existing methods frequently encounter color distortion and structural artifacts when balancing global smooth illumination adjustment and local high-frequency detail recovery.
- **方法**：This work establishes a novel continuous physical representation paradigm for low-light image enhancement.
- **结果**：Extensive experiments demonstrate that CGS-Retinex significantly suppresses dark-region noise and overexposure while achieving exceptional high-frequency structural fidelity and color restoration by precisely decoupling illumination and …
- **局限**：摘要未明确说明

#### [6] Dual‐Path Wavelet Transform Image — Dual‐Path Wavelet Transform Image Exposure Correction Algorithm

*2026 / IET Image Processing · [DOI:10.1049/ipr2.70312](https://doi.org/10.1049/ipr2.70312)*

- **问题**：The small dynamic range available in imaging devices, along with poor ambient light, often produces underexposed or overexposed images.
- **方法**：In the realm of machine vision systems, the high dynamic range environment presents numerous challenges.
- **结果**：Quantitative results demonstrate that, compared to state‐of‐the‐art methods, our approach achieves average improvements of 1.015 dB and 0.037 in PSNR and SSIM, respectively, on the test dataset, confirming its superiority in enhancement …
- **局限**：摘要未明确说明

#### [7] EA-IID — EA-IID: Exposure-Aware Intrinsic Image Decomposition for Exposure Correction

*2026 / Proceedings of the 37th Brit… · [arXiv:2612.23714](https://arxiv.org/abs/2612.23714)*

- **问题**：Exposure correction aims to recover well-exposed images from under- or over-exposed inputs.
- **方法**：Most existing methods directly learn an RGB-to-RGB mapping without explicitly separating exposure-invariant scene properties from exposure-dependent appearance.
- **结果**：Experiments on intrinsic decomposition and exposure-correction benchmarks show that EA-IID produces more consistent albedo across exposure levels while achieving state-of-the-art exposure-correction performance.
- **局限**：摘要未明确说明

#### [9] EvLIR — EvLIR: Learning Illumination Residuals from Ordered Events for Low-Light Image Enhancement

*2026 / arXiv · [arXiv:2606.29430](https://arxiv.org/abs/2606.29430)*

- **问题**：Low-light image enhancement is severely ill-posed when the input frame contains missing structure, severe noise, and weak local contrast.
- **方法**：We propose EvLIR, a temporal-residual enhancement framework that learns illumination residuals from ordered events for low-light image enhancement.
- **结果**：On SDE and SDSD indoor/outdoor benchmarks, EvLIR achieves the best result on eleven of twelve dataset-metric pairs, with average scores of 25.63 dB PSNR and 0.8271 SSIM across the four benchmarks.
- **局限**：摘要未明确说明

#### [11] IDM-Net — IDM-Net: A Lightweight Illumination-Decoupled Modulation Network for Low-Light Image Enhancement

*2026 / arXiv · [arXiv:2609.30962](https://arxiv.org/abs/2609.30962)*

- **问题**：Low-light image enhancement (LLIE) remains challenging for lightweight models because illumination restoration and color fidelity are difficult to optimize simultaneously in the RGB color space.
- **方法**：To address this limitation, we propose IDM-Net, a lightweight Illumination-Decoupled Modulation Network for low-light image enhancement.
- **结果**：Extensive experiments on multiple standard low-light image enhancement benchmarks demonstrate that IDM-Net achieves competitive performance among lightweight LLIE methods while maintaining an excellent balance between restoration quality …
- **局限**：摘要未明确说明

#### [15] Multinex — Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex

*2026 / Accepted to the IEEE/CVF Con… · [arXiv:2604.10359](https://arxiv.org/abs/2604.10359)*

- **问题**：Low-light image enhancement (LLIE) aims to restore natural visibility, color fidelity, and structural detail under severe illumination degradation.
- **方法**：To address these, we propose Multinex, an ultra-lightweight structured framework that integrates multiple fine-grained representations within a principled Retinex residual formulation.
- **结果**：Extensive benchmarks show that all lightweight variants significantly outperform their corresponding lightweight SOTA models, and reach comparable performance to heavy models.
- **局限**：摘要未明确说明

*该类其余 40 篇见附录 A。*

### 3.4 轻量化与边缘部署（13 篇）

> **本节综述（LLM 生成）**：轻量化与边缘部署方向主要沿三条路线展开：一是以先验或预处理降低网络负担，如结合冻结预处理与深度可分离U-Net的两阶段框架、通道先验加伽马校正的轻量网络；二是从颜色空间与特征解耦切入，YUV视角的工作重新审视视觉质量与模型紧凑性的权衡；三是引入语义信息瓶颈等高效结构，缓解欠曝观测的歧义。面向移动与嵌入式设备的实时增强研究亦强调质量与算力的平衡。共同局限在于：轻量模型仍难兼顾感知质量与紧凑性，部分方法依赖标注数据或较大网络，边缘端实时性与泛化性尚待验证，检索结果未给出统一基准上的充分比较。

#### [1] Revisiting Lightweight Low-Light Image — Revisiting Lightweight Low-Light Image Enhancement: From a YUV Color Space Perspective

*2026 / arXiv · [DOI:10.48550/arxiv.2601.17349](https://doi.org/10.48550/arxiv.2601.17349)*

- **问题**：While recent methods employ disentangling strategies to simplify lightweight architectural design, such as Retinex theory and YUV color space transformations, their performance is fundamentally limited by overlooking channel-specific …
- **方法**：Leveraging this finding, we propose a novel YUV-based paradigm that strategically restores channels using a Dual-Stream Global-Local Attention module for the Y channel, a Y-guided Local-Aware Frequency Attention module for the UV channels …
- **结果**：Extensive experiments validate that our model establishes a new state-of-the-art on multiple benchmarks, delivering superior visual quality with a significantly lower parameter count.
- **局限**：摘要未明确说明

#### [2] Lightweight Low-Light Image Enhancement — Lightweight Low-Light Image Enhancement via Distribution-Normalizing Preprocessing and Depthwise U-Net

*2026 / arXiv · [DOI:10.48550/arxiv.2604.11071](https://doi.org/10.48550/arxiv.2604.11071)*

- **问题**：We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achieves competitive perceptual quality with significantly fewer parameters than existing methods.
- **方法**：We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achieves competitive perceptual quality with significantly fewer parameters than existing methods.
- **结果**：We further provide extended benchmarks and ablations to demonstrate the general effectiveness of our methods.
- **局限**：摘要未明确说明

#### [12] Lightweight Low-Light Image Enhancement — Lightweight Low-Light Image Enhancement via Distribution-Normalizing Preprocessing and Depthwise U-Net

*2026 / Technical report for the NTI… · [arXiv:2604.11071](https://arxiv.org/abs/2604.11071)*

- **问题**：We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achieves competitive perceptual quality with significantly fewer parameters than existing methods.
- **方法**：We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achieves competitive perceptual quality with significantly fewer parameters than existing methods.
- **结果**：We further provide extended benchmarks and ablations to demonstrate the general effectiveness of our methods.
- **局限**：摘要未明确说明

#### [13] Lightweight low-light image enhancement — Lightweight low-light image enhancement via RWKV and texture-structure decoupling

*2026 / Measurement Science and Tech… · [DOI:10.1088/1361-6501/aec6be](https://doi.org/10.1088/1361-6501/aec6be)*

- **问题**：Traditional methods based on convolutional neural networks or vision transformers often struggle to capture global structures while maintaining lightweight deployment.
- **方法**：This paper introduces a lightweight framework for low-light image enhancement that decouples texture and structure via semi-sparse filtering and integrates the receptance weighted key value (RWKV) model for efficient feature modeling.
- **结果**：Experiments on LOL-v1 and LOL-v2 datasets show the model achieves state-of-the-art peak signal-to-noise ratio with only 1.30G FLOPs and 47k parameters.
- **局限**：Low-light image enhancement remains challenging in balancing visual quality, detail preservation, and computational efficiency.

#### [18] Privileged Semantic Information Bottleneck — Privileged Semantic Information Bottleneck for Efficient Low-Light Image Enhancement

*2026 / Accepted at AAAI 2027 · [arXiv:2612.19553](https://arxiv.org/abs/2612.19553)*

- **问题**：Low-light image enhancement (LLIE) remains challenging due to the severe ambiguity in under-exposed observations, where local image evidence is often insufficient for recovering reliable structures, textures, and illumination layouts.
- **方法**：In this paper, we propose PSIB, a Privileged Semantic Information Bottleneck framework for efficient LLIE.
- **结果**：Extensive experiments on paired and unpaired LLIE benchmarks show that PSIB consistently improves diverse enhancement backbones with only 27K additional parameters and negligible computational overhead, demonstrating the effectiveness …
- **局限**：摘要未明确说明

#### [20] Revisiting Lightweight Low-Light Image — Revisiting Lightweight Low-Light Image Enhancement: From a YUV Color Space Perspective

*2026 / arXiv · [arXiv:2601.17349](https://arxiv.org/abs/2601.17349)*

- **问题**：While recent methods employ disentangling strategies to simplify lightweight architectural design, such as Retinex theory and YUV color space transformations, their performance is fundamentally limited by overlooking channel-specific …
- **方法**：Leveraging this finding, we propose a novel YUV-based paradigm that strategically restores channels using a Dual-Stream Global-Local Attention module for the Y channel, a Y-guided Local-Aware Frequency Attention module for the UV channels …
- **结果**：Extensive experiments validate that our model establishes a new state-of-the-art on multiple benchmarks, delivering superior visual quality with a significantly lower parameter count.
- **局限**：摘要未明确说明

*该类其余 7 篇见附录 A。*

### 3.5 多色彩空间与先验引导（4 篇）

> **本节综述（LLM 生成）**：该类别主要沿两条路线展开：一是引入语义分割与HSV色彩空间等先验引导增强，代表工作将LIME、RetinexNet、EnlightenGAN、Zero-DCE与语义引导零样本方法SGZ进行比较，并以峰值信噪比等指标评估；二是从亮度分量入手进行曝光校正，提出亮度分量分析以区分亮度相关与亮度无关信息，另有工作将曝光问题划分为过曝与欠曝并学习校正。共同局限在于：亮度与非亮度信息的分离仍不充分，先验引导方法依赖分割或色彩空间假设；检索片段未说明其在复杂低光场景中的泛化表现与具体失败情形。

#### [45] Low-light image enhancement guided — Low-light image enhancement guided by semantic segmentation and HSV color space

*2024 / Journal of Image and Graphic… · [DOI:10.11834/jig.230182](https://doi.org/10.11834/jig.230182)*

- **问题**：LIME（low-light image enhancement）、RetinexNet（deep retinex decomposition）、EnlightenGAN（deep light enhancement using generative adversarial networks）、Zero-DCE（zero-reference deep curve estimation）和SGZ（semantic-guided zero-shot …
- **方法**：Result The proposed method in this paper was compared with five methods,including low-light image enhancement(LIME),RetinexNet,EnlightenGAN,zero-reference deep curve estimation (Zero-DCE) and semantic-guided zero-shot learning (SGZ).
- **结果**：Experimental results show that the proposed enhancement method outperforms other methods in qualitative and quantitative aspects,effectively addressing the issues of unclear details and color distortion in low-light images and …
- **局限**：However,the generalization performance is generally poor due to synthetic data sets.

#### [55] Luminance Component Analysis for — Luminance Component Analysis for Exposure Correction

*2024 / arXiv · [arXiv:2411.16325](https://arxiv.org/abs/2411.16325)*

- **问题**：However, current exposure correction methods have difficulty in fully separating luminance-related and luminance-unrelated components, leading to distortions in color, loss of detail, and requiring extra restoration procedures.
- **方法**：Inspired by principal component analysis (PCA), this paper proposes an exposure correction method called luminance component analysis (LCA).
- **结果**：Extensive experiments show that LCA can decouple the luminance feature from the RGB color space.
- **局限**：摘要未明确说明

#### [105] Learning to Correct Overexposed — Learning to Correct Overexposed and Underexposed Photos

*2020 / OpenAlex · [链接](https://openalex.org/W3013064860)*

- **问题**：Exposure problems are categorized as either: (i) overexposed, where the camera exposure was too long, resulting in bright and washed-out image regions, or (ii) underexposed, where the exposure was too short, resulting in dark regions.
- **方法**：We formulate the exposure correction problem as two main sub-problems: (i) color enhancement and (ii) detail enhancement.
- **结果**：Our method achieves results on par with existing state-of-the-art methods on underexposed images and yields significant improvements for images suffering from overexposure errors.
- **局限**：Capturing photographs with wrong exposures remains a major source of errors in camera-based imaging.

#### [128] Region-aware exposure correction via — Region-aware exposure correction via semantic exposure prior

*2026 / Pattern Recognition · [DOI:10.1016/j.patcog.2026.115247](https://doi.org/10.1016/j.patcog.2026.115247)*

- **问题**：—
- **方法**：（该来源未提供摘要，见原文）
- **结果**：—
- **局限**：（该来源未提供摘要）

### 3.6 端到端 CNN / Transformer / 扩散（46 篇）

> **本节综述（LLM 生成）**：该类别检索结果主要沿三条路线展开。其一是端到端CNN与注意力机制：CWAN引入颜色级注意力，Lightening Network将增强视为残差学习，Deep Hybrid Network采用双流混合结构，另有工作以自引导注意力加深特征提取。其二是物理启发与深度展开：Dual Degradation-Inspired Deep Unfolding强调增强模型的物理意义，Diff-Retinex则结合物理模型与生成扩散。其三是扩散模型：Wavelet-Based Diffusion试图缓解扩散恢复耗时、算力消耗大和不稳定问题。共同局限在于多数方法依赖黑盒网络、物理可解释性不足；扩散路线计算开销与稳定性仍受关注；部分任务还面临最优高光参考图像难以提供的问题。

#### [8] EAFM-Net — EAFM-Net: Exposure-Aware Feature Modulation Attention Network for Underexposed Fundus Images to Grade Diabetic Retinopathy Severity

*2026 / Diagnostics · [DOI:10.3390/diagnostics16234039](https://doi.org/10.3390/diagnostics16234039)*

- **问题**：Background: Fundus cameras do not always produce uniformly illuminated images due to optical, anatomical, and image-acquisition factors.
- **方法**：In this paper, an exposure-aware feature modulation attention network (EAFM-Net) is proposed.
- **结果**：Results: The accuracy on the EyePACS dataset was 81.07%, with a quadratic weighted kappa (QWK) of 0.797 and a macro-F1 of 62.7%.
- **局限**：摘要未明确说明

#### [10] High-Quality Exposure Correction with — High-Quality Exposure Correction with Diffusion-Based Image Generation Priors

*2026 / Accepted by IEEE Transaction… · [arXiv:2608.08720](https://arxiv.org/abs/2608.08720)*

- **问题**：Although most existing exposure correction methods achieve high fidelity, they often place excessive focus on overall pixel-wise accuracy, making it challenging to effectively model extreme exposure regions, which results in suboptimal …
- **方法**：In this paper, we propose DPEC (Diffusion Prior-based Exposure Correction), a novel framework for image exposure correction that utilizes diffusion-based image generation priors encapsulated in pre-trained large-scale diffusion models.
- **结果**：The experimental results demonstrate that the proposed DPEC method consistently outperforms existing state-of-the-art methods on multiple exposure correction datasets, whether in terms of fidelity, perceptual quality, or visual effects.
- **局限**：However, their successful application to exposure correction remains a challenging and open question.

#### [16] Overlapped Wavelet Diffusion for — Overlapped Wavelet Diffusion for Low-Light Image Enhancement

*2026 / IEICE Transactions on Inform… · [arXiv:2606.10280](https://arxiv.org/abs/2606.10280)*

- **问题**：Although recent diffusion-based LLIE methods have demonstrated remarkable performance compared with traditional approaches, DiffLL still suffers from blocking artifacts caused by the Haar Wavelet Transform (WT) and blurred edges or …
- **方法**：In this study, we propose an overlapped wavelet diffusion framework for Low-Light Image Enhancement (LLIE), which incorporates two complementary components to achieve blocking artifact-free and detail-preserving enhancement.
- **结果**：Extensive experiments on the LOLv1 and LOLv2-real datasets demonstrate that our framework, termed OWDiff, consistently outperforms existing LLIE methods both qualitatively and quantitatively, achieving superior visual quality while …
- **局限**：OWDiff effectively addresses the structural limitations of the Haar WT and the HFRM, achieving an average PSNR gain of 0.58 dB, along with a 1.64% relative improvement in SSIM and a 5.9% relative reduction in LPIPS, compared to DiffLL …

#### [17] P-PatchDiff — P-PatchDiff: Progressive Patch Diffusion Models for Low-light Image Enhancement

*2026 / International Journal of Com… · [arXiv:2609.01123](https://arxiv.org/abs/2609.01123)*

- **问题**：Moreover, low-light images often exhibit uneven brightness across regions, making it necessary to ensure that locally enhanced patches remain visually coherent when combined into the full image.
- **方法**：To address these limitations, we propose P-PatchDiff, a scalable progressive patch diffusion framework for low-light image enhancement that dynamically adjusts patch size throughout the denoising process, enabling a gradual shift from …
- **结果**：We empirically demonstrate that P-PatchDiff effectively enhances images ranging from 400 $\times$ 600 to 4K and is 80$\times$ faster than existing patch diffusion models while using less than 9GB of memory.
- **局限**：However, existing methods typically rely on small, fixed patches (e.g., 64$\times$64) that cannot capture image-level brightness context, whereas enlarging the receptive field improves brightness and colour estimation but substantially …

#### [23] LYT-NET — LYT-NET: Lightweight YUV Transformer-Based Network for Low-Light Image Enhancement

*2025 / IEEE Signal Processing Lette… · [DOI:10.1109/lsp.2025.3563125](https://doi.org/10.1109/lsp.2025.3563125)*

- **问题**：LYT-Net consists of several layers and detachable blocks, including our novel blocks-Channel-Wise Denoiser (CWD) and Multi-Stage Squeeze & Excite Fusion (MSEF)-along with the traditional Transformer block, Multi-Headed Self-Attention …
- **方法**：This letter introduces LYT-Net, a novel lightweight transformer-based model for low-light image enhancement.
- **结果**：Our comprehensive evaluation on established LLIE datasets demonstrates that, despite its low complexity, our model outperforms recent LLIE methods.
- **局限**：摘要未明确说明

#### [24] Diff-Retinex++ — Diff-Retinex++: Retinex-Driven Reinforced Diffusion Model for Low-Light Image Enhancement

*2025 / IEEE Transactions on Pattern… · [DOI:10.1109/tpami.2025.3563612](https://doi.org/10.1109/tpami.2025.3563612)*

- **问题**：This paper proposes a Retinex-driven reinforced diffusion model for low-light image enhancement, termed Diff-Retinex++, to address various degradations caused by low light.
- **方法**：Second, we design the Retinex theory into the plug-and-play supervision attention module.
- **结果**：Extensive experiments conducted on real-world low-light datasets qualitatively and quantitatively demonstrate the effectiveness, superiority, and generalization of the proposed method.
- **局限**：摘要未明确说明

*该类其余 40 篇见附录 A。*

### 3.7 其他 / 综合方法（9 篇）

> **本节综述（LLM 生成）**：该类别呈现从单一亮度提升走向多因素与感知目标协同的综合路线：Decoupled Low-light Image Enhancement 关注低亮度、噪声、颜色失真等多重退化的解耦；Recognition-Oriented Low-Light Image Enhancement 以全局与像素级优化服务识别性能；ALL-E 引入美学偏好，The Loop Game 强调感知质量评估与优化闭环；曝光校正工作则分别面向空间非均匀退化及欠/过曝光统一处理。共同局限在于现有方法仍多侧重低光提升本身，对多退化耦合、人类偏好、感知质量评价和空间非均匀曝光误差考虑不足，识别场景下的增强仍具挑战。

*该类其余 9 篇见附录 A。*

## 4. 与 Multinex 的对比

下表列出检索语料中按年份/引用排序的前 15 篇代表性工作（完整清单见附录 A）。Multinex 的核心特征是：多先验解析栈 + 双分支轻量融合 + 加性 Retinex 残差（Î = I + ΔL ⊙ ΔR），45K 参数。

| 方法 | 年份 | 来源 | 类别 | 核心思路（摘要抽取） | 参数量 | 引用 | 局限（摘要抽取） |
|---|---|---|---|---|---|---|---|
| [1] Revisiting Lightweight Low… | 2026 | arXiv | 轻量化与边缘部署 | Leveraging this finding, we propose a novel YUV-based paradigm that strategically restores chan… | — | 5 | 摘要未明确说明 |
| [2] Lightweight Low-Light Imag… | 2026 | arXiv | 轻量化与边缘部署 | We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achiev… | — | 3 | 摘要未明确说明 |
| [3] Toward Illumination-Guided… | 2026 | IEEE Access | 无监督 / 零参考 | To address these challenges, we propose a zero-reference Retinex framework. | — | 2 | Supervised enhancement methods tend to overfit specific scenes, while… |
| [4] CLIP-Guided Unsupervised S… | 2026 | arXiv | 无监督 / 零参考 | To tackle the challenges, we propose a new unsupervised semantic-aware exposure correction netw… | — | — | 摘要未明确说明 |
| [5] Continuous Splatting meets… | 2026 | arXiv | Retinex 分解与光照估计 | This work establishes a novel continuous physical representation paradigm for low-light image e… | — | — | 摘要未明确说明 |
| [6] Dual‐Path Wavelet Transfor… | 2026 | IET Image Processing | Retinex 分解与光照估计 | In the realm of machine vision systems, the high dynamic range environment presents numerous ch… | — | 0 | 摘要未明确说明 |
| [7] EA-IID | 2026 | Proceedings of the 37t… | Retinex 分解与光照估计 | Most existing methods directly learn an RGB-to-RGB mapping without explicitly separating exposu… | — | — | 摘要未明确说明 |
| [8] EAFM-Net | 2026 | Diagnostics | 端到端 CNN / Transf… | In this paper, an exposure-aware feature modulation attention network (EAFM-Net) is proposed. | — | 0 | 摘要未明确说明 |
| [9] EvLIR | 2026 | arXiv | Retinex 分解与光照估计 | We propose EvLIR, a temporal-residual enhancement framework that learns illumination residuals… | — | — | 摘要未明确说明 |
| [10] High-Quality Exposure Corr… | 2026 | Accepted by IEEE Trans… | 端到端 CNN / Transf… | In this paper, we propose DPEC (Diffusion Prior-based Exposure Correction), a novel framework f… | — | — | However, their successful application to exposure correction remains a… |
| [11] IDM-Net | 2026 | arXiv | Retinex 分解与光照估计 | To address this limitation, we propose IDM-Net, a lightweight Illumination-Decoupled Modulation… | — | — | 摘要未明确说明 |
| [12] Lightweight Low-Light Imag… | 2026 | Technical report for t… | 轻量化与边缘部署 | We present a lightweight two-stage framework for low-light image enhancement (LLIE) that achiev… | — | — | 摘要未明确说明 |
| [13] Lightweight low-light imag… | 2026 | Measurement Science an… | 轻量化与边缘部署 | This paper introduces a lightweight framework for low-light image enhancement that decouples te… | 47K | 0 | Low-light image enhancement remains challenging in balancing visual qu… |
| [14] Low Light Image Enhancemen… | 2026 | arXiv | 综述与基准 | This paper presents a comprehensive review of the NTIRE 2026 Low Light Image Enhancement Challe… | — | — | 摘要未明确说明 |
| [15] Multinex | 2026 | Accepted to the IEEE/C… | Retinex 分解与光照估计 | To address these, we propose Multinex, an ultra-lightweight structured framework that integrate… | 45K | — | 摘要未明确说明 |

## 5. 研究空白（Gap）分析

对检索语料按方向做覆盖度统计（标题或摘要命中对应关键词即计入）：

| 研究方向 | 涉及论文数 | 占比 | 代表工作 |
|---|---|---|---|
| 极暗场景噪声放大 / 噪声感知增强 | 60 | 42.9% | Revisiting Lightweight Low-Light Image、Toward Illumination-Guided Bilateral Grid、Low Light Image Enhancement |
| 过曝 / 高光 / HDR 恢复 | 23 | 16.4% | Toward Illumination-Guided Bilateral Grid、Low Light Image Enhancement、EA-IID |
| 眩光 / 混合光源 / 复杂光谱 | 0 | 0.0% | — |
| 视频 / 时序一致性 | 4 | 2.9% | EvLIR、EAFM-Net、ERetinex |
| 轻量化 / 边缘部署 | 51 | 36.4% | Revisiting Lightweight Low-Light Image、Lightweight Low-Light Image Enhancement、Lightweight Low-Light Image Enhancement |
| 多色彩空间 / 色度先验 | 13 | 9.3% | Revisiting Lightweight Low-Light Image、IDM-Net、Multinex |

**空白归纳：**

- **极暗场景噪声放大 / 噪声感知增强**（60/140 篇，42.9%）：极暗场景下的噪声抑制：虽然多数工作会提到噪声，但把"噪声估计"显式作为先验门控、与 Retinex 先验解耦的工作仍少；Multinex 也自述极暗场景会放大传感器噪声。
- **过曝 / 高光 / HDR 恢复**（23/140 篇，16.4%）：过曝/HDR 场景：现有方法绝大多数只针对"欠曝"，显式处理高光裁剪与 HDR 恢复的极少；Multinex 的加性残差在此类场景会退化。
- **眩光 / 混合光源 / 复杂光谱**（0/140 篇，0.0%）：眩光/混合光源：复杂光谱畸变、镜头眩光、人造光与自然光混合场景几乎未被现有轻量方法专门建模。
- **视频 / 时序一致性**（4/140 篇，2.9%）：视频时序一致性：检索到的文献以单帧图像为主，面向视频、强调帧间一致性的轻量 LLIE 工作稀缺。
- **轻量化 / 边缘部署**（51/140 篇，36.4%）：轻量化：已有不少工作，但能把参数量压到 50K 以下且同时处理多种退化的方案仍少。
- **多色彩空间 / 色度先验**（13/140 篇，9.3%）：多色彩空间/先验：单一色彩空间方法居多，把多种解析先验系统组织成"引导栈"的工作较少。

**空白归纳（LLM 生成）**：

- 眩光/混合光源/复杂光谱：语料覆盖0/140，代表工作为空，属统计空白；与Multinex自述的镜头眩光、人造光与自然光混合、复杂光谱畸变吃力直接对应。
- 过曝/高光/HDR恢复：23/140，低于噪声感知60/140和轻量化51/140，覆盖相对不足；难以系统比较加性残差在过曝/高光裁剪与HDR恢复中的退化。
- 视频/时序一致性：4/140，覆盖极低；检索结果未说明Multinex在视频场景的表现，其暗场噪声与混合光局限能否保持时序稳定缺少证据。
- 多色彩空间/色度先验：13/140，覆盖有限；Multinex虽为代表工作，但检索结果未说明相关先验对复杂光谱与极暗噪声放大的缓解程度。

## 6. 候选创新点与查新结论

针对第 5 节的空白，Agent 提出以下候选创新点，并逐一用候选关键词反查 arXiv（记录检索式、命中数、最相近工作），给出撞车风险与发明专利三性初步评估。

### 候选 C1：噪声感知的先验门控（面向极暗场景）

- **对应空白**：极暗场景下解析先验会放大传感器噪声（Multinex 自述局限）
- **方法设想**：在光照/色度先验进入融合分支前，引入噪声估计图（高频残差或小波噪声估计）作为门控， 自适应衰减低信噪比区域的先验权重，并对亮度修正 ΔL 施加噪声感知的平滑约束， 使极暗场景下"提亮"与"抑噪"解耦。
- **查新检索式**：`all:"low-light image enhancement" AND (all:noise OR all:denoising) AND all:prior`
- **查新时间 / 命中**：2026-12-28 21:01:37 / 8 篇
- **关键词集合**：noise, prior, extreme, dark, denoising, gate

**最相近工作：**

| 论文 | 年份 | 来源 | 关键词覆盖度 | 命中关键词 |
|---|---|---|---|---|
| Seeing Through the Noisy Dark: Towards Real-world Low-Light Image Enhancement and Denoisin… | 2022 | arXiv | 0.67 | noise, prior, dark, denoising |
| Single-Stage Signal Attenuation Diffusion Model for Low-Light Image Enhancement and Denois… | 2026 | arXiv | 0.50 | noise, prior, denoising |
| Diffusion-Based Low-Light Image Enhancement with Color and Luminance Priors | 2026 | arXiv | 0.33 | noise, prior |

- **查新结论**：存在高度相似工作，撞车风险较高，建议调整方案后再评估（最高关键词覆盖度 0.67）
- **LLM 差异化分析**：1) 撞车判断：仅凭标题与关键词覆盖度不能判定。2022年工作覆盖度0.67，指向真实暗光增强与去噪联合，但检索结果未说明其是否以噪声估计图门控先验；两篇2026年论文分别涉及信号衰减扩散与颜色/亮度先验，是否在融合前衰减低信噪比区域权重亦未说明。不能确认撞车，亦不可排除。2) 差异点：本方案以噪声估计图为门控、在融合分支前衰减低信噪比区域先验权重、对ΔL施加噪声感知平滑，属先验准入控制，不同于上述端到端或扩散式联合增强去噪。可强化门控位置与噪声估计方式的界定，并与扩散类先验工作作方法级对比。3) 三性初评：新颖性初判可，需全文核查覆盖度最高文献；创造性取决于是否超出常规噪声/置信度加权，检索结果未说明；实用性有明确应用价值，效果数据检索结果未说明。
- **发明专利三性初步评估**：
  - 新颖性：检索到高度相似工作，新颖性存疑，需重新设计技术方案
  - 创造性：相对于检索到的相关工作，本方案把论文自述局限转化为机制性改动（而非简单换骨干/调参），初步具备创造性
  - 实用性：方案面向边缘设备/实际低光场景，可在现有 Multinex 代码上增量实现与验证，具备实用性
  - **结论**：初步判断：当前方案撞车风险高，不建议直接作为创新点申报

### 候选 C2：加性-乘性混合残差与过曝/HDR 扩展

- **对应空白**：加性残差对过曝/高光裁剪与 HDR 恢复效果变差（Multinex 自述局限）
- **方法设想**：将单一加性残差推广为可学习的加性-乘性混合残差（低照度区域用加性、过曝/高光区域用乘性收缩）， 并引入高光掩码与 HDR tone-mapping 约束，把方法从欠曝增强扩展到过曝校正与 HDR 场景。
- **查新检索式**：`all:"low-light image enhancement" AND (all:overexposure OR all:HDR OR all:highlight)`
- **查新时间 / 命中**：2026-12-28 21:01:41 / 8 篇
- **关键词集合**：overexposure, HDR, highlight, multiplicative, residual, tone

**最相近工作：**

| 论文 | 年份 | 来源 | 关键词覆盖度 | 命中关键词 |
|---|---|---|---|---|
| Joint Correcting and Refinement for Balanced Low-Light Image Enhancement | 2023 | arXiv | 0.33 | overexposure, residual |
| Continuous Splatting meets Retinex: Continuous Gaussian Splatting and Implicit Reflectance… | 2026 | arXiv | 0.17 | overexposure |
| Event-Illumination Collaborative Low-light Image Enhancement with a High-resolution Real-w… | 2026 | arXiv | 0.17 | HDR |

- **查新结论**：在本次检索范围内未发现高度相似工作（最高关键词覆盖度 0.33）
- **LLM 差异化分析**：1) 撞车判断：三篇最相近工作标题与摘要片段均未明确出现“加性-乘性混合残差”“高光掩码”或HDR tone-mapping约束，检索结果未说明其是否已实现该组合；其中Joint Correcting and Refinement提及“校正与细化”及平衡增强，存在部分重叠可能，需核查全文，暂不能判定撞车。 2) 差异点与可强化之处：本方案的区别在于残差形式本身——低照度区加性、过曝/高光区乘性收缩，并以可学习门控与高光掩码显式切换，再叠加HDR约束；最相近工作关键词覆盖度仅0.33/0.17/0.17，主题偏Retinex、事件协作或数据集，未体现该机制。可强化为：明确掩码驱动分支激活规则、乘性收缩的物理动机及过曝/HDR消融实验，避免与一般“过曝校正”泛化区分。 3) 三性初评：新颖性上，检索结果未显示相同残差+掩码+HDR约束组合，初评具备一定新颖性，但需全文核查；创造性上，属对加性残差的结构性扩展，是否非显而易见检索结果未说明；实用性上，过曝校正与HDR场景需求明确，初评较好，但检索结果未给出效果数据，无法量化。
- **发明专利三性初步评估**：
  - 新颖性：在本次检索范围内未发现覆盖相同关键词组合的公开工作，初步具备新颖性
  - 创造性：相对于检索到的相关工作，本方案把论文自述局限转化为机制性改动（而非简单换骨干/调参），初步具备创造性
  - 实用性：方案面向边缘设备/实际低光场景，可在现有 Multinex 代码上增量实现与验证，具备实用性
  - **结论**：初步判断：具备申请发明专利的潜力（需以正式专利检索报告为准）

### 候选 C3：时序一致的视频低光增强残差

- **对应空白**：Multinex 仅处理单帧图像，视频逐帧增强会产生闪烁；论文 limitation 未涉及时序
- **方法设想**：把加性 Retinex 残差扩展到视频：以相邻帧的 ΔL/ΔR 时序一致性损失与光流对齐约束， 复用单帧先验栈并在时间维做残差平滑，实现轻量、无闪烁的视频低光增强。
- **查新检索式**：`all:"low-light" AND all:video AND all:enhancement`
- **查新时间 / 命中**：2026-12-28 21:01:44 / 8 篇
- **关键词集合**：video, temporal, consistency, flicker, frame

**最相近工作：**

| 论文 | 年份 | 来源 | 关键词覆盖度 | 命中关键词 |
|---|---|---|---|---|
| FastLLVE: Real-Time Low-Light Video Enhancement with Intensity-Aware Lookup Table | 2023 | arXiv | 1.00 | video, temporal, consistency, flicker, frame |
| TempRetinex: Retinex-based Unsupervised Enhancement for Low-light Video Under Diverse Ligh… | 2025 | arXiv | 0.80 | video, temporal, consistency, frame |
| Light-VQA: A Multi-Dimensional Quality Assessment Model for Low-Light Video Enhancement | 2023 | arXiv | 0.80 | video, temporal, consistency, frame |

- **查新结论**：存在高度相似工作，撞车风险较高，建议调整方案后再评估（最高关键词覆盖度 1.00）
- **LLM 差异化分析**：1) 撞车判断：FastLLVE 为查找表式实时增强，是否涉及时序一致性检索结果未说明；TempRetinex 同属 Retinex 视频增强，最接近，是否用加性残差与光流对齐未说明；Light-VQA 属质量评价。未见完整撞车，需补查 TempRetinex 全文。 2) 差异点：本方案把单帧加性 Retinex 残差扩展至视频，以帧间 ΔL/ΔR 一致性损失、光流对齐与时间维残差平滑抑制闪烁并复用单帧先验栈，区别于查找表与无监督 Retinex 路线。 3) 三性：新颖性——未见相同组合，属组合式改进；创造性——单帧残差先验迁移至视频是否非显而易见未说明；实用性——面向逐帧闪烁，可实施性较好，轻量性无数据支撑。
- **发明专利三性初步评估**：
  - 新颖性：检索到高度相似工作，新颖性存疑，需重新设计技术方案
  - 创造性：相对于检索到的相关工作，本方案把论文自述局限转化为机制性改动（而非简单换骨干/调参），初步具备创造性
  - 实用性：方案面向边缘设备/实际低光场景，可在现有 Multinex 代码上增量实现与验证，具备实用性
  - **结论**：初步判断：当前方案撞车风险高，不建议直接作为创新点申报

### 候选 C4：眩光与混合光源感知的先验掩码

- **对应空白**：复杂光谱畸变、镜头眩光、人造光与自然光混合的场景仍较吃力（Multinex 自述局限）
- **方法设想**：在解析先验栈之外增加眩光/光源掩码分支：由高亮连通域与局部色温估计得到光源掩码， 对眩光区域与混合色温区域分别调制光照先验与色度先验的权重， 使轻量融合网络在复杂光源下不被局部过亮或色偏主导。
- **查新检索式**：`all:"low-light" AND (all:glare OR all:flare OR all:"mixed light" OR all:"artificial light")`
- **查新时间 / 命中**：2026-12-28 21:01:47 / 8 篇
- **关键词集合**：glare, flare, mixed light, artificial light, light source, mask

**最相近工作：**

| 论文 | 年份 | 来源 | 关键词覆盖度 | 命中关键词 |
|---|---|---|---|---|
| Generate, Align, and Restore: MLLM-Empowered Diffusion for Generalizable Low-light Image E… | 2026 | arXiv | 0.33 | artificial light, light source |
| NDELS: A Novel Approach for Nighttime Dehazing, Low-Light Enhancement, and Light Suppressi… | 2023 | arXiv | 0.33 | glare, light source |
| Toward Real Flare Removal: A Comprehensive Pipeline and A New Benchmark | 2023 | arXiv | 0.33 | flare, light source |

- **查新结论**：在本次检索范围内未发现高度相似工作（最高关键词覆盖度 0.33）
- **LLM 差异化分析**：1) 撞车判断：三篇最相近工作关键词覆盖度均为0.33，且检索结果未给出其方法细节，是否已构建眩光/光源掩码并调制先验权重，检索结果未说明。仅从标题看，GAR 属 MLLM+扩散的通用低光增强，NDELS 含“光抑制”环节，Real Flare Removal 侧重眩光去除流水线与基准，均未显示与本方案相同的掩码—先验权重调制机制，暂不能判定撞车。 2) 差异点与可强化之处：本方案不做眩光去除或生成式恢复，而是在解析先验栈上增加掩码分支，由高亮连通域与局部色温估计生成光源掩码，对眩光区与混合色温区分别调制光照先验和色度先验权重，服务轻量融合网络。建议进一步明确掩码生成规则、两类区域的判定阈值与权重调制函数，并与 NDELS 的“光抑制”作逐项对比以拉开距离。 3) 三性初评：新颖性取决于是否已有“掩码调制先验权重”的公开方案，检索结果未说明，需补充检索；创造性需论证该组合非显而易见；实用性方面，针对复杂光源下低光增强有明确应用价值，初评偏正面。
- **发明专利三性初步评估**：
  - 新颖性：在本次检索范围内未发现覆盖相同关键词组合的公开工作，初步具备新颖性
  - 创造性：相对于检索到的相关工作，本方案把论文自述局限转化为机制性改动（而非简单换骨干/调参），初步具备创造性
  - 实用性：方案面向边缘设备/实际低光场景，可在现有 Multinex 代码上增量实现与验证，具备实用性
  - **结论**：初步判断：具备申请发明专利的潜力（需以正式专利检索报告为准）

## 7. 结论

1. 本次 Agent 共执行 8 组检索式，获得 200 条原始结果，去重筛选后得到 140 篇相关文献，覆盖 7 个主题类别。
2. 与 Multinex 的对比表明：主流 LLIE 工作集中在端到端网络/Transformer/扩散模型与 Retinex 变体，轻量化与单一色彩空间问题已有较多研究，但"极暗噪声、过曝/HDR、混合光源、视频时序"等细分方向覆盖明显不足。
3. 基于上述空白提出的 3 个候选创新点均完成了首轮检索查新；查新结论仅代表本次检索范围（arXiv/OpenAlex 公开文献）内的结果，正式申报专利前仍需做专业专利检索。

## 8. 参考文献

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
[11] Cheng-Yen Hsiao, Jing-Ming Guo. IDM-Net: A Lightweight Illumination-Decoupled Modulation Network for Low-Light Image Enhancement. *arXiv*, 2026. [arXiv:2609.30962](https://arxiv.org/abs/2609.30962)
[12] Shimon Murai, Teppei Kurita, Ryuta Satoh et al.. Lightweight Low-Light Image Enhancement via Distribution-Normalizing Preprocessing and Depthwise U-Net. *Technical report for the NTIRE 2026 Efficient Low-Light Image Enhancement Challenge (CVPR 2026 Workshops), 3rd place solution*, 2026. [arXiv:2604.11071](https://arxiv.org/abs/2604.11071)
[13] Yongzhou Liu, Xingbo Dong, Zhe Jin et al.. Lightweight low-light image enhancement via RWKV and texture-structure decoupling. *Measurement Science and Technology*, 2026. [DOI:10.1088/1361-6501/aec6be](https://doi.org/10.1088/1361-6501/aec6be)
[14] George Ciubotariu, Sharif S M A, Abdur Rehman et al.. Low Light Image Enhancement Challenge at NTIRE 2026. *arXiv*, 2026. [arXiv:2604.17669](https://arxiv.org/abs/2604.17669)
[15] Alexandru Brateanu, Tingting Mu, Codruta Ancuti et al.. Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex. *Accepted to the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2026*, 2026. [arXiv:2604.10359](https://arxiv.org/abs/2604.10359)
[16] Fen Peng, Taizo Suzuki, Seisuke Kyochi. Overlapped Wavelet Diffusion for Low-Light Image Enhancement. *IEICE Transactions on Information and Systems, Advance online publication, 2026*, 2026. [arXiv:2606.10280](https://arxiv.org/abs/2606.10280)
[17] Ruoyu Guo, Haonan Zhong, Maurice Pagnucco et al.. P-PatchDiff: Progressive Patch Diffusion Models for Low-light Image Enhancement. *International Journal of Computer Vision 134(9) (2026) 404*, 2026. [arXiv:2609.01123](https://arxiv.org/abs/2609.01123)
[18] Lidong Xie, Ju Dai, Yang Shen et al.. Privileged Semantic Information Bottleneck for Efficient Low-Light Image Enhancement. *Accepted at AAAI 2027*, 2026. [arXiv:2612.19553](https://arxiv.org/abs/2612.19553)
[19] Ao Li, Jiawei Sun, Le Dong et al.. Rethinking Exposure Correction for Spatially Non-uniform Degradation. *arXiv*, 2026. [arXiv:2604.04136](https://arxiv.org/abs/2604.04136)
[20] Hailong Yan, Shice Liu, Xiangtao Zhang et al.. Revisiting Lightweight Low-Light Image Enhancement: From a YUV Color Space Perspective. *arXiv*, 2026. [arXiv:2601.17349](https://arxiv.org/abs/2601.17349)
[21] Wei Chen Ng, Qiyi Xie, Jian Ding Tan et al.. Stabilizing Illumination Conditioning in SSM-Based Low-Light Image Enhancement with Bottleneck Prompt Sidecars. *arXiv*, 2026. [arXiv:2610.22958](https://arxiv.org/abs/2610.22958)
[22] Yingkai Zhang, Yunhao Zou, Ying Fu. Unified RAW Image Exposure Correction and Restoration via Linear Illumination and Frequency-Adaptive Enhancement. *arXiv*, 2026. [arXiv:2610.28191](https://arxiv.org/abs/2610.28191)
[23] Alexandru Brateanu, Raul Balmez, Adrian Avram et al.. LYT-NET: Lightweight YUV Transformer-Based Network for Low-Light Image Enhancement. *IEEE Signal Processing Letters*, 2025. [DOI:10.1109/lsp.2025.3563125](https://doi.org/10.1109/lsp.2025.3563125)
[24] Xunpeng Yi, Han Xu, Hao Zhang et al.. Diff-Retinex++: Retinex-Driven Reinforced Diffusion Model for Low-Light Image Enhancement. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 2025. [DOI:10.1109/tpami.2025.3563612](https://doi.org/10.1109/tpami.2025.3563612)
[25] Qingsen Yan, Tao Hu, Peng Wu et al.. Efficient Image Enhancement With a Diffusion-Based Frequency Prior. *IEEE Transactions on Circuits and Systems for Video Technology*, 2025. [DOI:10.1109/tcsvt.2025.3549351](https://doi.org/10.1109/tcsvt.2025.3549351)
[26] Shyang-En Weng, Shaou-Gang Miaou, Ricky Christanto. A Lightweight Low-Light Image Enhancement Network via Channel Prior and Gamma Correction. *International Journal of Pattern Recognition and Artificial Intelligence*, 2025. [DOI:10.1142/s0218001425540138](https://doi.org/10.1142/s0218001425540138)
[27] Xiangchen Yin, Zhenda Yu, Longtao Jiang et al.. Structure-Guided Diffusion Transformer for Low-Light Image Enhancement. *IEEE Transactions on Multimedia*, 2025. [DOI:10.1109/tmm.2025.3613117](https://doi.org/10.1109/tmm.2025.3613117)
[28] Cheng Da, Yongsheng Qian, Junwei Zeng et al.. MCATD: Multi-Scale Contextual Attention Transformer Diffusion for Unsupervised Low-Light Image Enhancement. *IEEE Access*, 2025. [DOI:10.1109/access.2025.3573171](https://doi.org/10.1109/access.2025.3573171)
[29] Yuting Peng, Xiaojun Guo, Mengxi Xu et al.. Wavelet-Guided Zero-Reference Diffusion for Unsupervised Low-Light Image Enhancement. *Electronics*, 2025. [DOI:10.3390/electronics14224460](https://doi.org/10.3390/electronics14224460)
[30] Yang Li. Dynamic feature mapping network for unsupervised low-light image enhancement. *Journal of Electronic Imaging*, 2025. [DOI:10.1117/1.jei.34.2.023004](https://doi.org/10.1117/1.jei.34.2.023004)
[31] Moon Sik Kim, Qikang Deng, Dongwon Choo et al.. AGCSNet: High‐contrast image‐exposure correction with automatic illumination‐map attention‐based gamma and saturation correction. *ETRI Journal*, 2025. [DOI:10.4218/etrij.2024-0294](https://doi.org/10.4218/etrij.2024-0294)
[32] Dunli Hu, Wei Zhao, Xin Bi et al.. WTEC: a wavelet transform–based image exposure correction method. *Journal of Electronic Imaging*, 2025. [DOI:10.1117/1.jei.34.1.013040](https://doi.org/10.1117/1.jei.34.1.013040)
[33] Muhammad Azeem Aslam, Hassan Khalid, Nisar Ahmed. A multi scale spatial attention based zero shot learning framework for low light image enhancement. *Scientific Reports*, 2025. [DOI:10.1038/s41598-025-30479-3](https://doi.org/10.1038/s41598-025-30479-3)
[34] Haodian Wang, Long Peng, Yuejin Sun et al.. Brightness Perceiving for Recursive Low-Light Image Enhancement. *IEEE Transactions on Artificial Intelligence Vol 5, no. 6, 3034--3045 (2023)*, 2025. [arXiv:2504.02362](https://arxiv.org/abs/2504.02362)
[35] Xuejian Guo, Zhiqiang Tian, Yuehang Wang et al.. ERetinex: Event Camera Meets Retinex Theory for Low-Light Image Enhancement. *arXiv*, 2025. [arXiv:2503.02484](https://arxiv.org/abs/2503.02484)
[36] Jingtian Zhao, Xueli Xie, Jianxiang Xi et al.. HistRetinex: Optimizing Retinex model in Histogram Domain for Efficient Low-Light Image Enhancement. *Currently, this manuscript has been rejected by TIP and is undergoing revisions. The reviewers noted that the paper contains some innovative aspects, but identified issues in the experimental and algorithmic sections*, 2025. [arXiv:2510.21100](https://arxiv.org/abs/2510.21100)
[37] Wenyang Wei, Yang yang, Xixi Jia et al.. IllumFlow: Illumination-Adaptive Low-Light Enhancement via Conditional Rectified Flow and Retinex Decomposition. *arXiv*, 2025. [arXiv:2511.02411](https://arxiv.org/abs/2511.02411)
[38] Ao Li, Chen Chen, Zhenyu Wang et al.. LoopExpose: An Unsupervised Framework for Arbitrary-Length Exposure Correction. *arXiv*, 2025. [arXiv:2511.06066](https://arxiv.org/abs/2511.06066)
[39] Isha Rao, Ratul Chakraborty, Sanjay Ghosh. Poisson Informed Retinex Network for Extreme Low-Light Image Enhancement. *arXiv*, 2025. [arXiv:2506.04470](https://arxiv.org/abs/2506.04470)
[40] Seitaro Ono, Yuka Ogino, Takahiro Toizumi et al.. Recognition-Oriented Low-Light Image Enhancement based on Global and Pixelwise Optimization. *arXiv*, 2025. [arXiv:2501.04210](https://arxiv.org/abs/2501.04210)
[41] Aupendu Kar, Sobhan K. Dhara, Debashis Sen et al.. Self-supervision via Controlled Transformation and Unpaired Self-conditioning for Low-light Image Enhancement. *IEEE Transactions on Instrumentation and Measurement, vol. 73, pp. 1-13, 2024, Art no. 5013113*, 2025. [arXiv:2503.00642](https://arxiv.org/abs/2503.00642)
[42] Xiangchen Yin, Zhenda Yu, Longtao Jiang et al.. Structure-guided Diffusion Transformer for Low-Light Image Enhancement. *IEEE Transactions on Multimedia, Vol. 27, pp. 9505 - 9515, 22 September 2025*, 2025. [arXiv:2504.15054](https://arxiv.org/abs/2504.15054)
[43] Guangrui Bai, Hailong Yan, Wenhai Liu et al.. Towards Lightest Low-Light Image Enhancement Architecture for Mobile Devices. *arXiv*, 2025. [arXiv:2507.04277](https://arxiv.org/abs/2507.04277)
[44] Ruodai Cui, Li Niu, Guosheng Hu. Unsupervised Exposure Correction. *arXiv*, 2025. [arXiv:2507.17252](https://arxiv.org/abs/2507.17252)
[45] Hang Zhang, Jia Yan. Low-light image enhancement guided by semantic segmentation and HSV color space. *Journal of Image and Graphics*, 2024. [DOI:10.11834/jig.230182](https://doi.org/10.11834/jig.230182)
[46] Shyang-En Weng, Shaou-Gang Miaou, Ricky Christanto. A Lightweight Low-Light Image Enhancement Network via Channel Prior and Gamma Correction. *International Journal of Pattern Recognition and Artificial Intelligence 2025 39:12*, 2024. [arXiv:2402.18147](https://arxiv.org/abs/2402.18147)
[47] Wei Wang, Zhi Jin. CAPformer: Compression-Aware Pre-trained Transformer for Low-Light Image Enhancement. *arXiv*, 2024. [arXiv:2407.07056](https://arxiv.org/abs/2407.07056)
[48] Shangquan Sun, Wenqi Ren, Jingyang Peng et al.. DI-Retinex: Digital-Imaging Retinex Theory for Low-Light Image Enhancement. *arXiv*, 2024. [arXiv:2404.03327](https://arxiv.org/abs/2404.03327)
[49] Wei Dong, Han Zhou, Yulun Zhang et al.. ECMamba: Consolidating Selective State Space Model with Retinex Guidance for Efficient Multiple Exposure Correction. *Accepted by NeurIPS 2024. Retinex-theory, Mamba, Exposure Correction*, 2024. [arXiv:2410.21535](https://arxiv.org/abs/2410.21535)
[50] A. Brateanu, R. Balmez, A. Avram et al.. LYT-NET: Lightweight YUV Transformer-based Network for Low-light Image Enhancement. *arXiv*, 2024. [arXiv:2401.15204](https://arxiv.org/abs/2401.15204)
[51] Zhihao Zheng, Mooi Choo Chuah. Latent Disentanglement for Low Light Image Enhancement. *arXiv*, 2024. [arXiv:2408.06245](https://arxiv.org/abs/2408.06245)
[52] Jin Liu, Bo Wang, Chuanming Wang et al.. Learning Exposure Correction in Dynamic Scenes. *arXiv*, 2024. [arXiv:2402.17296](https://arxiv.org/abs/2402.17296)
[53] Hai Jiang, Ao Luo, Xiaohong Liu et al.. LightenDiffusion: Unsupervised Low-Light Image Enhancement with Latent-Retinex Diffusion Models. *Accepted by ECCV 2024*, 2024. [arXiv:2407.08939](https://arxiv.org/abs/2407.08939)
[54] Minglong Xue, Jinhong He, Wenhai Wang et al.. Low-light Image Enhancement via CLIP-Fourier Guided Wavelet Diffusion. *arXiv*, 2024. [arXiv:2401.03788](https://arxiv.org/abs/2401.03788)
[55] Jingchao Peng, Thomas Bashford-Rogers, Jingkun Chen et al.. Luminance Component Analysis for Exposure Correction. *arXiv*, 2024. [arXiv:2411.16325](https://arxiv.org/abs/2411.16325)
[56] Jiesong Bai, Yuhao Yin, Qiyuan He et al.. Retinexmamba: Retinex-based Mamba for Low-light Image Enhancement. *arXiv*, 2024. [arXiv:2405.03349](https://arxiv.org/abs/2405.03349)
[57] Yinghao Song, Zhiyuan Cao, Wanhong Xiang et al.. Troublemaker Learning for Low-Light Image Enhancement. *arXiv*, 2024. [arXiv:2402.04584](https://arxiv.org/abs/2402.04584)
[58] Yunlong Lin, Zhenqi Fu, Kairun Wen et al.. Unsupervised Low-light Image Enhancement with Lookup Tables and Diffusion Priors. *arXiv*, 2024. [arXiv:2409.18899](https://arxiv.org/abs/2409.18899)
[59] Jinhong He, Minglong Xue, Aoxiang Ning et al.. Zero-Reference Lighting Estimation Diffusion Model for Low-Light Image Enhancement. *arXiv*, 2024. [arXiv:2403.02879](https://arxiv.org/abs/2403.02879)
[60] Hai Jiang, Ao Luo, Haoqiang Fan et al.. Low-Light Image Enhancement with Wavelet-Based Diffusion Models. *ACM Transactions on Graphics*, 2023. [DOI:10.1145/3618373](https://doi.org/10.1145/3618373)
[61] Kangle Wu, Jun Huang, Yong Ma et al.. Cycle-Retinex: Unpaired Low-Light Image Enhancement via Retinex-Inline CycleGAN. *IEEE Transactions on Multimedia*, 2023. [DOI:10.1109/tmm.2023.3278385](https://doi.org/10.1109/tmm.2023.3278385)
[62] Tingting Wu, Wenna Wu, Ying Yang et al.. Retinex Image Enhancement Based on Sequential Decomposition With a Plug-and-Play Framework. *IEEE Transactions on Neural Networks and Learning Systems*, 2023. [DOI:10.1109/tnnls.2023.3280037](https://doi.org/10.1109/tnnls.2023.3280037)
[63] Junhao Tian, Jianwei Zhang. A Zero-Shot Low Light Image Enhancement Method Integrating Gating Mechanism. *Sensors*, 2023. [DOI:10.3390/s23167306](https://doi.org/10.3390/s23167306)
[64] Ling Li, Dong Liang, Yuanhang Gao et al.. ALL-E: Aesthetics-guided Low-light Image Enhancement. *arXiv*, 2023. [arXiv:2304.14610](https://arxiv.org/abs/2304.14610)
[65] Xiaofeng Liu, Jiaxin Gao, Xin Fan et al.. Advancing Unsupervised Low-light Image Enhancement: Noise Estimation, Illumination Interpolation, and Self-Regulation. *arXiv*, 2023. [arXiv:2305.10223](https://arxiv.org/abs/2305.10223)
[66] Shuning Xu, Xiangyu Chen, Binbin Song et al.. CNN Injected Transformer for Image Exposure Correction. *arXiv*, 2023. [arXiv:2309.04366](https://arxiv.org/abs/2309.04366)
[67] Savvas Panagiotou, Anna S. Bosman. Denoising Diffusion Post-Processing for Low-Light Image Enhancement. *arXiv*, 2023. [arXiv:2303.09627](https://arxiv.org/abs/2303.09627)
[68] Xunpeng Yi, Han Xu, Hao Zhang et al.. Diff-Retinex: Rethinking Low-light Image Enhancement with A Generative Diffusion Model. *Accepted by ICCV 2023*, 2023. [arXiv:2308.13164](https://arxiv.org/abs/2308.13164)
[69] Shuzhou Yang, Xuanyu Zhang, Yinhuai Wang et al.. DiffLLE: Diffusion-guided Domain Calibration for Unsupervised Low-light Image Enhancement. *arXiv*, 2023. [arXiv:2308.09279](https://arxiv.org/abs/2308.09279)
[70] Huake Wang, Xingsong Hou, Chengcu Liu et al.. Dual Degradation-Inspired Deep Unfolding Network for Low-Light Image Enhancement. *arXiv*, 2023. [arXiv:2308.02776](https://arxiv.org/abs/2308.02776)
[71] Xiaoke Shang, Gehui Li, Zhiying Jiang et al.. Holistic Dynamic Frequency Transformer for Image Fusion and Exposure Correction. *arXiv*, 2023. [arXiv:2309.01183](https://arxiv.org/abs/2309.01183)
[72] Shuzhou Yang, Moxuan Ding, Yanmin Wu et al.. Implicit Neural Representation for Cooperative Low-light Image Enhancement. *arXiv*, 2023. [arXiv:2303.11722](https://arxiv.org/abs/2303.11722)
[73] Yuhui Wu, Guoqing Wang, Zhiwen Wang et al.. JoReS-Diff: Joint Retinex and Semantic Priors in Diffusion Model for Low-light Image Enhancement. *arXiv*, 2023. [arXiv:2312.12826](https://arxiv.org/abs/2312.12826)
[74] Yuantong Zhang, Baoxin Teng, Daiqin Yang et al.. Learning a Single Convolutional Layer Model for Low Light Image Enhancement. *arXiv*, 2023. [arXiv:2305.14039](https://arxiv.org/abs/2305.14039)
[75] Dewei Zhou, Zongxin Yang, Yi Yang. Pyramid Diffusion Models For Low-light Image Enhancement. *IJCAI2023*, 2023. [arXiv:2305.10028](https://arxiv.org/abs/2305.10028)
[76] Yuanhao Cai, Hao Bian, Jing Lin et al.. Retinexformer: One-stage Retinex-based Transformer for Low-light Image Enhancement. *ICCV 2023 top-10 most cited; NTIRE 2024-2026 winning solutions; The first Transformer-based method for low-light image enhancement*, 2023. [arXiv:2303.06705](https://arxiv.org/abs/2303.06705)
[77] Miao Zhang, Yiqing Shen, Shenghui Zhong. SCRNet: a Retinex Structure-based Low-light Enhancement Model Guided by Spatial Consistency. *arXiv*, 2023. [arXiv:2305.08053](https://arxiv.org/abs/2305.08053)
[78] Jianyu Wen, Chenhao Wu, Tong Zhang et al.. Self-Reference Deep Adaptive Curve Estimation for Low-Light Image Enhancement. *arXiv*, 2023. [arXiv:2308.08197](https://arxiv.org/abs/2308.08197)
[79] Yu Zhang, Xiaoguang Di, Junde Wu et al.. Simplifying Low-Light Image Enhancement Networks with Relative Loss Functions. *arXiv*, 2023. [arXiv:2304.02978](https://arxiv.org/abs/2304.02978)
[80] Zhijian Luo, Jiahui Tang, Yueen Hou et al.. Unsupervised Low Light Image Enhancement Using SNR-Aware Swin Transformer. *arXiv*, 2023. [arXiv:2306.02082](https://arxiv.org/abs/2306.02082)
[81] Muhammad Tahir Rasheed, Guiyu Guo, Daming Shi et al.. An Empirical Study on Retinex Methods for Low-Light Image Enhancement. *Remote Sensing*, 2022. [DOI:10.3390/rs14184608](https://doi.org/10.3390/rs14184608)
[82] Huu-Phu Do, Hao-Chien Hsueh, Tzu-Hao Chiang et al.. ExReg: Wide-range Photo Exposure Correction via a Multi-dimensional Regressor with Attention. *arXiv*, 2022. [arXiv:2212.14801](https://arxiv.org/abs/2212.14801)
[83] Fevziye Irem Eyiokur, Dogucan Yaman, Hazım Kemal Ekenel et al.. Exposure Correction Model to Enhance Image Quality. *Accepted for CVPR2022 NTIRE Workshop*, 2022. [arXiv:2204.10648](https://arxiv.org/abs/2204.10648)
[84] Xiaochun Lei, Weiliang Mai, Junlin Xie et al.. KinD-LCE Curve Estimation And Retinex Fusion On Low-Light Image. *arXiv*, 2022. [arXiv:2207.09210](https://arxiv.org/abs/2207.09210)
[85] Xinyi Liu, Qi Xie, Qian Zhao et al.. Low-light Image Enhancement by Retinex Based Algorithm Unrolling and Adjustment. *arXiv*, 2022. [arXiv:2202.05972](https://arxiv.org/abs/2202.05972)
[86] Tingting Wu, Wenna Wu, Ying Yang et al.. Retinex Image Enhancement Based on Sequential Decomposition With a Plug-and-Play Framework. *arXiv*, 2022. [arXiv:2210.05436](https://arxiv.org/abs/2210.05436)
[87] Cong Wang, Jinshan Pan, Xiao-Ming Wu. Structural Prior Guided Generative Adversarial Transformers for Low-Light Image Enhancement. *arXiv*, 2022. [arXiv:2207.07828](https://arxiv.org/abs/2207.07828)
[88] Danni Huang, Lingyu Zhu, Zihao Lin et al.. The Loop Game: Quality Assessment and Optimization for Low-Light Image Enhancement. *arXiv*, 2022. [arXiv:2202.09738](https://arxiv.org/abs/2202.09738)
[89] Chongyi Li, Chunle Guo, Change Loy Chen. Learning to Enhance Low-Light Image via Zero-Reference Deep Curve Estimation. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 2021. [DOI:10.1109/tpami.2021.3063604](https://doi.org/10.1109/tpami.2021.3063604)
[90] Wenhan Yang, Wenjing Wang, Haofeng Huang et al.. Sparse Gradient Regularized Deep Retinex Network for Robust Low-Light Image Enhancement. *IEEE Transactions on Image Processing*, 2021. [DOI:10.1109/tip.2021.3050850](https://doi.org/10.1109/tip.2021.3050850)
[91] Zunjin Zhao, Bangshu Xiong, Lei Wang et al.. RetinexDIP: A Unified Deep Framework for Low-Light Image Enhancement. *IEEE Transactions on Circuits and Systems for Video Technology*, 2021. [DOI:10.1109/tcsvt.2021.3073371](https://doi.org/10.1109/tcsvt.2021.3073371)
[92] Shouxin Liu, Wei Long, Lei He et al.. Retinex-Based Fast Algorithm for Low-Light Image Enhancement. *Entropy*, 2021. [DOI:10.3390/e23060746](https://doi.org/10.3390/e23060746)
[93] Seonggwan Ko, Jinsun Park, Byungjoo Chae et al.. Learning Lightweight Low-Light Enhancement Network Using Pseudo Well-Exposed Images. *IEEE Signal Processing Letters*, 2021. [DOI:10.1109/lsp.2021.3134943](https://doi.org/10.1109/lsp.2021.3134943)
[94] Qiuzhuo Liu, Yaqin Luo, Ke Li et al.. Single Image Defogging Method Based on Image Patch Decomposition and Multi-Exposure Image Fusion. *Frontiers in Neurorobotics*, 2021. [DOI:10.3389/fnbot.2021.700483](https://doi.org/10.3389/fnbot.2021.700483)
[95] Zhuqing Jiang, Haotian Li, Liangjie Liu et al.. A Switched View of Retinex: Deep Self-Regularized Low-Light Image Enhancement. *Neurocomputing 454 (2021): 361-372*, 2021. [arXiv:2101.00603](https://arxiv.org/abs/2101.00603)
[96] Zilong Chen, Yaling Liang, Minghui Du. Attention based Broadly Self-guided Network for Low light Image Enhancement. *arXiv*, 2021. [arXiv:2112.06226](https://arxiv.org/abs/2112.06226)
[97] Shijie Hao, Xu Han, Yanrong Guo et al.. Decoupled Low-light Image Enhancement. *arXiv*, 2021. [arXiv:2111.14458](https://arxiv.org/abs/2111.14458)
[98] Hao Hou, Yingkun Hou, Yuxuan Shi et al.. NLHD: A Pixel-Level Non-Local Retinex Model for Low-Light Image Enhancement. *arXiv*, 2021. [arXiv:2106.06971](https://arxiv.org/abs/2106.06971)
[99] Rongkai Zhang, Lanqing Guo, Siyu Huang et al.. ReLLIE: Deep Reinforcement Learning for Customized Low-Light Image Enhancement. *arXiv*, 2021. [arXiv:2107.05830](https://arxiv.org/abs/2107.05830)
[100] Yu Zhang, Xiaoguang Di, Bin Zhang et al.. Self-supervised Low Light Image Enhancement and Denoising. *arXiv*, 2021. [arXiv:2103.00832](https://arxiv.org/abs/2103.00832)
[101] Feng Zhang, Yuanjie Shao, Yishi Sun et al.. Unsupervised Low-Light Image Enhancement via Histogram Equalization Prior. *arXiv*, 2021. [arXiv:2112.01766](https://arxiv.org/abs/2112.01766)
[102] Wencheng Wang, Xiaojin Wu, Xiaohui Yuan et al.. An Experiment-Based Review of Low-Light Image Enhancement Methods. *IEEE Access*, 2020. [DOI:10.1109/access.2020.2992749](https://doi.org/10.1109/access.2020.2992749)
[103] Shijie Hao, Xu Han, Yanrong Guo et al.. Low-Light Image Enhancement With Semi-Decoupled Decomposition. *IEEE Transactions on Multimedia*, 2020. [DOI:10.1109/tmm.2020.2969790](https://doi.org/10.1109/tmm.2020.2969790)
[104] Li-Wen Wang, Zhi-Song Liu, Wan-Chi Siu et al.. Lightening Network for Low-Light Image Enhancement. *IEEE Transactions on Image Processing*, 2020. [DOI:10.1109/tip.2020.3008396](https://doi.org/10.1109/tip.2020.3008396)
[105] Mahmoud Afifi, Konstantinos G. Derpanis, Björn Ommer et al.. Learning to Correct Overexposed and Underexposed Photos. *OpenAlex*, 2020. [链接](https://openalex.org/W3013064860)
[106] Dokyeong Kwon, Guisik Kim, Junseok Kwon. DALE : Dark Region-Aware Low-light Image Enhancement. *arXiv*, 2020. [arXiv:2008.12493](https://arxiv.org/abs/2008.12493)
[107] Jinxiu Liang, Yong Xu, Yuhui Quan et al.. Deep Bilateral Retinex for Low-Light Image Enhancement. *arXiv*, 2020. [arXiv:2007.02018](https://arxiv.org/abs/2007.02018)
[108] Myo Zaw Kyi, Kunihito Yamamori, Masaru Aikawa et al.. Fast Retinex Image Enhancement Using CUDA. *Institutional Repositories DataBase (IRDB)*, 2020. [链接](https://openalex.org/W7207998515)
[109] Risheng Liu, Long Ma, Jiaao Zhang et al.. Retinex-inspired Unrolling with Cooperative Prior Architecture Search for Low-light Image Enhancement. *arXiv*, 2020. [arXiv:2012.05609](https://arxiv.org/abs/2012.05609)
[110] Shuai Liu, Caixia Hong, Jing He et al.. Robust Nonparametric Distribution Transfer with Exposure Correction for Image Neural Style Transfer. *Sensors*, 2020. [DOI:10.3390/s20185232](https://doi.org/10.3390/s20185232)
[111] Lijun Zhang, Xiao Liu, Erik Learned-Miller et al.. SID-NISM: A Self-supervised Low-light Image Enhancement Framework. *arXiv*, 2020. [arXiv:2012.08707](https://arxiv.org/abs/2012.08707)
[112] Wei Xiong, Ding Liu, Xiaohui Shen et al.. Unsupervised Low-light Image Enhancement with Decoupled Networks. *arXiv*, 2020. [arXiv:2005.02818](https://arxiv.org/abs/2005.02818)
[113] Wenqi Ren, Sifei Liu, Lin Ma et al.. Low-Light Image Enhancement via a Deep Hybrid Network. *IEEE Transactions on Image Processing*, 2019. [DOI:10.1109/tip.2019.2910412](https://doi.org/10.1109/tip.2019.2910412)
[114] Yousef Atoum, Mao Ye, Liu Ren et al.. Color-wise Attention Network for Low-light Image Enhancement. *arXiv*, 2019. [arXiv:1911.08681](https://arxiv.org/abs/1911.08681)
[115] Qing Zhang, Yongwei Nie, Wei-Shi Zheng. Dual Illumination Estimation for Robust Exposure Correction. *arXiv*, 2019. [arXiv:1910.13688](https://arxiv.org/abs/1910.13688)
[116] Yangming Shi, Xiaopo Wu, Ming Zhu. Low-light Image Enhancement Algorithm Based on Retinex and Generative Adversarial Network. *arXiv*, 2019. [arXiv:1906.06027](https://arxiv.org/abs/1906.06027)
[117] Yang Wang, Yang Cao, Zheng-Jun Zha et al.. Progressive Retinex: Mutually Reinforced Illumination-Noise Perception Network for Low Light Image Enhancement. *arXiv*, 2019. [arXiv:1911.11323](https://arxiv.org/abs/1911.11323)
[118] Mading Li, Jiaying Liu, Wenhan Yang et al.. Structure-Revealing Low-Light Image Enhancement Via Robust Retinex Model. *IEEE Transactions on Image Processing*, 2018. [DOI:10.1109/tip.2018.2810539](https://doi.org/10.1109/tip.2018.2810539)
[119] Seonhee Park, Soohwan Yu, Minseo Kim et al.. Dual Autoencoder Network for Retinex-Based Low-Light Image Enhancement. *IEEE Access*, 2018. [DOI:10.1109/access.2018.2812809](https://doi.org/10.1109/access.2018.2812809)
[120] Chen Wei, Wenjing Wang, Wenhan Yang et al.. Deep Retinex Decomposition for Low-Light Enhancement. *arXiv*, 2018. [arXiv:1808.04560](https://arxiv.org/abs/1808.04560)
[121] Masayuki Tanaka, Takashi Shibata, Masatoshi Okutomi. Gradient-Based Low-Light Image Enhancement. *arXiv*, 2018. [arXiv:1809.09297](https://arxiv.org/abs/1809.09297)
[122] Seonhee Park, Soohwan Yu, Byeongho Moon et al.. Low-light image enhancement using variational optimization-based retinex model. *IEEE Transactions on Consumer Electronics*, 2017. [DOI:10.1109/tce.2017.014847](https://doi.org/10.1109/tce.2017.014847)
[123] Farzaneh Koohestani, Zahra Nabizadeh, Nader Karimi et al.. BrightVAE: luminosity enhancement in underexposed endoscopic images. *International Journal of Computer Assisted Radiology and Surgery*, 2026. [DOI:10.1007/s11548-026-03573-8](https://doi.org/10.1007/s11548-026-03573-8)
[124] Haixiong Ye, Shuai Wang, Yu Wu et al.. DDPMformer: A diffusion-transformer framework with auto-encoder constraint for low-light image enhancement. *Journal of Visual Communication and Image Representation*, 2026. [DOI:10.1016/j.jvcir.2026.104853](https://doi.org/10.1016/j.jvcir.2026.104853)
[125] Maheshkumar H. Kolekar, Ashish Raj, Samprit Bose. RLDT-Net: A Retinex-guided latent diffusion and transformer framework for low-light image enhancement. *Journal of Visual Communication and Image Representation*, 2026. [DOI:10.1016/j.jvcir.2026.104831](https://doi.org/10.1016/j.jvcir.2026.104831)
[126] Yanpeng Cao, Yue Wang, MingHui Liang et al.. Low-light image enhancement technology based on vision transformer. *Pattern Analysis and Applications*, 2026. [DOI:10.1007/s10044-026-01756-2](https://doi.org/10.1007/s10044-026-01756-2)
[127] Tan Wei You, Tan Jian Ding, Lee Yan Kang et al.. Low-light image enhancement via deep curve estimation with feature refinement. *Optik*, 2026. [DOI:10.1016/j.ijleo.2026.172729](https://doi.org/10.1016/j.ijleo.2026.172729)
[128] Yating Tang, Yudong Liang, Wei Wei et al.. Region-aware exposure correction via semantic exposure prior. *Pattern Recognition*, 2026. [DOI:10.1016/j.patcog.2026.115247](https://doi.org/10.1016/j.patcog.2026.115247)
[129] Runhua Jiang, Jianbin Zhao, Kaikai Hao et al.. Transferable diffusion transformer for low-light image enhancement. *Multimedia Systems*, 2026. [DOI:10.1007/s00530-026-02330-w](https://doi.org/10.1007/s00530-026-02330-w)
[130] Shangquan Sun, Wenqi Ren, Jingyang Peng et al.. DI-Retinex: Digital-Imaging Retinex Model for Low-Light Image Enhancement. *International Journal of Computer Vision*, 2025. [DOI:10.1007/s11263-025-02542-z](https://doi.org/10.1007/s11263-025-02542-z)
[131] Ling Zhang, Zhenyu Li, Liang Cheng et al.. DLIENet: A lightweight low-light image enhancement network via knowledge distillation. *Pattern Recognition*, 2025. [DOI:10.1016/j.patcog.2025.111777](https://doi.org/10.1016/j.patcog.2025.111777)
[132] Yonghua Zhang, Yujie Ding, Hongxuan Xie et al.. TransDiff: Transformer-based diffusion model for low-light image enhancement. *Neurocomputing*, 2025. [DOI:10.1016/j.neucom.2025.131174](https://doi.org/10.1016/j.neucom.2025.131174)
[133] Jianming Zhang, Zhijian Feng, Jia Jiang et al.. RGB-Net: transformer-based lightweight low-light image enhancement network via RGB channel separation. *Multimedia Systems*, 2025. [DOI:10.1007/s00530-025-01750-4](https://doi.org/10.1007/s00530-025-01750-4)
[134] Kai Shang, Mingwen Shao, Chao Wang et al.. Training-free prior guided diffusion model for zero-reference low-light image enhancement. *Neurocomputing*, 2024. [DOI:10.1016/j.neucom.2024.128974](https://doi.org/10.1016/j.neucom.2024.128974)
[135] Jiahao Wu, Dandan Zhan, Zhi Juan Jin. Understanding and improving zero-reference deep curve estimation for low-light image enhancement. *Applied Intelligence*, 2024. [DOI:10.1007/s10489-024-05534-7](https://doi.org/10.1007/s10489-024-05534-7)
[136] De Meng, Zhichun Lei. Adaptive lightweight Transformer network for low-light image enhancement. *Signal, Image and Video Processing*, 2024. [DOI:10.1007/s11760-024-03239-5](https://doi.org/10.1007/s11760-024-03239-5)
[137] Saijie Fan, Wei Fang Liang, Derui Ding et al.. LACN: A lightweight attention-guided ConvNeXt network for low-light image enhancement. *Engineering Applications of Artificial Intelligence*, 2022. [DOI:10.1016/j.engappai.2022.105632](https://doi.org/10.1016/j.engappai.2022.105632)
[138] Rongtai Cai, Zekun Chen. Brain-like retinex: A biologically plausible retinex algorithm for low light image enhancement. *Pattern Recognition*, 2022. [DOI:10.1016/j.patcog.2022.109195](https://doi.org/10.1016/j.patcog.2022.109195)
[139] Jiaying Liu, Dejia Xu, Wenhan Yang et al.. Benchmarking Low-Light Image Enhancement and Beyond. *International Journal of Computer Vision*, 2021. [DOI:10.1007/s11263-020-01418-8](https://doi.org/10.1007/s11263-020-01418-8)
[140] Xiaomei Feng, Jinjiang Li, Zhen Hua et al.. Low-light image enhancement based on multi-illumination estimation. *Applied Intelligence*, 2021. [DOI:10.1007/s10489-020-02119-y](https://doi.org/10.1007/s10489-020-02119-y)

## 附录 A：其余检索到的文献

| 编号 | 短名 | 标题 | 年份 | 来源 | 类别 | 链接 |
|---|---|---|---|---|---|---|
| [19] | Rethinking Exposure Corr… | Rethinking Exposure Correction for Spatially Non-uniform Degradation | 2026 | arXiv | 其他 / 综合方法 | [arXiv:2604.04136](https://arxiv.org/abs/2604.04136) |
| [21] | Stabilizing Illumination… | Stabilizing Illumination Conditioning in SSM-Based Low-Light Image Enhancement with Bottle… | 2026 | arXiv | Retinex 分解与光照估计 | [arXiv:2610.22958](https://arxiv.org/abs/2610.22958) |
| [22] | Unified RAW Image Exposu… | Unified RAW Image Exposure Correction and Restoration via Linear Illumination and Frequenc… | 2026 | arXiv | Retinex 分解与光照估计 | [arXiv:2610.28191](https://arxiv.org/abs/2610.28191) |
| [25] | Efficient Image Enhancem… | Efficient Image Enhancement With a Diffusion-Based Frequency Prior | 2025 | IEEE Transactions on C… | 端到端 CNN / Transf… | [DOI:10.1109/tcsvt.2025.3549351](https://doi.org/10.1109/tcsvt.2025.3549351) |
| [26] | A Lightweight Low-Light… | A Lightweight Low-Light Image Enhancement Network via Channel Prior and Gamma Correction | 2025 | International Journal… | 轻量化与边缘部署 | [DOI:10.1142/s0218001425540138](https://doi.org/10.1142/s0218001425540138) |
| [27] | Structure-Guided Diffusi… | Structure-Guided Diffusion Transformer for Low-Light Image Enhancement | 2025 | IEEE Transactions on M… | 端到端 CNN / Transf… | [DOI:10.1109/tmm.2025.3613117](https://doi.org/10.1109/tmm.2025.3613117) |
| [28] | MCATD | MCATD: Multi-Scale Contextual Attention Transformer Diffusion for Unsupervised Low-Light I… | 2025 | IEEE Access | 端到端 CNN / Transf… | [DOI:10.1109/access.2025.3573171](https://doi.org/10.1109/access.2025.3573171) |
| [31] | AGCSNet | AGCSNet: High‐contrast image‐exposure correction with automatic illumination‐map attention… | 2025 | ETRI Journal | Retinex 分解与光照估计 | [DOI:10.4218/etrij.2024-0294](https://doi.org/10.4218/etrij.2024-0294) |
| [32] | WTEC | WTEC: a wavelet transform–based image exposure correction method | 2025 | Journal of Electronic… | 端到端 CNN / Transf… | [DOI:10.1117/1.jei.34.1.013040](https://doi.org/10.1117/1.jei.34.1.013040) |
| [33] | A multi scale spatial | A multi scale spatial attention based zero shot learning framework for low light image enh… | 2025 | Scientific Reports | 端到端 CNN / Transf… | [DOI:10.1038/s41598-025-30479-3](https://doi.org/10.1038/s41598-025-30479-3) |
| [35] | ERetinex | ERetinex: Event Camera Meets Retinex Theory for Low-Light Image Enhancement | 2025 | arXiv | Retinex 分解与光照估计 | [arXiv:2503.02484](https://arxiv.org/abs/2503.02484) |
| [36] | HistRetinex | HistRetinex: Optimizing Retinex model in Histogram Domain for Efficient Low-Light Image En… | 2025 | Currently, this manusc… | Retinex 分解与光照估计 | [arXiv:2510.21100](https://arxiv.org/abs/2510.21100) |
| [37] | IllumFlow | IllumFlow: Illumination-Adaptive Low-Light Enhancement via Conditional Rectified Flow and… | 2025 | arXiv | Retinex 分解与光照估计 | [arXiv:2511.02411](https://arxiv.org/abs/2511.02411) |
| [39] | Poisson Informed Retinex… | Poisson Informed Retinex Network for Extreme Low-Light Image Enhancement | 2025 | arXiv | Retinex 分解与光照估计 | [arXiv:2506.04470](https://arxiv.org/abs/2506.04470) |
| [40] | Recognition-Oriented Low… | Recognition-Oriented Low-Light Image Enhancement based on Global and Pixelwise Optimizatio… | 2025 | arXiv | 其他 / 综合方法 | [arXiv:2501.04210](https://arxiv.org/abs/2501.04210) |
| [41] | Self-supervision via Con… | Self-supervision via Controlled Transformation and Unpaired Self-conditioning for Low-ligh… | 2025 | IEEE Transactions on I… | 无监督 / 零参考 | [arXiv:2503.00642](https://arxiv.org/abs/2503.00642) |
| [42] | Structure-guided Diffusi… | Structure-guided Diffusion Transformer for Low-Light Image Enhancement | 2025 | IEEE Transactions on M… | 端到端 CNN / Transf… | [arXiv:2504.15054](https://arxiv.org/abs/2504.15054) |
| [43] | Towards Lightest Low-Lig… | Towards Lightest Low-Light Image Enhancement Architecture for Mobile Devices | 2025 | arXiv | 轻量化与边缘部署 | [arXiv:2507.04277](https://arxiv.org/abs/2507.04277) |
| [44] | Unsupervised Exposure Co… | Unsupervised Exposure Correction | 2025 | arXiv | 无监督 / 零参考 | [arXiv:2507.17252](https://arxiv.org/abs/2507.17252) |
| [46] | A Lightweight Low-Light… | A Lightweight Low-Light Image Enhancement Network via Channel Prior and Gamma Correction | 2024 | International Journal… | 轻量化与边缘部署 | [arXiv:2402.18147](https://arxiv.org/abs/2402.18147) |
| [47] | CAPformer | CAPformer: Compression-Aware Pre-trained Transformer for Low-Light Image Enhancement | 2024 | arXiv | 端到端 CNN / Transf… | [arXiv:2407.07056](https://arxiv.org/abs/2407.07056) |
| [48] | DI-Retinex | DI-Retinex: Digital-Imaging Retinex Theory for Low-Light Image Enhancement | 2024 | arXiv | Retinex 分解与光照估计 | [arXiv:2404.03327](https://arxiv.org/abs/2404.03327) |
| [49] | ECMamba | ECMamba: Consolidating Selective State Space Model with Retinex Guidance for Efficient Mul… | 2024 | Accepted by NeurIPS 20… | Retinex 分解与光照估计 | [arXiv:2410.21535](https://arxiv.org/abs/2410.21535) |
| [50] | LYT-NET | LYT-NET: Lightweight YUV Transformer-based Network for Low-light Image Enhancement | 2024 | arXiv | 端到端 CNN / Transf… | [arXiv:2401.15204](https://arxiv.org/abs/2401.15204) |
| [51] | Latent Disentanglement f… | Latent Disentanglement for Low Light Image Enhancement | 2024 | arXiv | Retinex 分解与光照估计 | [arXiv:2408.06245](https://arxiv.org/abs/2408.06245) |
| [52] | Learning Exposure Correc… | Learning Exposure Correction in Dynamic Scenes | 2024 | arXiv | Retinex 分解与光照估计 | [arXiv:2402.17296](https://arxiv.org/abs/2402.17296) |
| [53] | LightenDiffusion | LightenDiffusion: Unsupervised Low-Light Image Enhancement with Latent-Retinex Diffusion M… | 2024 | Accepted by ECCV 2024 | Retinex 分解与光照估计 | [arXiv:2407.08939](https://arxiv.org/abs/2407.08939) |
| [54] | Low-light Image Enhancem… | Low-light Image Enhancement via CLIP-Fourier Guided Wavelet Diffusion | 2024 | arXiv | 端到端 CNN / Transf… | [arXiv:2401.03788](https://arxiv.org/abs/2401.03788) |
| [56] | Retinexmamba | Retinexmamba: Retinex-based Mamba for Low-light Image Enhancement | 2024 | arXiv | Retinex 分解与光照估计 | [arXiv:2405.03349](https://arxiv.org/abs/2405.03349) |
| [57] | Troublemaker Learning fo… | Troublemaker Learning for Low-Light Image Enhancement | 2024 | arXiv | 端到端 CNN / Transf… | [arXiv:2402.04584](https://arxiv.org/abs/2402.04584) |
| [58] | Unsupervised Low-light I… | Unsupervised Low-light Image Enhancement with Lookup Tables and Diffusion Priors | 2024 | arXiv | 端到端 CNN / Transf… | [arXiv:2409.18899](https://arxiv.org/abs/2409.18899) |
| [59] | Zero-Reference Lighting… | Zero-Reference Lighting Estimation Diffusion Model for Low-Light Image Enhancement | 2024 | arXiv | 无监督 / 零参考 | [arXiv:2403.02879](https://arxiv.org/abs/2403.02879) |
| [60] | Low-Light Image Enhancem… | Low-Light Image Enhancement with Wavelet-Based Diffusion Models | 2023 | ACM Transactions on Gr… | 端到端 CNN / Transf… | [DOI:10.1145/3618373](https://doi.org/10.1145/3618373) |
| [61] | Cycle-Retinex | Cycle-Retinex: Unpaired Low-Light Image Enhancement via Retinex-Inline CycleGAN | 2023 | IEEE Transactions on M… | Retinex 分解与光照估计 | [DOI:10.1109/tmm.2023.3278385](https://doi.org/10.1109/tmm.2023.3278385) |
| [62] | Retinex Image Enhancemen… | Retinex Image Enhancement Based on Sequential Decomposition With a Plug-and-Play Framework | 2023 | IEEE Transactions on N… | Retinex 分解与光照估计 | [DOI:10.1109/tnnls.2023.3280037](https://doi.org/10.1109/tnnls.2023.3280037) |
| [63] | A Zero-Shot Low Light | A Zero-Shot Low Light Image Enhancement Method Integrating Gating Mechanism | 2023 | Sensors | 无监督 / 零参考 | [DOI:10.3390/s23167306](https://doi.org/10.3390/s23167306) |
| [64] | ALL-E | ALL-E: Aesthetics-guided Low-light Image Enhancement | 2023 | arXiv | 其他 / 综合方法 | [arXiv:2304.14610](https://arxiv.org/abs/2304.14610) |
| [65] | Advancing Unsupervised L… | Advancing Unsupervised Low-light Image Enhancement: Noise Estimation, Illumination Interpo… | 2023 | arXiv | Retinex 分解与光照估计 | [arXiv:2305.10223](https://arxiv.org/abs/2305.10223) |
| [66] | CNN Injected Transformer… | CNN Injected Transformer for Image Exposure Correction | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2309.04366](https://arxiv.org/abs/2309.04366) |
| [67] | Denoising Diffusion Post… | Denoising Diffusion Post-Processing for Low-Light Image Enhancement | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2303.09627](https://arxiv.org/abs/2303.09627) |
| [68] | Diff-Retinex | Diff-Retinex: Rethinking Low-light Image Enhancement with A Generative Diffusion Model | 2023 | Accepted by ICCV 2023 | 端到端 CNN / Transf… | [arXiv:2308.13164](https://arxiv.org/abs/2308.13164) |
| [69] | DiffLLE | DiffLLE: Diffusion-guided Domain Calibration for Unsupervised Low-light Image Enhancement | 2023 | arXiv | 无监督 / 零参考 | [arXiv:2308.09279](https://arxiv.org/abs/2308.09279) |
| [70] | Dual Degradation-Inspire… | Dual Degradation-Inspired Deep Unfolding Network for Low-Light Image Enhancement | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2308.02776](https://arxiv.org/abs/2308.02776) |
| [71] | Holistic Dynamic Frequen… | Holistic Dynamic Frequency Transformer for Image Fusion and Exposure Correction | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2309.01183](https://arxiv.org/abs/2309.01183) |
| [72] | Implicit Neural Represen… | Implicit Neural Representation for Cooperative Low-light Image Enhancement | 2023 | arXiv | 无监督 / 零参考 | [arXiv:2303.11722](https://arxiv.org/abs/2303.11722) |
| [73] | JoReS-Diff | JoReS-Diff: Joint Retinex and Semantic Priors in Diffusion Model for Low-light Image Enhan… | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2312.12826](https://arxiv.org/abs/2312.12826) |
| [74] | Learning a Single Convol… | Learning a Single Convolutional Layer Model for Low Light Image Enhancement | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2305.14039](https://arxiv.org/abs/2305.14039) |
| [75] | Pyramid Diffusion Models… | Pyramid Diffusion Models For Low-light Image Enhancement | 2023 | IJCAI2023 | 端到端 CNN / Transf… | [arXiv:2305.10028](https://arxiv.org/abs/2305.10028) |
| [76] | Retinexformer | Retinexformer: One-stage Retinex-based Transformer for Low-light Image Enhancement | 2023 | ICCV 2023 top-10 most… | 端到端 CNN / Transf… | [arXiv:2303.06705](https://arxiv.org/abs/2303.06705) |
| [77] | SCRNet | SCRNet: a Retinex Structure-based Low-light Enhancement Model Guided by Spatial Consistenc… | 2023 | arXiv | Retinex 分解与光照估计 | [arXiv:2305.08053](https://arxiv.org/abs/2305.08053) |
| [78] | Self-Reference Deep Adap… | Self-Reference Deep Adaptive Curve Estimation for Low-Light Image Enhancement | 2023 | arXiv | 无监督 / 零参考 | [arXiv:2308.08197](https://arxiv.org/abs/2308.08197) |
| [79] | Simplifying Low-Light Im… | Simplifying Low-Light Image Enhancement Networks with Relative Loss Functions | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2304.02978](https://arxiv.org/abs/2304.02978) |
| [80] | Unsupervised Low Light I… | Unsupervised Low Light Image Enhancement Using SNR-Aware Swin Transformer | 2023 | arXiv | 端到端 CNN / Transf… | [arXiv:2306.02082](https://arxiv.org/abs/2306.02082) |
| [81] | An Empirical Study on | An Empirical Study on Retinex Methods for Low-Light Image Enhancement | 2022 | Remote Sensing | Retinex 分解与光照估计 | [DOI:10.3390/rs14184608](https://doi.org/10.3390/rs14184608) |
| [82] | ExReg | ExReg: Wide-range Photo Exposure Correction via a Multi-dimensional Regressor with Attenti… | 2022 | arXiv | 端到端 CNN / Transf… | [arXiv:2212.14801](https://arxiv.org/abs/2212.14801) |
| [83] | Exposure Correction Mode… | Exposure Correction Model to Enhance Image Quality | 2022 | Accepted for CVPR2022… | 其他 / 综合方法 | [arXiv:2204.10648](https://arxiv.org/abs/2204.10648) |
| [84] | KinD-LCE Curve Estimatio… | KinD-LCE Curve Estimation And Retinex Fusion On Low-Light Image | 2022 | arXiv | Retinex 分解与光照估计 | [arXiv:2207.09210](https://arxiv.org/abs/2207.09210) |
| [85] | Low-light Image Enhancem… | Low-light Image Enhancement by Retinex Based Algorithm Unrolling and Adjustment | 2022 | arXiv | Retinex 分解与光照估计 | [arXiv:2202.05972](https://arxiv.org/abs/2202.05972) |
| [86] | Retinex Image Enhancemen… | Retinex Image Enhancement Based on Sequential Decomposition With a Plug-and-Play Framework | 2022 | arXiv | Retinex 分解与光照估计 | [arXiv:2210.05436](https://arxiv.org/abs/2210.05436) |
| [87] | Structural Prior Guided… | Structural Prior Guided Generative Adversarial Transformers for Low-Light Image Enhancemen… | 2022 | arXiv | 端到端 CNN / Transf… | [arXiv:2207.07828](https://arxiv.org/abs/2207.07828) |
| [88] | The Loop Game | The Loop Game: Quality Assessment and Optimization for Low-Light Image Enhancement | 2022 | arXiv | 其他 / 综合方法 | [arXiv:2202.09738](https://arxiv.org/abs/2202.09738) |
| [89] | Learning to Enhance Low-… | Learning to Enhance Low-Light Image via Zero-Reference Deep Curve Estimation | 2021 | IEEE Transactions on P… | 无监督 / 零参考 | [DOI:10.1109/tpami.2021.3063604](https://doi.org/10.1109/tpami.2021.3063604) |
| [90] | Sparse Gradient Regulari… | Sparse Gradient Regularized Deep Retinex Network for Robust Low-Light Image Enhancement | 2021 | IEEE Transactions on I… | Retinex 分解与光照估计 | [DOI:10.1109/tip.2021.3050850](https://doi.org/10.1109/tip.2021.3050850) |
| [91] | RetinexDIP | RetinexDIP: A Unified Deep Framework for Low-Light Image Enhancement | 2021 | IEEE Transactions on C… | Retinex 分解与光照估计 | [DOI:10.1109/tcsvt.2021.3073371](https://doi.org/10.1109/tcsvt.2021.3073371) |
| [92] | Retinex-Based Fast Algor… | Retinex-Based Fast Algorithm for Low-Light Image Enhancement | 2021 | Entropy | Retinex 分解与光照估计 | [DOI:10.3390/e23060746](https://doi.org/10.3390/e23060746) |
| [93] | Learning Lightweight Low… | Learning Lightweight Low-Light Enhancement Network Using Pseudo Well-Exposed Images | 2021 | IEEE Signal Processing… | 端到端 CNN / Transf… | [DOI:10.1109/lsp.2021.3134943](https://doi.org/10.1109/lsp.2021.3134943) |
| [94] | Single Image Defogging M… | Single Image Defogging Method Based on Image Patch Decomposition and Multi-Exposure Image… | 2021 | Frontiers in Neurorobo… | Retinex 分解与光照估计 | [DOI:10.3389/fnbot.2021.700483](https://doi.org/10.3389/fnbot.2021.700483) |
| [95] | A Switched View of Retin… | A Switched View of Retinex: Deep Self-Regularized Low-Light Image Enhancement | 2021 | Neurocomputing 454 (20… | Retinex 分解与光照估计 | [arXiv:2101.00603](https://arxiv.org/abs/2101.00603) |
| [96] | Attention based Broadly… | Attention based Broadly Self-guided Network for Low light Image Enhancement | 2021 | arXiv | 端到端 CNN / Transf… | [arXiv:2112.06226](https://arxiv.org/abs/2112.06226) |
| [97] | Decoupled Low-light Imag… | Decoupled Low-light Image Enhancement | 2021 | arXiv | 其他 / 综合方法 | [arXiv:2111.14458](https://arxiv.org/abs/2111.14458) |
| [98] | NLHD | NLHD: A Pixel-Level Non-Local Retinex Model for Low-Light Image Enhancement | 2021 | arXiv | Retinex 分解与光照估计 | [arXiv:2106.06971](https://arxiv.org/abs/2106.06971) |
| [99] | ReLLIE | ReLLIE: Deep Reinforcement Learning for Customized Low-Light Image Enhancement | 2021 | arXiv | 轻量化与边缘部署 | [arXiv:2107.05830](https://arxiv.org/abs/2107.05830) |
| [100] | Self-supervised Low Ligh… | Self-supervised Low Light Image Enhancement and Denoising | 2021 | arXiv | 无监督 / 零参考 | [arXiv:2103.00832](https://arxiv.org/abs/2103.00832) |
| [101] | Unsupervised Low-Light I… | Unsupervised Low-Light Image Enhancement via Histogram Equalization Prior | 2021 | arXiv | 无监督 / 零参考 | [arXiv:2112.01766](https://arxiv.org/abs/2112.01766) |
| [103] | Low-Light Image Enhancem… | Low-Light Image Enhancement With Semi-Decoupled Decomposition | 2020 | IEEE Transactions on M… | Retinex 分解与光照估计 | [DOI:10.1109/tmm.2020.2969790](https://doi.org/10.1109/tmm.2020.2969790) |
| [104] | Lightening Network for L… | Lightening Network for Low-Light Image Enhancement | 2020 | IEEE Transactions on I… | 端到端 CNN / Transf… | [DOI:10.1109/tip.2020.3008396](https://doi.org/10.1109/tip.2020.3008396) |
| [106] | DALE | DALE : Dark Region-Aware Low-light Image Enhancement | 2020 | arXiv | 轻量化与边缘部署 | [arXiv:2008.12493](https://arxiv.org/abs/2008.12493) |
| [107] | Deep Bilateral Retinex f… | Deep Bilateral Retinex for Low-Light Image Enhancement | 2020 | arXiv | Retinex 分解与光照估计 | [arXiv:2007.02018](https://arxiv.org/abs/2007.02018) |
| [108] | Fast Retinex Image Enhan… | Fast Retinex Image Enhancement Using CUDA | 2020 | Institutional Reposito… | Retinex 分解与光照估计 | [链接](https://openalex.org/W7207998515) |
| [109] | Retinex-inspired Unrolli… | Retinex-inspired Unrolling with Cooperative Prior Architecture Search for Low-light Image… | 2020 | arXiv | Retinex 分解与光照估计 | [arXiv:2012.05609](https://arxiv.org/abs/2012.05609) |
| [110] | Robust Nonparametric Dis… | Robust Nonparametric Distribution Transfer with Exposure Correction for Image Neural Style… | 2020 | Sensors | 端到端 CNN / Transf… | [DOI:10.3390/s20185232](https://doi.org/10.3390/s20185232) |
| [111] | SID-NISM | SID-NISM: A Self-supervised Low-light Image Enhancement Framework | 2020 | arXiv | 无监督 / 零参考 | [arXiv:2012.08707](https://arxiv.org/abs/2012.08707) |
| [112] | Unsupervised Low-light I… | Unsupervised Low-light Image Enhancement with Decoupled Networks | 2020 | arXiv | 无监督 / 零参考 | [arXiv:2005.02818](https://arxiv.org/abs/2005.02818) |
| [113] | Low-Light Image Enhancem… | Low-Light Image Enhancement via a Deep Hybrid Network | 2019 | IEEE Transactions on I… | 端到端 CNN / Transf… | [DOI:10.1109/tip.2019.2910412](https://doi.org/10.1109/tip.2019.2910412) |
| [114] | Color-wise Attention Net… | Color-wise Attention Network for Low-light Image Enhancement | 2019 | arXiv | 端到端 CNN / Transf… | [arXiv:1911.08681](https://arxiv.org/abs/1911.08681) |
| [115] | Dual Illumination Estima… | Dual Illumination Estimation for Robust Exposure Correction | 2019 | arXiv | Retinex 分解与光照估计 | [arXiv:1910.13688](https://arxiv.org/abs/1910.13688) |
| [116] | Low-light Image Enhancem… | Low-light Image Enhancement Algorithm Based on Retinex and Generative Adversarial Network | 2019 | arXiv | 端到端 CNN / Transf… | [arXiv:1906.06027](https://arxiv.org/abs/1906.06027) |
| [117] | Progressive Retinex | Progressive Retinex: Mutually Reinforced Illumination-Noise Perception Network for Low Lig… | 2019 | arXiv | Retinex 分解与光照估计 | [arXiv:1911.11323](https://arxiv.org/abs/1911.11323) |
| [118] | Structure-Revealing Low-… | Structure-Revealing Low-Light Image Enhancement Via Robust Retinex Model | 2018 | IEEE Transactions on I… | Retinex 分解与光照估计 | [DOI:10.1109/tip.2018.2810539](https://doi.org/10.1109/tip.2018.2810539) |
| [119] | Dual Autoencoder Network… | Dual Autoencoder Network for Retinex-Based Low-Light Image Enhancement | 2018 | IEEE Access | Retinex 分解与光照估计 | [DOI:10.1109/access.2018.2812809](https://doi.org/10.1109/access.2018.2812809) |
| [120] | Deep Retinex Decompositi… | Deep Retinex Decomposition for Low-Light Enhancement | 2018 | arXiv | Retinex 分解与光照估计 | [arXiv:1808.04560](https://arxiv.org/abs/1808.04560) |
| [121] | Gradient-Based Low-Light… | Gradient-Based Low-Light Image Enhancement | 2018 | arXiv | 轻量化与边缘部署 | [arXiv:1809.09297](https://arxiv.org/abs/1809.09297) |
| [122] | Low-light image enhancem… | Low-light image enhancement using variational optimization-based retinex model | 2017 | IEEE Transactions on C… | Retinex 分解与光照估计 | [DOI:10.1109/tce.2017.014847](https://doi.org/10.1109/tce.2017.014847) |
| [123] | BrightVAE | BrightVAE: luminosity enhancement in underexposed endoscopic images | 2026 | International Journal… | 其他 / 综合方法 | [DOI:10.1007/s11548-026-03573-8](https://doi.org/10.1007/s11548-026-03573-8) |
| [124] | DDPMformer | DDPMformer: A diffusion-transformer framework with auto-encoder constraint for low-light i… | 2026 | Journal of Visual Comm… | 端到端 CNN / Transf… | [DOI:10.1016/j.jvcir.2026.104853](https://doi.org/10.1016/j.jvcir.2026.104853) |
| [125] | RLDT-Net | RLDT-Net: A Retinex-guided latent diffusion and transformer framework for low-light image… | 2026 | Journal of Visual Comm… | 端到端 CNN / Transf… | [DOI:10.1016/j.jvcir.2026.104831](https://doi.org/10.1016/j.jvcir.2026.104831) |
| [126] | Low-light image enhancem… | Low-light image enhancement technology based on vision transformer | 2026 | Pattern Analysis and A… | 端到端 CNN / Transf… | [DOI:10.1007/s10044-026-01756-2](https://doi.org/10.1007/s10044-026-01756-2) |
| [127] | Low-light image enhancem… | Low-light image enhancement via deep curve estimation with feature refinement | 2026 | Optik | 其他 / 综合方法 | [DOI:10.1016/j.ijleo.2026.172729](https://doi.org/10.1016/j.ijleo.2026.172729) |
| [129] | Transferable diffusion t… | Transferable diffusion transformer for low-light image enhancement | 2026 | Multimedia Systems | 端到端 CNN / Transf… | [DOI:10.1007/s00530-026-02330-w](https://doi.org/10.1007/s00530-026-02330-w) |
| [130] | DI-Retinex | DI-Retinex: Digital-Imaging Retinex Model for Low-Light Image Enhancement | 2025 | International Journal… | Retinex 分解与光照估计 | [DOI:10.1007/s11263-025-02542-z](https://doi.org/10.1007/s11263-025-02542-z) |
| [131] | DLIENet | DLIENet: A lightweight low-light image enhancement network via knowledge distillation | 2025 | Pattern Recognition | 轻量化与边缘部署 | [DOI:10.1016/j.patcog.2025.111777](https://doi.org/10.1016/j.patcog.2025.111777) |
| [132] | TransDiff | TransDiff: Transformer-based diffusion model for low-light image enhancement | 2025 | Neurocomputing | 端到端 CNN / Transf… | [DOI:10.1016/j.neucom.2025.131174](https://doi.org/10.1016/j.neucom.2025.131174) |
| [133] | RGB-Net | RGB-Net: transformer-based lightweight low-light image enhancement network via RGB channel… | 2025 | Multimedia Systems | 端到端 CNN / Transf… | [DOI:10.1007/s00530-025-01750-4](https://doi.org/10.1007/s00530-025-01750-4) |
| [134] | Training-free prior guid… | Training-free prior guided diffusion model for zero-reference low-light image enhancement | 2024 | Neurocomputing | 无监督 / 零参考 | [DOI:10.1016/j.neucom.2024.128974](https://doi.org/10.1016/j.neucom.2024.128974) |
| [135] | Understanding and improv… | Understanding and improving zero-reference deep curve estimation for low-light image enhan… | 2024 | Applied Intelligence | 无监督 / 零参考 | [DOI:10.1007/s10489-024-05534-7](https://doi.org/10.1007/s10489-024-05534-7) |
| [136] | Adaptive lightweight Tra… | Adaptive lightweight Transformer network for low-light image enhancement | 2024 | Signal, Image and Vide… | 端到端 CNN / Transf… | [DOI:10.1007/s11760-024-03239-5](https://doi.org/10.1007/s11760-024-03239-5) |
| [137] | LACN | LACN: A lightweight attention-guided ConvNeXt network for low-light image enhancement | 2022 | Engineering Applicatio… | 端到端 CNN / Transf… | [DOI:10.1016/j.engappai.2022.105632](https://doi.org/10.1016/j.engappai.2022.105632) |
| [138] | Brain-like retinex | Brain-like retinex: A biologically plausible retinex algorithm for low light image enhance… | 2022 | Pattern Recognition | Retinex 分解与光照估计 | [DOI:10.1016/j.patcog.2022.109195](https://doi.org/10.1016/j.patcog.2022.109195) |
| [139] | Benchmarking Low-Light I… | Benchmarking Low-Light Image Enhancement and Beyond | 2021 | International Journal… | 其他 / 综合方法 | [DOI:10.1007/s11263-020-01418-8](https://doi.org/10.1007/s11263-020-01418-8) |
| [140] | Low-light image enhancem… | Low-light image enhancement based on multi-illumination estimation | 2021 | Applied Intelligence | Retinex 分解与光照估计 | [DOI:10.1007/s10489-020-02119-y](https://doi.org/10.1007/s10489-020-02119-y) |

---

**声明**：本综述由 Agent 自动检索公开文献元数据并抽取摘要原文生成，文献信息以 arXiv/OpenAlex 返回为准；分类、空白判断与查新结论为规则化自动分析结果，正式引用前请核对原文。
