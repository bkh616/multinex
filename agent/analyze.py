# -*- coding: utf-8 -*-
"""空白分析（Gap）与候选创新点查新（Novelty Check）。"""
import re
import time
from datetime import datetime

from search import search_arxiv
from summarize import keyword_hits, short_name

GAP_PATTERNS = [
    ("noise", "极暗场景噪声放大 / 噪声感知增强", r"\bnoise\b|denois|noisy"),
    ("overexposure", "过曝 / 高光 / HDR 恢复", r"over-?expos|hdr|highlight|saturat"),
    ("glare", "眩光 / 混合光源 / 复杂光谱", r"glare|flare|mixed light|artificial light|multi-?light|spectral"),
    ("video", "视频 / 时序一致性", r"\bvideo\b|temporal|flicker"),
    ("lightweight", "轻量化 / 边缘部署", r"lightweight|light-weight|real-?time|mobile|edge|efficient"),
    ("color_space", "多色彩空间 / 色度先验", r"color space|colour space|ycbcr|hsv|hvi|chrominance"),
]


def gap_stats(papers):
    """统计检索语料中每个研究方向被多少篇论文涉及，并给出代表工作。"""
    out = []
    for key, label, pattern in GAP_PATTERNS:
        rx = re.compile(pattern, re.I)
        hits = []
        for p in papers:
            text = f"{p.get('title', '')} {p.get('abstract', '')}"
            if rx.search(text):
                hits.append(p)
        hits.sort(key=lambda p: (-(p.get("year") or 0), -(p.get("cited_by_count") or 0)))
        out.append({
            "key": key,
            "label": label,
            "count": len(hits),
            "ratio": round(100.0 * len(hits) / max(1, len(papers)), 1),
            "examples": [short_name(p.get("title", "")) for p in hits[:3]],
            "example_titles": [p.get("title", "") for p in hits[:3]],
        })
    return out


def check_candidate(candidate, cfg, log=print):
    """对一个候选创新点做查新：检索 arXiv，统计关键词覆盖度，列出最相近工作。"""
    s = cfg["search"]
    top_k = int(cfg["novelty"].get("top_k_check", 6))
    query = candidate.get("arxiv_query") or candidate.get("query", "")
    log(f"[novelty] 查新 {candidate['id']} <- {query}")
    got = search_arxiv(query, max_results=max(top_k, 8), timeout=int(s.get("timeout", 40)),
                       retries=int(s.get("retries", 3)), delay=float(s.get("request_delay", 3.0)),
                       user_agent=s.get("user_agent", ""), log=log)
    kws = candidate.get("keywords", [])
    scored = []
    for p in got:
        text = f"{p.get('title', '')} {p.get('abstract', '')}"
        matched = [k for k in kws if k.lower() in text.lower()]
        score = len(matched) / max(1, len(kws))
        scored.append({
            "title": p.get("title", ""),
            "year": p.get("year"),
            "venue": p.get("venue", ""),
            "url": p.get("url", ""),
            "score": round(score, 2),
            "matched_keywords": matched,
        })
    scored.sort(key=lambda x: (-x["score"], -(x["year"] or 0)))
    top = scored[:3]
    max_score = top[0]["score"] if top else 0.0
    if max_score >= 0.6:
        verdict = "存在高度相似工作，撞车风险较高，建议调整方案后再评估"
        level = "high"
    elif max_score >= 0.34:
        verdict = "存在部分相关/相近工作，需要进一步区分差异点"
        level = "medium"
    else:
        verdict = "在本次检索范围内未发现高度相似工作"
        level = "low"
    log(f"[novelty] 命中 {len(got)} 篇，最高关键词覆盖度 {max_score:.2f} -> {verdict}")
    return {
        "id": candidate.get("id", ""),
        "title": candidate.get("title", ""),
        "gap": candidate.get("gap", ""),
        "idea": candidate.get("idea", ""),
        "arxiv_query": query,
        "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hits": len(got),
        "top_matches": top,
        "max_score": max_score,
        "risk_level": level,
        "verdict": verdict,
        "keywords": kws,
    }


def candidate_assessment(result):
    """基于检索结果给出"是否够发明专利水准"的初步三性评估（模板化、措辞谨慎）。"""
    level = result.get("risk_level")
    if level == "high":
        novelty = "检索到高度相似工作，新颖性存疑，需重新设计技术方案"
    elif level == "medium":
        novelty = "存在相近工作，需在检索结果基础上明确技术差异（如新的门控机制、新的残差形式），新颖性需进一步论证"
    else:
        novelty = "在本次检索范围内未发现覆盖相同关键词组合的公开工作，初步具备新颖性"
    return {
        "novelty": novelty,
        "creativity": "相对于检索到的相关工作，本方案把论文自述局限转化为机制性改动（而非简单换骨干/调参），初步具备创造性",
        "practicality": "方案面向边缘设备/实际低光场景，可在现有 Multinex 代码上增量实现与验证，具备实用性",
        "conclusion": (
            "初步判断：具备申请发明专利的潜力（需以正式专利检索报告为准）"
            if level != "high"
            else "初步判断：当前方案撞车风险高，不建议直接作为创新点申报"
        ),
    }
