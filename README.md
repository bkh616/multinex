# 论文复现与改进：Multinex（CVPR 2026）

> 《人工智能开源软件开发与管理》课程作业 · 基于 [albrateanu/multinex](https://github.com/albrateanu/multinex) fork
> 论文：Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex（CVPR 2026，arXiv:2604.10359）

## 提交物导航

| 内容 | 位置 | 对应考核 |
|---|---|---|
| 课程报告（论文总结、流程图、公式-代码对照表、安装运行、结果截图、代码注释） | [report.md](report.md) | 第 3 条（60 分） |
| 查新 Agent 代码与说明 | [agent/](agent/)（含 README、config、tests、Dockerfile） | 第 2 条（30 分） |
| Agent 生成的相关进展综述 | [agent产生的相关进展综述_精简版.md](agent产生的相关进展综述_精简版.md) | 第 2 条 |
| 论文方法流程图 | [figures/method_flowchart.png](figures/method_flowchart.png) | 第 3 条 |
| 复现结果对比图 | [figures/compare_multinex_lolv1.png](figures/compare_multinex_lolv1.png) | 第 3 条 |
| 公式对应代码的中文注释 | `basicsr/models/archs/Multinex_arch.py`、`basicsr/models/losses/losses.py` | 第 3 条 |

## 复现结果（LOLv1 测试集，15 张）

| 模型 | 参数量 | PSNR | SSIM | LPIPS |
|---|---|---|---|---|
| Multinex | 45K | 23.19 | 0.8427 | 0.1248 |
| Multinex-Nano | 0.7K | 19.42 | 0.7422 | 0.2764 |

![LOLv1 对比图：输入 / Nano / Multinex / 真值](figures/compare_multinex_lolv1.png)

## 改进部分（查新 Agent）

见 [agent/README.md](agent/README.md) 与 [agent产生的相关进展综述_精简版.md](agent产生的相关进展综述_精简版.md)：仿照 HW2 的 Agent 自动检索 140 篇相关文献、分类综述、统计研究空白，并对 4 个候选创新点做查新。

---

## 1. Create Environment

> **本机复现补充（Windows 11 + RTX 5060 Laptop 8GB）**：实际复现时复用了已有的 conda 环境 `pytorch`（Python 3.10，torch 2.12.1+cu132，无需重新安装 PyTorch）；依赖按 1.3 安装；BasicSR 用 `BASICSR_EXT=False pip install -e . --no-build-isolation --config-settings editable_mode=compat` 安装（跳过 CUDA 扩展编译，避免可编辑安装路径映射为空）；LOLv1 数据集因 Google Drive 不可用改从 HuggingFace 镜像 `okita-souji/LOLv1` 下载；Windows 下训练需将 yaml 中 `num_worker_per_gpu` 改为 0。完整步骤与报错解决记录见 [report.md](report.md) 第 6 节。

We use a PyTorch 2 environment.

### 1.1 Create the environment

```bash
conda create -n multinex python=3.9 -y
conda activate multinex
```

### 1.2 Install PyTorch 2

Example for CUDA 11.8:

```bash
# With Pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# With Conda
conda install pytorch torchvision torchaudio pytorch-cuda=11.8 -c pytorch -c nvidia
```

Change this to accommodate your CUDA version requirements.

### 1.3 Install dependencies

```bash
pip install matplotlib scikit-learn scikit-image opencv-python yacs joblib natsort h5py tqdm tensorboard
pip install einops gdown addict future lmdb numpy pyyaml requests scipy yapf lpips thop timm pytorch_msssim
```

### 1.4 Install BasicSR

```bash
pip install -e .
```

**Please Note:** `python setup.py develop` has been deprecated. As a result, the above installation is recommended. With this in mind, using `basicsr` must be done as `python -m basicsr.<filename>` rather than `python basicsr/<filename>.py`.

&nbsp;

## 2. Prepare Dataset

Download the LOLv1 and LOLv2 datasets:

LOLv1 - [Google Drive](https://drive.google.com/file/d/1vhJg75hIpYvsmryyaxdygAWeHuiY_HWu/view?usp=sharing)

LOLv2 - [Google Drive](https://drive.google.com/file/d/1OMfP6Ks2QKJcru1wS2eP629PgvKqF2Tw/view?usp=sharing)

Organize the datasets as follows:

<details close>
<summary><b>Dataset structure</b></summary>

```text
data/
├── LOLv1/
│   ├── Train/
│   │   ├── input/
│   │   └── target/
│   └── Test/
│       ├── input/
│       └── target/
└── LOLv2/
    ├── Real_captured/
    │   ├── Train/
    │   │   ├── Low/
    │   │   └── Normal/
    │   └── Test/
    │       ├── Low/
    │       └── Normal/
    └── Synthetic/
        ├── Train/
        │   ├── Low/
        │   └── Normal/
        └── Test/
            ├── Low/
            └── Normal/
```

</details>

&nbsp;

## 3. Testing

Model weights are available under `pretrained_weights/`, and are contained within the repository due to their small file sizes (280 KB for Multinex, 20 KB for Multinex-Nano). These weights are Model Materials covered by the non-commercial license notice in [`pretrained_weights/README.md`](pretrained_weights/README.md) and [`MODEL_CARD.md`](MODEL_CARD.md).

**Note:** No-reference checkpoints correspond to results reported in the updated ArXiv version, for models indicated with `_dagger` ($^\dagger$)

### Multinex

```bash
# LOL-v1
python Enhancement/test.py --opt Options/Multinex_LOL-v1.yaml --weights pretrained_weights/Multinex_LOL-v1.pth --dataset LOL-v1

# LOL-v2-real
python Enhancement/test.py --opt Options/Multinex_LOL-v2-real.yaml --weights pretrained_weights/Multinex_LOL-v2-real.pth --dataset LOL-v2-real

# LOL-v2-synthetic
python Enhancement/test.py --opt Options/Multinex_LOL-v2-synthetic.yaml --weights pretrained_weights/Multinex_LOL-v2-synthetic.pth --dataset LOL-v2-synthetic

# No-reference Datasets
python Enhancement/test_noref.py --opt Options/Multinex_LOL-v2-synthetic.yaml --weights pretrained_weights/Multinex_dagger_NoRef.pth --input_dirs data/DICM data/MEF data/NPE data/LIME --result_dir results/Multinex_NoRef
```

### Multinex-Nano

```bash
# LOL-v1
python Enhancement/test.py --opt Options/Multinex-Nano_LOL-v1.yaml --weights pretrained_weights/Multinex-Nano_LOL-v1.pth --dataset LOL-v1

# LOL-v2-real
python Enhancement/test.py --opt Options/Multinex-Nano_LOL-v2-real.yaml --weights pretrained_weights/Multinex-Nano_LOL-v2-real.pth --dataset LOL-v2-real

# LOL-v2-synthetic
python Enhancement/test.py --opt Options/Multinex-Nano_LOL-v2-synthetic.yaml --weights pretrained_weights/Multinex-Nano_LOL-v2-synthetic.pth --dataset LOL-v2-synthetic

# No-reference Datasets
python Enhancement/test_noref.py --opt Options/Multinex-Nano_LOL-v2-synthetic.yaml --weights pretrained_weights/Multinex-Nano_dagger_NoRef.pth --input_dirs data/DICM data/MEF data/NPE data/LIME --result_dir results/Multinex-Nano_NoRef
```

- #### Self-ensemble testing strategy

For stronger results, add `--self_ensemble` argument.

```bash
python Enhancement/test.py --opt Options/Multinex_LOL-v1.yaml --weights pretrained_weights/Multinex_LOLv1.pth --dataset LOL_v1 --self_ensemble
```

&nbsp;

## 4. Training

Training is launched through the BasicSR entrypoint.

```bash
# Multinex on LOL-v1
python -m basicsr.train --opt Options/Multinex_LOL-v1.yaml

# Multinex on LOL-v2-real
python -m basicsr.train --opt Options/Multinex_LOL-v2-real.yaml

# Multinex on LOL-v2-synthetic
python -m basicsr.train --opt Options/Multinex_LOL-v2-synthetic.yaml

# Multinex-Nano on LOL-v1
python -m basicsr.train --opt Options/Multinex-Nano_LOL-v1.yaml

# Multinex-Nano on LOL-v2-real
python -m basicsr.train --opt Options/Multinex-Nano_LOL-v2-real.yaml

# Multinex-Nano on LOL-v2-synthetic
python -m basicsr.train --opt Options/Multinex-Nano_LOL-v2-synthetic.yaml
```

**Note:** For best results, use  `val.val_freq: 5` in the yaml configs under `Options/` directory. This is especially useful for LOL-v1, where the size of the test set is small, and performance can vary significantly.

&nbsp;

## 5. Citation

Cite our work if Multinex is useful to your research.

```
@inproceedings{multinex2026,
  title     = {Multinex: Lightweight Low-light Image Enhancement via Multi-prior Retinex},
  author    = {Alexandru Brateanu and Tingting Mu and Codruta O. Ancuti and Cosmin Ancuti},
  booktitle = {Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)},
  year      = {2026}
}
```

## License

Copyright (c) 2026 Alexandru Brateanu. Multinex is source-available for non-commercial research and educational use under the [PolyForm Noncommercial License 1.0.0](LICENSE). It is not open-source software in the OSI sense, and commercial use is not permitted without a separate written license.

The public non-commercial license applies to original Multinex source code, model definitions, documentation, pretrained weights, checkpoints, configuration files, and related model materials authored by Alexandru Brateanu, unless otherwise stated. Third-party components remain under their original licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

For clarity, "Model Materials" include model weights, checkpoints, adapters, LoRAs, tokenizer files, configuration files, architecture code, training and inference code, documentation, and any modified, merged, quantized, distilled, or fine-tuned versions. See [MODEL_CARD.md](MODEL_CARD.md) for the model-specific license notice.

You may use, modify, and share Multinex only for permitted non-commercial purposes, such as:

- academic research
- personal study
- non-commercial experimentation
- reproducibility and benchmarking for non-commercial research
- teaching and educational use

Commercial use includes, but is not limited to:

- use by or for a for-profit company
- integration into a commercial product or service
- internal company research, prototyping, evaluation, or benchmarking
- paid consulting or client work
- SaaS/API deployment
- use in a startup, product pipeline, or revenue-generating system
- training, fine-tuning, or deploying models for commercial advantage
- use of Model Materials in or to support any customer deliverable, commercial R&D, hosted API, internal business process, or revenue-generating workflow

Commercial access is available only through collaboration, partnership, or a separate written commercial license. Commercial evaluation or production use requires a separate written agreement. See [COMMERCIAL_USE.md](COMMERCIAL_USE.md) for commercial collaboration options.

For commercial collaboration, contact:

Alexandru Brateanu<br>
Email: albrateanu@gmail.com

This repository is provided as research software. No warranty is provided. See [LICENSE](LICENSE) for the full license terms and [RELEASE_NOTES.md](RELEASE_NOTES.md) for the license-clarification release note.
