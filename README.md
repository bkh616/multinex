# 课程作业：Multinex 复现与查新 Agent

> 《人工智能开源软件开发与管理》课程作业。本仓库 fork 自 [albrateanu/multinex](https://github.com/albrateanu/multinex)（CVPR 2026，arXiv:2604.10359），原项目 README 见 [README_upstream.md](README_upstream.md)。

## 提交物导航

| 内容 | 位置 | 对应考核 |
|---|---|---|
| 课程报告（论文总结、流程图、公式-代码对照表、安装运行、结果截图、代码注释） | [report.md](report.md)（下方为全文） | 第 3 条（60 分） |
| 查新 Agent 代码与说明 | [agent/](agent/)（含 README、config、tests、Dockerfile） | 第 2 条（30 分） |
| Agent 生成的相关进展综述 | [agent产生的相关进展综述.md](agent产生的相关进展综述.md)（[精简版](agent产生的相关进展综述_精简版.md)） | 第 2 条 |
| 论文方法流程图 | [figures/method_flowchart.png](figures/method_flowchart.png) | 第 3 条 |
| 复现结果对比图 | [figures/compare_multinex_lolv1.png](figures/compare_multinex_lolv1.png) | 第 3 条 |
| 公式对应代码的中文注释 | `basicsr/models/archs/Multinex_arch.py`、`basicsr/models/losses/losses.py` | 第 3 条 |

## 快速复现

```bash
# 环境：conda 环境 pytorch（Python 3.10，torch 2.12.1+cu132）
python Enhancement/test.py --opt Options/Multinex_LOL-v1.yaml \
    --weights pretrained_weights/Multinex_LOL-v1.pth --dataset LOL-v1

# 重新生成《相关进展综述》（需 arXiv/OpenAlex 网络；大模型 key 可选）
python agent/agent.py --config agent/config.yaml
```

> 数据集 LOLv1（约 335MB）未上传，准备方式见 report.md 第 6.3 节；`agent/.env` 中的 API key 不入库。

---

# 课程报告：Multinex — Lightweight Low-light Image Enhancement via Multi-prior Retinex

- **论文**：Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex（CVPR 2026，arXiv:2604.10359v3）
- **原仓库**：https://github.com/albrateanu/multinex （fork 后本仓库）
- **对应考核项**：课程报告第 4–8 项

---

## 4. 论文总结

### 4.1 别人的研究遇到了什么困难（问题）

现有低光照图像增强（LLIE）方法面临三个相互关联的困难：

1. **模型太大，无法边缘部署**。SOTA 方法依赖大模型和多阶段训练：Transformer 类方法参数量动辄上百万（RetinexFormer 1.53M、CIDNet 1.88M），扩散模型更是数千万参数、几十到上百 GFLOPS，难以运行在监控、手机、无人机等实时、资源受限的边缘设备上。
2. **依赖单一色彩空间，亮度与颜色耦合**。主流方法各自只采用一种颜色表示（RGB / YCbCr / HSV / HVI），而每种都有缺陷：RGB 中亮度与颜色混在一起，HSV 在色相边界会发生跳变，学习得到的颜色空间又依赖数据、训练不稳定，最终表现为曝光失衡和色彩伪影。
3. **极限压缩下性能明显下降**。一旦把模型强行压到极小参数量，增强质量显著下滑，很难同时兼顾"小"和"好"。

### 4.2 解决这个问题（创新点）

- **核心思路：把 Retinex 从"重建输出"改为"结构先验"**。不再让网络预测光照 L 和反射率 R 再相乘还原整图，而是只预测一个修正量，提出加性残差公式 **Î = I + ΔL ⊙ ΔR**（论文称 *enhancement delta*，Eq.1）：原图 I 保持不变，网络只学习亮度修正 ΔL 和颜色修正 ΔR。任务从"重画整张图"变成"画改动量"，小网络即可胜任。
- **多先验栈实现亮度-颜色解耦**。针对"单一色彩空间"问题，用解析公式直接构造两组先验图，不靠网络学习：**光照引导栈 S_L 共 4 张**（Rec.709、max(R,G,B)、lightness、L2 范数）与 **色度引导栈 S_R 共 5 张**（Cb、Cr、归一化色度 r/g、HSV 饱和度 S）。亮度和颜色线索从输入端就被分开处理。
- **双分支轻量融合网络**。亮度栈送入亮度分支 f_L，色度栈送入色度分支 f_R；每个分支依次为 `Conv1×1 → FB×T → ×CWA 注意力掩码 → FB×T → Conv1×1`，分别输出 1 通道的 ΔL 和 3 通道的 ΔR，相乘后加回输入。
- **极致参数效率**。配合按 45K 参数预算自动裁剪网络宽度的机制（`_fit_param_budget`），得到 45K 参数的 Multinex 与 0.7K 参数的 Multinex-Nano，在 7 个数据集、5 个指标上超过同类轻量 SOTA，并接近大模型。

### 4.3 论文方法流程图（创新点标记在对应位置）

![Multinex 方法流程图](figures/method_flowchart.png)

流程图按论文 Fig.2 重绘，从左到右为：

`低光输入 I → 多先验构造（S_L / S_R）→ 双分支融合 f_L / f_R → ΔL ⊙ ΔR → 加回 I → 增强结果 Î`

图中红色星标标出了三个创新点在流程中的位置：

- **★ 创新点① 解析多先验栈**：位于输入端"多先验构造"框内，负责亮度/色度解耦；
- **★ 创新点② 双分支轻量融合（FB + CWA）**：位于中间两个融合分支 f_L、f_R；
- **★ 创新点③ 加性残差 Î = I + ΔL ⊙ ΔR**：位于输出端的残差直连支路（紫色箭头）与相加节点 ⊕。

### 4.4 原文 Contributions（保留原文）

> Our main contributions are summarized as follows:
>
> - Identify luminance-color decoupling as a bottleneck in LLIE, and introduce analytic representation priors illumination and reflectance guidance stacks to separate brightness and chromatic cues and enable decoupled learning.
> - Propose Retinex-guided residual formulation, termed enhancement delta, emphasizing enhancement over reconstruction and yielding more effective correction structure.
> - Design a dual-branch lightweight fusion network to refine the guidance stacks, achieving extreme parameter efficiency, e.g., 92% median parameter reduction and 89% median FLOP reduction.
> - Empirically demonstrate that Multinex consistently outperforms SOTA on 5 metrics and 7 benchmark datasets under extreme model compression.

中文对照：① 指出亮度-颜色解耦是 LLIE 的瓶颈，引入解析的光照/反射引导栈分离亮度与色度线索，实现解耦学习；② 提出 Retinex 引导的残差形式 enhancement delta，强调"增强"而非"重建"；③ 设计双分支轻量融合网络细化引导栈，实现中位参数降 92%、中位 FLOP 降 89%；④ 实证在极限压缩下于 5 个指标、7 个基准数据集上持续优于 SOTA。

---

## 5. 论文公式与程序代码文件名、行号对照表

主文件：`basicsr/models/archs/Multinex_arch.py`（569 行）；损失函数：`basicsr/models/losses/losses.py`（182 行）；配置：`Options/Multinex_LOL-v1.yaml`。

> 说明：行号以本仓库当前提交为准，并已在第 8 节加注释时保持不变（采用行尾注释）。

| 论文公式 | 内容 / 含义 | 代码文件 | 类 / 函数 | 行号 |
|---|---|---|---|---|
| Eq.(1) | Retinex 融合 `ΔI = ΔL ⊙ ΔR` | `basicsr/models/archs/Multinex_arch.py` | `Multinex.forward` | L561 |
| Eq.(1)(3) | 加性残差 `Î = I + ΔI`（加回输入 I） | 同上 | `Multinex.forward` | L563–L564 |
| Eq.(2) | 亮度修正 `ΔL = head_luma(f_L)`、颜色修正 `ΔR = head_chroma(f_R)` | 同上 | `Multinex.forward` | L553–L554 |
| Eq.(4)–(8) | 光照引导栈 S_L（4 张解析亮度图） | 同上 | `IlluminationExtractor.forward` | L172–L193；rec709 L181，max L183，lightness L187，L2 范数 L191 |
| Eq.(9)–(14) | 色度引导栈 S_R（5 张解析色度图） | 同上 | `ChrominanceExtractor.forward` | L296–L330；Cb/Cr L309–L310，r/g L320–L321，HSV-S L328 |
| Eq.(15) | Fusion Block（MSEF）：LN → 深度卷积 → SE 注意力 → 相乘 → 残差 | 同上 | `MSEFBlock.forward`（L236 类定义） | L243–L248；`SEBlock` L208–L221；`DWSeparableConv` L129–L136 |
| Eq.(16) | CWA 注意力掩码 `σ(Conv1×1(DWConv(X)))` | 同上 | `Multinex.forward` / `_att_project_to_C` | 光照分支 L542–L543；色度分支 L548–L549；`_att_project_to_C` L457 |
| Eq.(17)(18) | 主融合流程 `Conv1×1 → FB^T → (CWA⊙) → FB^T → Conv1×1` | 同上 | `Multinex.forward` | stem L534–L535；pre_seq L537–L538；mask L542–L543 / L548–L549；mid_seq L544 / L550；heads L553–L554 |
| 混合损失（正文 Sec.3.4 / 补充 C.2） | `L = 1.0·MSE + 0.01·VGG19 感知 + 0.2·MS-SSIM` | `basicsr/models/losses/losses.py` | `HybridLoss` | 权重定义 L42；前向计算 L64–L81（MSE L68，感知 L74，MS-SSIM L78） |
| 参数预算裁剪（工程实现，非公式） | 按 `target_params: 45000` 自动收缩宽度得到 45K 模型 | `basicsr/models/archs/Multinex_arch.py` | `Multinex._fit_param_budget` | L475 |
| 损失配置 | `pixel_opt: HybridLoss (w_pixloss 1.0 / w_perc 0.01 / w_msssim 0.2)` | `Options/Multinex_LOL-v1.yaml` | `train.pixel_opt` | 见配置文件 |
| 残差开关 | `retinex_residual: true`（对应 Eq.(1)(3)） | `Options/Multinex_LOL-v1.yaml` | `network_g.retinex_residual` | 见配置文件 |

**配置项与论文设计的对应关系**：`illum_flags` 中开启 `rec709 / vmax / lightness / l2norm` 4 项、关闭 `mean / ycgco`；`chroma_flags` 中开启 `ycbcr_cbcr / chroma_rg / hsv_s`（生成 Cb、Cr、r、g、S 共 5 张图），关闭 `yuv_uv / opponent`——正好对应论文的 4 张亮度图 + 5 张色度图。`target_params: 45000` 对应轻量版 Multinex；`retinex_residual: true` 对应加性残差公式。

---

## 6. 安装说明、数据集准备、依赖说明、运行配置命令行

### 6.1 软硬件环境

| 项目 | 配置 |
|---|---|
| 操作系统 | Windows（Git Bash 操作） |
| GPU | NVIDIA GeForce RTX 5060 Laptop GPU，8GB 显存（Blackwell，compute capability 12.0） |
| conda 环境 | `pytorch`（Python 3.10.20） |
| PyTorch | `torch 2.12.1+cu132`、`torchvision 0.27.1+cu132`（CUDA 可用） |

### 6.2 依赖说明与安装命令

在已有 `pytorch` conda 环境中补装 Multinex 运行所需依赖：

```bash
conda activate pytorch
pip install scikit-learn scikit-image opencv-python yacs joblib natsort h5py tqdm \
    tensorboard einops gdown addict future lmdb pyyaml requests scipy yapf \
    lpips thop timm pytorch_msssim
```

以可编辑模式安装仓库自带的 `basicsr`（跳过 CUDA 扩展编译；使用 compat 模式保证任意目录可 import）：

```bash
cd multinex
BASICSR_EXT=False pip install -e . --no-build-isolation --config-settings editable_mode=compat
```

验证环境：

```bash
python -c "import torch, basicsr; from basicsr.models.archs.Multinex_arch import Multinex; \
print(torch.__version__, torch.cuda.is_available(), basicsr.__file__)"
# 输出：2.12.1+cu132 True <仓库路径>/basicsr/__init__.py
```

### 6.3 数据集准备（LOLv1）

- 数据集：LOLv1（LOw-Light dataset v1），训练集 485 对、测试集 15 对低光/正常光图像对。
- 来源：论文 README 给出的 Google Drive 链接在当前网络不可用（HTTP 502），改用 HuggingFace 镜像 `okita-souji/LOLv1`（`hf-mirror.com`）下载 `train.zip`、`test.zip` 并解压整理。
- 目录结构（与 `Options/Multinex_LOL-v1.yaml` 中 `dataroot_lq` / `dataroot_gt` 一致）：

```
multinex/data/LOLv1/
├── Train/input/    485 张低光训练图
├── Train/target/   485 张正常光训练图
├── Test/input/     15 张低光测试图
└── Test/target/    15 张正常光测试图
```

### 6.4 运行配置与命令行

**推理（Multinex 45K 与 Nano 0.7K）**：

```bash
cd multinex
python Enhancement/test.py --opt Options/Multinex_LOL-v1.yaml \
    --weights pretrained_weights/Multinex_LOL-v1.pth --dataset LOL-v1

python Enhancement/test.py --opt Options/Multinex-Nano_LOL-v1.yaml \
    --weights pretrained_weights/Multinex-Nano_LOL-v1.pth --dataset LOL-v1
```

**训练复现**：

```bash
python -m basicsr.train --opt Options/Multinex_LOL-v1.yaml
```

Windows 下训练建议修改 `Options/Multinex_LOL-v1.yaml`：`datasets.train.num_worker_per_gpu: 0`（避免多进程 DataLoader 问题）；全量 `total_iter: 150000` 在 RTX 5060 上约 0.9 秒/步、耗时数十小时，复现时可改为 `3000–5000`，并将 `val.val_freq` 改为 `5`。本次已用 `batch_size_per_gpu: 4`、`total_iter: 10`、`num_worker_per_gpu: 0` 完成训练入口冒烟测试（loss 正常下降、验证 PSNR 可计算、checkpoint 正常保存）。

### 6.5 环境搭建中遇到的问题与解决

| 问题 | 解决方式 |
|---|---|
| GitHub 克隆报 schannel 证书吊销检查错误 | `git -c http.sslBackend=openssl -c http.sslVerify=false clone --depth 1 https://github.com/albrateanu/multinex.git` |
| Google Drive 数据集链接 502 无法访问 | 改用 `hf-mirror.com` 上 `okita-souji/LOLv1` 的 `train.zip` / `test.zip` |
| `basicsr` 可编辑安装后在其他目录 `import` 失败（默认 editable 模式路径映射为空） | 加 `--config-settings editable_mode=compat` 重新安装 |
| Windows 下 DataLoader 多进程 worker 易出问题 | 训练配置中 `num_worker_per_gpu: 0` |
| `pip install -e .` 会尝试编译 CUDA 扩展 | 设置环境变量 `BASICSR_EXT=False` 跳过扩展编译 |

---

## 7. 测试 / 运行结果截图

### 7.1 推理指标（LOLv1 测试集，15 张）

| 模型 | 参数量 | PSNR (RGB) | SSIM (RGB) | LPIPS (Alex) | PSNR-Y | SSIM-Y |
|---|---|---|---|---|---|---|
| Multinex | 45K | **23.19** | **0.8427** | **0.1248** | 26.29 | 0.9206 |
| Multinex-Nano | 0.7K | 19.42 | 0.7422 | 0.2764 | — | — |

与论文 Table 1 报告的 LOLv1 结果（Multinex 23.19 / 0.843 / 0.129；Nano 19.42 / 0.742 / 0.276）一致，复现成功。

Multinex 终端完整输出（摘要）：`PSNR 23.1925`、`SSIM 0.8427`、`LPIPS (alex) 0.124777`、`PSNR_y 26.2895`、`SSIM_y 0.9206`、`PSNR_c 32.5258`、`SSIM_c 0.9165`。

### 7.2 可视化对比

![LOLv1 对比图：输入 / Nano / Multinex / 真值](figures/compare_multinex_lolv1.png)

四列从左到右依次为：低光输入、Multinex-Nano（0.7K）、Multinex（45K）、Ground Truth；三行为测试集中的 3 张代表性图像。

### 7.3 结果文件位置

- Multinex 输出图（15 张）：`results/LOL-v1/Multinex_LOL-v1/Multinex_LOL-v1/*.png`
- Nano 输出图（15 张）：`results/LOL-v1/Multinex-Nano_LOL-v1/Multinex-Nano_LOL-v1/*.png`
- 对比拼接图：`figures/compare_multinex_lolv1.png`（`results/compare/` 下另存一份，`results/` 被 `.gitignore` 忽略故复制到 `figures/`）

---

## 8. 论文公式对应的代码添加注释

### 8.1 注释原则

- 在公式对应的代码行添加**行尾中文注释**，统一带公式编号（如 `# [Eq.(16)] ...`），不改动任何逻辑、不增删行，保证第 5 节对照表的行号始终有效。
- 注释覆盖：加性残差公式、先验提取公式、MSEF 融合块、CWA 注意力掩码、双分支融合主流程、混合损失三项权重。

### 8.2 注释清单

**`basicsr/models/archs/Multinex_arch.py`（36 行，均为行尾注释）**

| 行号 | 代码要点 | 添加的注释 |
|---|---|---|
| L172 | `IlluminationExtractor.forward` | `[Eq.(4)-(8)] 解析亮度先验图：逐项由公式直接算出，不参与学习` |
| L179 / L181 / L183 / L187 / L189 / L191 | 均值 / Rec.709 / max / lightness / YCgCo / L2 范数 | 分别注明各亮度先验公式及"本配置未启用" |
| L193 | `torch.cat(maps, dim=1)` | 堆叠成 `(B, K_L, H, W)` 光照引导栈 S_L |
| L296 | `ChrominanceExtractor.forward` | `[Eq.(9)-(14)] 解析色度先验图（Cb/Cr、r/g、S）` |
| L309 / L310 | YCbCr 的 Cb、Cr | `YCbCr 的 Cb/Cr 分量` |
| L320 / L321 | `R/denom`、`G/denom` | `归一化色度 r = R/(R+G+B)` / `g = G/(R+G+B)` |
| L328 / L330 | HSV 饱和度、`torch.cat` | `HSV 饱和度 S = (max-min)/max` / 堆叠成色度引导栈 S_R |
| L243 / L247 / L248 | `MSEFBlock.forward` | `[Eq.(15)] MSEF 块：LN → 深度卷积 → SE 注意力 → 相乘 → 残差`、局部特征 × SE 注意力、残差连接 |
| L475 | `_fit_param_budget` | 按 `target_params=45000` 自动裁剪宽度，得到 45K 轻量版 |
| L526 / L529 | 调用两个先验提取器 | `S_L / S_R：解析先验栈` 及张量形状 |
| L534–L538 | stem 与 pre_seq | 先验栈 → C 通道特征；`FB×T：前置融合块序列` |
| L542–L543 | 光照分支 CWA 掩码与相乘 | `[Eq.(16)] CWA 注意力掩码 σ(Conv1x1(DWConv(S_L)))`、逐通道加权 |
| L548–L549 | 色度分支 CWA 掩码与相乘 | `[Eq.(16)] CWA 注意力掩码 σ(Conv1x1(DWConv(S_R)))`、逐通道加权 |
| L544 / L550 | mid_seq | `FB×T：后置融合块序列` |
| L553 / L554 | 两个 head | `[Eq.(2)] 预测亮度修正量 ΔL` / `预测颜色修正量 ΔR` |
| L561 | `out = C_hat * L_hat` | `[Eq.(1)] Retinex 融合：ΔI = ΔL ⊙ ΔR` |
| L563 / L564 | 残差开关与相加 | `[Eq.(3)] 加性残差开关` / `Î = I + ΔI：把修正量加回输入 I，而不是重建整图` |

**`basicsr/models/losses/losses.py`（6 行，均为行尾注释）**

| 行号 | 代码要点 | 添加的注释 |
|---|---|---|
| L42 | `HybridLoss.__init__` | 混合损失权重：像素 1.0 + 感知 0.01 + MS-SSIM 0.2 |
| L64 | `HybridLoss.forward` | `L = 1.0·MSE + 0.01·VGG19 感知 + 0.2·MS-SSIM` |
| L68 / L74 / L78 | MSE / VGG 感知 / MS-SSIM 三项 | 分别注明对应损失项 |
| L81 | `torch.mean(total_loss)` | 三项加权求和 |

### 8.3 验证

- `python -m py_compile` 两个文件均通过，行数不变（`Multinex_arch.py` 569 行、`losses.py` 182 行）。
- 加注释后重新运行 `Enhancement/test.py`，指标与加注释前完全一致（PSNR 23.1925 / SSIM 0.8427 / LPIPS 0.124777）。
- 修改已通过 git 提交（见仓库提交记录）。
