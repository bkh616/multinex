# Multinex 查新 Agent

> 课程考核第 2 条（30 分）对应产物：仿照李宏毅 2026 春 HW2 的 Agent 设计，自动检索所选项目（Multinex，CVPR 2026）所在研究领域的相关工作，辅助寻找创新点并做查新证明。最终产物是仓库根目录的 `agent产生的相关进展综述.md`。

## 1. 它做什么

给定输入论文（Multinex）与其自述局限性，Agent 自动执行：

```
Plan（8 组检索式） → Search（arXiv / OpenAlex API） → 去重 & 相关性筛选
→ Summarize（摘要四元组抽取：问题/方法/结果/局限） → Classify（5 类主题）
→ Compare（对比表） → Gap（方向覆盖度统计 + limitation 对照）
→ Propose & Verify（4 个候选创新点 → 关键词反查 arXiv → 撞车风险评估 → 三性初评）
→ Write（生成 Markdown 综述 + JSON 证据）
```

与 HW2 骨架的对应关系：

| HW2（AIDE）元素 | 本 Agent 中的实现 |
|---|---|
| Plan | `search.run_search` 按 `config.yaml` 的 8 组检索式规划检索 |
| Code / Execute operator | `search.search_arxiv` / `search.search_openalex` 调公开 API，失败重试 |
| Evaluator | `summarize` 抽取 + `analyze.gap_stats` 覆盖度统计 + `analyze.check_candidate` 撞车判定 |
| Feedback | 检索失败自动退避重试；候选查新命中相似度高时标记 high risk |
| Solution tree | 4 个候选创新点及各自查新结果（`outputs/novelty_check.json`），撞车风险高的候选被标记为 high risk |

## 2. 文件结构

```
agent/
├── agent.py          # 主入口：编排 + 日志 + 输出
├── config.yaml       # 输入论文、检索式、筛选规则、候选创新点
├── search.py         # arXiv / OpenAlex / Semantic Scholar 检索、去重、筛选
├── summarize.py      # 摘要分句、四元组抽取、规则分类、参数量抽取
├── analyze.py        # Gap 覆盖度统计、候选查新、三性初评
├── writer.py         # Markdown 综述写稿
├── tests/test_core.py
├── outputs/          # 运行产物（JSON 证据 + 日志）
├── Dockerfile
└── README.md
```

生成物（默认）：

- `../agent产生的相关进展综述.md`（仓库根目录，最终交付）
- `outputs/retrieval_raw.json`（检索式与命中数）
- `outputs/papers.json`（保留的文献及摘要抽取/分类结果）
- `outputs/novelty_check.json`（候选创新点查新证据）
- `outputs/run.log`（运行日志）

## 3. 运行

环境：Python 3.10+，依赖 `requests`、`pyyaml`（`pytorch` 环境中已装）。

```bash
cd multinex
python agent/agent.py --config agent/config.yaml
```

常用参数：

```bash
python agent/agent.py --config agent/config.yaml --no-novelty   # 只跑检索+综述，跳过查新（调试）
```

> 说明：arXiv 匿名接口建议请求间隔 ≥ 3 秒，`config.yaml` 中 `request_delay: 3.0` 已设置；OpenAlex 匿名请求有每日额度，额度不足时自动跳过、不影响主流程。Semantic Scholar 匿名接口常返回 429，默认关闭（`sources.semantic_scholar: false`）。

## 4. 测试

```bash
python -m unittest discover -s agent/tests -v
```

## 5. 设计取舍

- **不使用大模型 API**：摘要四元组全部从论文摘要原文抽取（不改写），分类用可解释的关键词规则，保证文献内容真实可溯源、运行不依赖任何 key。
- **查新措辞谨慎**：结论只表述为"在本次检索范围内未发现高度相似工作"，并给出检索式、命中数、关键词覆盖度；正式申报专利仍需专业专利检索。
- **可扩展**：`config.yaml` 可改输入论文、检索式、候选创新点；要接 LLM 生成式摘要，只需替换 `summarize.summarize_abstract`。

## 6. Docker（可选）

```bash
cd multinex
docker build -f agent/Dockerfile -t multinex-agent .
docker run --rm -v "$PWD":/workspace -w /workspace multinex-agent \
    python agent/agent.py --config agent/config.yaml
```
