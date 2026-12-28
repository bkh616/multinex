# -*- coding: utf-8 -*-
"""用大模型把检索结果写成中文综述内容（可选增强，失败自动跳过）。

约束：所有文献信息只来自检索结果，提示词明确禁止编造文献；
大模型生成内容在综述中会标注"LLM 生成"，与规则抽取内容区分。
"""
import json

SYSTEM = (
    "你是严谨的学术综述助手。只能依据用户提供的检索结果（标题、年份、来源、摘要片段）写作，"
    "禁止编造任何论文、作者、数据或结论；信息不足时明确写“检索结果未说明”。"
    "输出简体中文，语言凝练、客观，不使用第一人称。"
)


def _paper_line(p, n_abs=260):
    abs_text = (p.get("abstract") or "").replace("\n", " ")
    if len(abs_text) > n_abs:
        abs_text = abs_text[:n_abs].rsplit(" ", 1)[0] + "…"
    return f"- {p.get('short_name')} | {p.get('title')} ({p.get('year')}, {p.get('venue')})：{abs_text}"


def llm_overview(client, cfg, papers, gaps, stats, passed):
    """生成 TL;DR 综述摘要。passed: 通过首轮查新的候选描述列表（id + 标题）。"""
    if not client.enabled:
        return None
    cats = {}
    for p in papers:
        cats[p.get("category", "")] = cats.get(p.get("category", ""), 0) + 1
    cat_txt = "；".join(f"{k} {v} 篇" for k, v in sorted(cats.items(), key=lambda kv: -kv[1]))
    gap_txt = "；".join(f"{g['label']} {g['count']}/{len(papers)}" for g in gaps)
    prompt = (
        f"输入论文：{cfg['paper']['title']}（{cfg['paper'].get('venue','')}）。\n"
        f"本次 Agent 检索并筛选得到 {len(papers)} 篇相关文献，类别分布：{cat_txt}。\n"
        f"各方向覆盖度：{gap_txt}。\n"
        f"通过首轮查新的候选创新点：{'；'.join(passed) if passed else '无'}。\n\n"
        "请写一段 150-220 字的中文综述摘要（一段，不分点），说明：该领域研究现状与主要技术路线、"
        "检索到的研究空白、以及本综述给出的候选创新点结论（可点出候选名称）。不要列出具体文献编号。"
    )
    return client.chat(SYSTEM, prompt, max_tokens=1500)


def llm_category_summaries(client, cfg, papers, categories, max_papers=8):
    """为每个类别生成一段中文小综述。"""
    out = {}
    if not client.enabled:
        return out
    for cat in categories:
        cat_papers = [p for p in papers if p.get("category") == cat and p.get("abstract")]
        if not cat_papers:
            continue
        cat_papers = cat_papers[:max_papers]
        listing = "\n".join(_paper_line(p) for p in cat_papers)
        prompt = (
            f"研究方向：低光照图像增强（LLIE），输入论文为 {cfg['paper'].get('short_title','Multinex')}。\n"
            f"主题类别：{cat}。\n以下是该类别的部分检索结果（共 {len(cat_papers)} 条）：\n{listing}\n\n"
            "请写一段 150-250 字的中文小综述：概括该类别的主要技术路线、代表工作做了什么、共同局限。"
            "只依据上面的摘要片段，不要编造论文名或数值；不要用列表。"
        )
        text = client.chat(SYSTEM, prompt, max_tokens=2000)
        if text:
            out[cat] = text
    return out


def llm_gap(client, cfg, papers, gaps):
    """基于覆盖度统计 + 输入论文 limitation 生成空白归纳。"""
    if not client.enabled:
        return None
    gap_txt = "；".join(f"{g['label']}：{g['count']}/{len(papers)} 篇，代表工作 {', '.join(g['examples'])}" for g in gaps)
    lims = "；".join(cfg["paper"].get("limitations", []))
    prompt = (
        f"输入论文 {cfg['paper'].get('short_title','Multinex')} 自述的局限：{lims}。\n"
        f"检索语料共 {len(papers)} 篇，各方向覆盖度：{gap_txt}。\n\n"
        "请用 200-300 字中文归纳该领域的研究空白（3-4 条，可用“-”分条），"
        "每条说明：哪些方向覆盖不足、为什么是空白、与输入论文局限的关系。只依据给定统计，不要编造文献。"
    )
    return client.chat(SYSTEM, prompt, max_tokens=2000)


def llm_candidate_judge(client, cfg, cand):
    """对单个候选创新点，基于最相近工作生成差异化分析与三性评估。"""
    if not client.enabled:
        return None
    matches = cand.get("top_matches") or []
    match_txt = "\n".join(
        f"- {m['title']} ({m.get('year')}, {m.get('venue')}) 关键词覆盖度 {m['score']}"
        for m in matches
    ) or "（无命中）"
    prompt = (
        f"候选创新点：{cand['title']}\n对应空白：{cand['gap']}\n方案设想：{cand['idea']}\n"
        f"查新检索式：{cand['arxiv_query']}\n命中 {cand['hits']} 篇，最相近工作：\n{match_txt}\n\n"
        "请用中文给出 180-260 字的分析，分三段（用“1) 2) 3)”开头，不分行也可）："
        "1) 撞车判断：这些最相近工作是否已经做了该方案；"
        "2) 差异点与可强化之处：本方案与最相近工作的区别，以及如何进一步区分；"
        "3) 发明专利三性（新颖性/创造性/实用性）初评。"
        "只依据给出的信息，不确定时说明“检索结果未说明”，不要编造文献或效果数据。"
    )
    return client.chat(SYSTEM, prompt, max_tokens=2200)


def save_llm_evidence(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:  # noqa: BLE001
        pass
