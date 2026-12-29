# -*- coding: utf-8 -*-
"""从 agent/outputs/ 的已有运行产物生成精简版综述（不重新联网、不调用大模型）。

用法（在 multinex 仓库根目录）：
    python agent/make_compact.py
输出：
    ../agent产生的相关进展综述_精简版.md
"""
import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from analyze import gap_stats  # noqa: E402
from writer import CATEGORY_ORDER, esc, link_for  # noqa: E402


def load_json(name):
    path = os.path.join(HERE, "outputs", name)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    with open(os.path.join(HERE, "config.yaml"), encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    papers = load_json("papers.json")
    llm = load_json("llm_outputs.json")
    novelty = load_json("novelty_check.json")
    raw = load_json("retrieval_raw.json")
    stats, query_log = raw.get("stats", {}), raw.get("query_log", [])
    gaps = gap_stats(papers)
    papers = sorted(papers, key=lambda p: p.get("ref") or 9999)
    n_total = len(papers)
    paper_cfg = cfg["paper"]

    L = []
    add = L.append

    add("# 低光照图像增强（LLIE）相关研究进展综述（精简版）\n")
    add(f"> 由 `agent/agent.py` 自动生成；完整版（140 篇逐篇抽取 + 全量参考文献）见 `agent产生的相关进展综述.md`。")
    add(f"> 输入论文：{paper_cfg['title']}（{paper_cfg.get('venue', '')}，arXiv:{paper_cfg.get('arxiv_id', '')}）")
    add(f"> 数据来源：arXiv / OpenAlex 公开 API；大模型后端：{cfg.get('llm', {}).get('model', '—')}（仅基于检索结果写作）\n")

    # ---------- 摘要 ----------
    add("## 摘要\n")
    add(f"围绕 {paper_cfg.get('short_title', 'Multinex')} 所在领域，Agent 用 {len(query_log)} 组检索式检索并筛选出 **{n_total} 篇**相关文献"
        f"（{stats.get('raw_total', 0)} 条原始命中 → 去重 {stats.get('deduped', 0)} → 相关 {stats.get('kept', n_total)}），"
        f"按 {len(CATEGORY_ORDER)} 个主题分类综述并完成 4 个候选创新点的首轮查新。\n")
    if llm.get("overview"):
        add(f"{esc(llm['overview'])}\n")

    # ---------- 1 方法 ----------
    add("## 1. 检索方法\n")
    add("| # | 检索目的 | arXiv 检索式 | 命中 |")
    add("|---|---|---|---|")
    for i, q in enumerate(query_log, 1):
        add(f"| {i} | {esc(q.get('name'))} | `{esc(q.get('arxiv_query'))}` | {q.get('hits', {}).get('arxiv', '—')} |")
    add("")
    cat_counts = {}
    for p in papers:
        cat_counts[p.get("category", "")] = cat_counts.get(p.get("category", ""), 0) + 1
    add("**类别分布**：" + "、".join(f"{k} {v} 篇" for k, v in sorted(cat_counts.items(), key=lambda kv: -kv[1])) + "。\n")
    add("**Agent 流程**：Plan（8 组检索式）→ Search（arXiv/OpenAlex）→ 去重/筛选 → Summarize（摘要抽取 + 规则分类）"
        "→ Compare（对比表）→ Gap（覆盖度统计）→ Propose & Verify（候选创新点反查）→ Write（LLM 生成中文综述 + 规则内容兜底）。\n")

    # ---------- 2 背景 ----------
    add("## 2. 领域背景与问题\n")
    add(esc(paper_cfg.get("background", "")) + "\n")
    add("**输入论文自述局限**：" + "；".join(paper_cfg.get("limitations", [])) + "。\n")

    # ---------- 3 分类综述 ----------
    add("## 3. 相关工作分类综述\n")
    used_refs = set()
    reps = {}
    for cat in CATEGORY_ORDER:
        cat_papers = [p for p in papers if p.get("category") == cat and p.get("abstract")]
        if not cat_papers:
            continue
        add(f"### {cat}（{cat_counts.get(cat, 0)} 篇）\n")
        if (llm.get("categories") or {}).get(cat):
            add(f"{esc(llm['categories'][cat])}\n")
        picked = cat_papers[:2]
        for p in picked:
            used_refs.add(p["ref"])
            s = p.get("summary") or {}
            add(f"- **[{p['ref']}] {esc(p.get('short_name'))}**（{p.get('year') or 'n.d.'}, {esc(p.get('venue'), 26)}）— {esc(p.get('title'), 110)} · {link_for(p)}")
            add(f"  - 方法：{esc(s.get('method'), 130)}")
        reps[cat] = picked
        add("")

    # ---------- 4 对比表 ----------
    add("## 4. 与 Multinex 的对比（代表性工作）\n")
    add("Multinex 特征：多先验解析栈 + 双分支轻量融合 + 加性 Retinex 残差（Î = I + ΔL ⊙ ΔR），45K 参数。\n")
    add("| 方法 | 年份 | 来源 | 类别 | 核心思路（摘要抽取） | 局限（摘要抽取） |")
    add("|---|---|---|---|---|---|")
    top = [p for p in papers if p.get("abstract")][:10]
    for p in top:
        used_refs.add(p["ref"])
        s = p.get("summary") or {}
        add(f"| [{p['ref']}] {esc(p.get('short_name'), 24)} | {p.get('year') or '—'} | {esc(p.get('venue'), 20)} | {esc(p.get('category'), 14)} | "
            f"{esc(s.get('method'), 80)} | {esc(s.get('limitation') or '摘要未明确说明', 55)} |")
    add("")

    # ---------- 5 Gap ----------
    add("## 5. 研究空白（Gap）\n")
    add("| 研究方向 | 涉及论文 | 占比 |")
    add("|---|---|---|")
    for g in gaps:
        add(f"| {g['label']} | {g['count']}/{n_total} | {g['ratio']}% |")
    add("")
    if llm.get("gap"):
        add(llm["gap"].strip() + "\n")

    # ---------- 6 候选 ----------
    add("## 6. 候选创新点与查新结论\n")
    risk_label = {"high": "撞车风险高（建议调整）", "medium": "需进一步区分", "low": "未发现高度相似工作"}
    for c in novelty:
        add(f"### {c['id']}：{c['title']} —— {risk_label.get(c.get('risk_level'), '')}\n")
        add(f"- **空白**：{c['gap']}")
        add(f"- **设想**：{esc(c['idea'], 150)}")
        add(f"- **查新**：`{c['arxiv_query']}`，命中 {c['hits']} 篇，最高关键词覆盖度 {c['max_score']:.2f}")
        if c.get("top_matches"):
            ms = "；".join(f"{esc(m['title'], 70)}（{m.get('year') or '—'}, 覆盖度 {m['score']:.2f}）" for m in c["top_matches"][:2])
            add(f"- **最相近工作**：{ms}")
        if (llm.get("candidates") or {}).get(c["id"]):
            add(f"- **LLM 分析**：{esc(llm['candidates'][c['id']])}")
        add("")

    # ---------- 7 结论 ----------
    add("## 7. 结论\n")
    add(f"- 检索筛选得到 {n_total} 篇相关文献，主流路线集中在 Retinex 分解、端到端 CNN/Transformer/扩散、无监督/零参考与轻量化。")
    add("- 覆盖度最低的方向：眩光/混合光源（0/140）、视频时序一致性（4/140）、多色彩空间（13/140）。")
    add("- 4 个候选创新点中，C2（加性-乘性混合残差 / 过曝-HDR）与 C4（眩光与混合光源先验掩码）通过首轮查新；C1、C3 撞车风险高、建议调整。")
    add("- 查新结论仅基于本次检索范围（arXiv/OpenAlex 公开文献），正式申报专利前需做专业专利检索。\n")

    # ---------- 参考文献 ----------
    add("## 参考文献（正文引用）\n")
    for p in papers:
        if p["ref"] in used_refs:
            authors = p.get("authors") or []
            au = ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else "")
            add(f"[{p['ref']}] {esc(au)}. {esc(p.get('title'))}. *{esc(p.get('venue') or 'arXiv')}*, {p.get('year') or 'n.d.'}. {link_for(p)}")
    add("")
    add("> 全部 140 篇文献与逐篇摘要抽取见完整版 `agent产生的相关进展综述.md` 及 `agent/outputs/papers.json`。")

    out_path = os.path.normpath(os.path.join(HERE, "..", "agent产生的相关进展综述_精简版.md"))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {out_path} | {len(L)} lines | {sum(len(x) for x in L)} chars")


if __name__ == "__main__":
    main()
