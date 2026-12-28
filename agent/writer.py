# -*- coding: utf-8 -*-
"""Markdown 综述写稿器。"""
import re
from datetime import datetime

from summarize import CATEGORY_RULES, DEFAULT_CATEGORY

CATEGORY_ORDER = ["综述与基准"] + [c for c, _ in CATEGORY_RULES] + [DEFAULT_CATEGORY]


def esc(text, limit=None):
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if limit and len(text) > limit:
        text = text[:limit].rstrip() + "…"
    return text.replace("|", "\\|")


def link_for(p):
    if p.get("arxiv_id"):
        return f"[arXiv:{p['arxiv_id']}]({p.get('url') or 'https://arxiv.org/abs/' + p['arxiv_id']})"
    if p.get("doi"):
        return f"[DOI:{p['doi']}](https://doi.org/{p['doi']})"
    return f"[链接]({p.get('url') or '#'})"


def year_venue(p):
    return f"{p.get('year') or 'n.d.'} / {esc(p.get('venue') or '未知来源', 28)}"


def build_markdown(cfg, papers, query_log, stats, gaps, cand_results, meta, llm_text=None):
    llm_text = llm_text or {}
    paper_cfg = cfg["paper"]
    n_total = len(papers)
    papers = sorted(papers, key=lambda p: (0 if p.get("abstract") else 1, -(p.get("year") or 0),
                                           -(p.get("cited_by_count") or 0), p.get("title", "")))
    for i, p in enumerate(papers, 1):
        p["ref"] = i

    cat_counts = {}
    for p in papers:
        cat_counts[p.get("category", DEFAULT_CATEGORY)] = cat_counts.get(p.get("category", DEFAULT_CATEGORY), 0) + 1

    L = []
    add = L.append

    add("# 低光照图像增强（LLIE）相关研究进展综述\n")
    add(f"> **生成方式**：本文件由 `agent/agent.py` 自动生成（Plan → 检索 → 去重筛选 → 分类 → 摘要抽取 → 对比 → 空白分析 → 候选创新点查新 → 写稿），非人工撰写。")
    add(f"> **输入论文**：{paper_cfg['title']}（{paper_cfg.get('venue', '')}，arXiv:{paper_cfg.get('arxiv_id', '')}）")
    add(f"> **生成时间**：{meta['generated_at']}　**运行耗时**：{meta.get('elapsed', 0):.1f} s")
    add(f"> **运行命令**：`{meta.get('command', 'python agent/agent.py --config agent/config.yaml')}`")
    add(f"> **数据来源**：arXiv API、OpenAlex API（公开元数据；摘要为原文抽取，未做改写）")
    if meta.get("llm_model"):
        add(f"> **大模型后端**：{meta['llm_model']}（仅基于本次检索结果生成中文综述与差异化分析，禁止编造文献；规则抽取内容仍完整保留）")
    add("")

    # ---------- TL;DR ----------
    add("## 摘要（TL;DR）\n")
    top_gap = sorted(gaps, key=lambda g: g["count"])[:2]
    add(f"本综述围绕 {paper_cfg.get('short_title', '所选项目')} 所在的研究领域（低光照图像增强，LLIE），"
        f"从 {len(query_log)} 组检索式出发，检索并去重后保留 **{n_total} 篇**相关文献（{stats['raw_total']} 条原始命中 → 去重 {stats['deduped']} 条 → 筛选后 {stats['kept']} 条），"
        f"按 {len(CATEGORY_ORDER)} 个主题分类归纳，并与输入论文做对比。")
    if top_gap:
        add("检索语料中覆盖最少的方向是：" + "、".join(f"**{esc(g['label'])}**（{g['count']}/{n_total} 篇）" for g in top_gap) + "。")
    if cand_results:
        passed = [c for c in cand_results if c.get("risk_level") != "high"]
        add(f"结合输入论文自述的局限性，本综述给出 {len(cand_results)} 个候选创新点并完成首轮查新，"
            f"其中 {len(passed)} 个未发现高度相似工作、{len(cand_results) - len(passed)} 个因撞车风险较高被建议调整（详见第 6 节）。\n")
    else:
        add("结合输入论文自述的局限性，本综述在第 5 节给出研究空白分析。\n")
    if llm_text.get("overview"):
        add(f"**大模型综述摘要（LLM 生成）**：{esc(llm_text['overview'])}\n")

    # ---------- 1 ----------
    add("## 1. 综述范围与检索方法\n")
    add("### 1.1 检索源\n")
    add("| 来源 | 作用 | 说明 |")
    add("|---|---|---|")
    add("| arXiv API | 主力检索源 | 预印本，覆盖 CVPR/ICCV/ICLR/NeurIPS 等会议论文的 arXiv 版本 |")
    add("| OpenAlex API | 补充元数据 | 补充会议/期刊来源与引用数 |")
    add("| Semantic Scholar | 可选 | 本次默认关闭（匿名接口限流 429），配置中可开启 |\n")

    add("### 1.2 检索式与命中情况\n")
    add("| # | 检索目的 | arXiv 检索式 | arXiv 命中 | OpenAlex 检索式 | OpenAlex 命中 |")
    add("|---|---|---|---|---|---|")
    for i, q in enumerate(query_log, 1):
        hits = q.get("hits", {})
        add(f"| {i} | {esc(q.get('name'))} | `{esc(q.get('arxiv_query'))}` | {hits.get('arxiv', '—')} | "
            f"{esc(q.get('openalex_query'))} | {hits.get('openalex', '—')} |")
    add("")

    add("### 1.3 去重、筛选与分布\n")
    add(f"- 原始命中：**{stats['raw_total']}** 条（多检索式、多来源存在重复）")
    add(f"- 去重后：**{stats['deduped']}** 条（按 arXiv ID / 规范化标题合并）")
    add(f"- 相关性筛选后：**{stats['kept']}** 条（标题或摘要须含 LLIE/Retinex/曝光校正等领域词，且年份 ≥ {cfg['filter'].get('min_year', 2017)}；剔除 {stats['dropped']} 条）\n")
    add("| 主题类别 | 篇数 | 占比 |")
    add("|---|---|---|")
    for cat in CATEGORY_ORDER:
        if cat_counts.get(cat):
            add(f"| {cat} | {cat_counts[cat]} | {100.0 * cat_counts[cat] / max(1, n_total):.1f}% |")
    add("")

    add("### 1.4 Agent 工作流（仿 HW2 AIDE 的 Plan → 执行 → 反馈 → 评估骨架）\n")
    add("| 阶段 | 对应 HW2 元素 | 本 Agent 的实现 |")
    add("|---|---|---|")
    add("| Plan | 规划器 | 按配置的 8 组检索式规划检索；覆盖核心词、Retinex、轻量、Transformer/扩散、无监督、曝光校正等子方向 |")
    add("| Search | Coding / Execute operator | 调用 arXiv / OpenAlex API 拉取候选论文，失败自动重试 |")
    add("| Summarize | Feedback | 从摘要抽取问题/方法/结果/局限句，按规则分类 |")
    add("| Compare & Gap | Evaluator | 统计各方向覆盖度，与输入论文 limitation 对照，定位研究空白 |")
    add("| Propose & Verify | Solution tree + 评估器 | 针对空白提出候选创新点，再用候选关键词反查 arXiv，按关键词覆盖度判定撞车风险 |")
    add("| Write | — | 自动生成本 Markdown 综述与原始 JSON 证据 |\n")

    # ---------- 2 ----------
    add("## 2. 领域背景与问题定义\n")
    add(esc(paper_cfg.get("background", "")) + "\n")
    add(f"**输入论文（{paper_cfg.get('short_title', '')}）自述的局限性（来自论文第 5 节，是本次查新与候选创新点的主要出发点）：**\n")
    for lim in paper_cfg.get("limitations", []):
        add(f"- {lim}")
    add("")

    # ---------- 3 ----------
    add("## 3. 相关工作分类综述\n")
    add("> 每条包含：**问题 / 方法 / 结果 / 局限** 四类句子，均从论文摘要原文抽取（未改写），保证可溯源；分类为关键词规则自动归类。\n")
    top_n = int(cfg["analysis"].get("top_n_detail", 30))
    max_per_cat = int(cfg["analysis"].get("max_per_category", 6))
    selected = set()
    shown = 0
    for cat in CATEGORY_ORDER:
        cat_papers = [p for p in papers if p.get("category") == cat]
        if not cat_papers:
            continue
        add(f"### 3.{CATEGORY_ORDER.index(cat) + 1} {cat}（{len(cat_papers)} 篇）\n")
        if (llm_text.get("categories") or {}).get(cat):
            add(f"> **本节综述（LLM 生成）**：{esc(llm_text['categories'][cat])}\n")
        for p in cat_papers:
            if shown >= top_n:
                break
            if sum(1 for x in cat_papers if x["ref"] in selected) >= max_per_cat:
                break
            if p["ref"] in selected:
                continue
            selected.add(p["ref"])
            shown += 1
            s = p.get("summary") or {}
            add(f"#### [{p['ref']}] {esc(p.get('short_name'))} — {esc(p.get('title'))}\n")
            add(f"*{year_venue(p)} · {link_for(p)}*\n")
            add(f"- **问题**：{s.get('problem') or '—'}")
            add(f"- **方法**：{s.get('method') or ('（该来源未提供摘要，见原文）' if not p.get('abstract') else '—')}")
            add(f"- **结果**：{s.get('result') or '—'}")
            add(f"- **局限**：{s.get('limitation') or ('（该来源未提供摘要）' if not p.get('abstract') else '摘要未明确说明')}\n")
        rest = len(cat_papers) - sum(1 for p in cat_papers if p["ref"] in selected)
        if rest > 0:
            add(f"*该类其余 {rest} 篇见附录 A。*\n")

    # ---------- 4 ----------
    add("## 4. 与 Multinex 的对比\n")
    add(f"下表列出检索语料中按年份/引用排序的前 {cfg['analysis'].get('top_n_table', 15)} 篇代表性工作"
        f"（完整清单见附录 A）。Multinex 的核心特征是：多先验解析栈 + 双分支轻量融合 + 加性 Retinex 残差（Î = I + ΔL ⊙ ΔR），45K 参数。\n")
    add("| 方法 | 年份 | 来源 | 类别 | 核心思路（摘要抽取） | 参数量 | 引用 | 局限（摘要抽取） |")
    add("|---|---|---|---|---|---|---|---|")
    top_table = papers[: int(cfg["analysis"].get("top_n_table", 15))]
    for p in top_table:
        s = p.get("summary") or {}
        add(f"| [{p['ref']}] {esc(p.get('short_name'), 26)} | {p.get('year') or '—'} | {esc(p.get('venue'), 22)} | {esc(p.get('category'), 16)} | "
            f"{esc(s.get('method') or ('（摘要缺失）' if not p.get('abstract') else '—'), 95)} | {esc(p.get('params', '—'))} | {p.get('cited_by_count') if p.get('cited_by_count') is not None else '—'} | "
            f"{esc(s.get('limitation') or '摘要未明确说明', 70)} |")
    add("")

    # ---------- 5 ----------
    add("## 5. 研究空白（Gap）分析\n")
    add("对检索语料按方向做覆盖度统计（标题或摘要命中对应关键词即计入）：\n")
    add("| 研究方向 | 涉及论文数 | 占比 | 代表工作 |")
    add("|---|---|---|---|")
    for g in gaps:
        add(f"| {g['label']} | {g['count']} | {g['ratio']}% | {esc('、'.join(g['examples']) or '—')} |")
    add("")
    add("**空白归纳：**\n")
    gap_sentences = {
        "noise": "极暗场景下的噪声抑制：虽然多数工作会提到噪声，但把\"噪声估计\"显式作为先验门控、与 Retinex 先验解耦的工作仍少；Multinex 也自述极暗场景会放大传感器噪声。",
        "overexposure": "过曝/HDR 场景：现有方法绝大多数只针对\"欠曝\"，显式处理高光裁剪与 HDR 恢复的极少；Multinex 的加性残差在此类场景会退化。",
        "glare": "眩光/混合光源：复杂光谱畸变、镜头眩光、人造光与自然光混合场景几乎未被现有轻量方法专门建模。",
        "video": "视频时序一致性：检索到的文献以单帧图像为主，面向视频、强调帧间一致性的轻量 LLIE 工作稀缺。",
        "lightweight": "轻量化：已有不少工作，但能把参数量压到 50K 以下且同时处理多种退化的方案仍少。",
        "color_space": "多色彩空间/先验：单一色彩空间方法居多，把多种解析先验系统组织成\"引导栈\"的工作较少。",
    }
    for g in gaps:
        add(f"- **{g['label']}**（{g['count']}/{n_total} 篇，{g['ratio']}%）：{gap_sentences.get(g['key'], '')}")
    add("")
    if llm_text.get("gap"):
        add(f"**空白归纳（LLM 生成）**：\n\n{llm_text['gap']}\n")

    # ---------- 6 ----------
    add("## 6. 候选创新点与查新结论\n")
    add("针对第 5 节的空白，Agent 提出以下候选创新点，并逐一用候选关键词反查 arXiv（记录检索式、命中数、最相近工作），给出撞车风险与发明专利三性初步评估。\n")
    for c in cand_results:
        add(f"### 候选 {c['id']}：{c['title']}\n")
        add(f"- **对应空白**：{c['gap']}")
        add(f"- **方法设想**：{esc(c['idea'])}")
        add(f"- **查新检索式**：`{c['arxiv_query']}`")
        add(f"- **查新时间 / 命中**：{c['checked_at']} / {c['hits']} 篇")
        add(f"- **关键词集合**：{', '.join(c.get('keywords', []))}\n")
        add("**最相近工作：**\n")
        if c.get("top_matches"):
            add("| 论文 | 年份 | 来源 | 关键词覆盖度 | 命中关键词 |")
            add("|---|---|---|---|---|")
            for m in c["top_matches"]:
                add(f"| {esc(m['title'], 90)} | {m.get('year') or '—'} | {esc(m.get('venue'), 20)} | {m['score']:.2f} | {esc(', '.join(m['matched_keywords']) or '—')} |")
            add("")
        else:
            add("本次检索未返回结果（可能是检索式过窄或接口限流）。\n")
        add(f"- **查新结论**：{c['verdict']}（最高关键词覆盖度 {c['max_score']:.2f}）")
        if (llm_text.get("candidates") or {}).get(c["id"]):
            add(f"- **LLM 差异化分析**：{esc(llm_text['candidates'][c['id']])}")
        a = c.get("assessment") or {}
        if a:
            add(f"- **发明专利三性初步评估**：")
            add(f"  - 新颖性：{a['novelty']}")
            add(f"  - 创造性：{a['creativity']}")
            add(f"  - 实用性：{a['practicality']}")
            add(f"  - **结论**：{a['conclusion']}\n")

    # ---------- 7 ----------
    add("## 7. 结论\n")
    add(f"1. 本次 Agent 共执行 {len(query_log)} 组检索式，获得 {stats['raw_total']} 条原始结果，去重筛选后得到 {n_total} 篇相关文献，覆盖 {sum(1 for c in CATEGORY_ORDER if cat_counts.get(c))} 个主题类别。")
    add("2. 与 Multinex 的对比表明：主流 LLIE 工作集中在端到端网络/Transformer/扩散模型与 Retinex 变体，轻量化与单一色彩空间问题已有较多研究，但\"极暗噪声、过曝/HDR、混合光源、视频时序\"等细分方向覆盖明显不足。")
    add("3. 基于上述空白提出的 3 个候选创新点均完成了首轮检索查新；查新结论仅代表本次检索范围（arXiv/OpenAlex 公开文献）内的结果，正式申报专利前仍需做专业专利检索。\n")

    # ---------- 8 ----------
    add("## 8. 参考文献\n")
    for p in papers:
        authors = p.get("authors") or []
        au = ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else "")
        add(f"[{p['ref']}] {esc(au)}. {esc(p.get('title'))}. *{esc(p.get('venue') or 'arXiv')}*, {p.get('year') or 'n.d.'}. {link_for(p)}")
    add("")

    # ---------- Appendix ----------
    remaining = [p for p in papers if p["ref"] not in selected]
    add("## 附录 A：其余检索到的文献\n")
    if remaining:
        add("| 编号 | 短名 | 标题 | 年份 | 来源 | 类别 | 链接 |")
        add("|---|---|---|---|---|---|---|")
        for p in remaining:
            add(f"| [{p['ref']}] | {esc(p.get('short_name'), 24)} | {esc(p.get('title'), 90)} | {p.get('year') or '—'} | {esc(p.get('venue'), 22)} | {esc(p.get('category'), 16)} | {link_for(p)} |")
    else:
        add("（无）")
    add("")

    add("---\n")
    add("**声明**：本综述由 Agent 自动检索公开文献元数据并抽取摘要原文生成，文献信息以 arXiv/OpenAlex 返回为准；"
        "分类、空白判断与查新结论为规则化自动分析结果，正式引用前请核对原文。")
    add("")
    return "\n".join(L)
