# -*- coding: utf-8 -*-
"""检索工具：arXiv / OpenAlex / Semantic Scholar（可选）。

所有函数都返回统一的 paper 字典列表，失败时返回空列表并写日志，不中断流程。
"""
import json
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET

import requests

ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"


def clean_text(text):
    return re.sub(r"\s+", " ", text or "").strip()


def norm_title(title):
    return re.sub(r"[^a-z0-9]+", "", (title or "").lower())


def _request_json(url, params, headers, timeout, retries, delay, log, tag):
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=timeout)
            if r.status_code == 200:
                return r.json()
            log(f"[warn] {tag} HTTP {r.status_code} (attempt {attempt + 1})")
        except Exception as exc:  # noqa: BLE001
            log(f"[warn] {tag} error: {exc} (attempt {attempt + 1})")
        time.sleep(delay * (attempt + 1))
    return None


def parse_arxiv(xml_text):
    papers = []
    root = ET.fromstring(xml_text)
    for entry in root.findall(f"{ATOM}entry"):
        raw_id = entry.findtext(f"{ATOM}id") or ""
        m = re.search(r"arxiv\.org/abs/([^v\s]+)", raw_id)
        arxiv_id = m.group(1) if m else raw_id.rsplit("/", 1)[-1]
        title = clean_text(entry.findtext(f"{ATOM}title"))
        abstract = clean_text(entry.findtext(f"{ATOM}summary"))
        published = entry.findtext(f"{ATOM}published") or ""
        year = int(published[:4]) if published[:4].isdigit() else None
        authors = [clean_text(a.findtext(f"{ATOM}name")) for a in entry.findall(f"{ATOM}author")]
        journal_ref = clean_text(entry.findtext(f"{ARXIV}journal_ref"))
        comment = clean_text(entry.findtext(f"{ARXIV}comment"))
        venue = journal_ref or (comment if re.search(r"CVPR|ICCV|ECCV|AAAI|ICLR|ICML|NeurIPS|ACL|IJCAI|TIP|TMM|TCSVT", comment or "", re.I) else "arXiv")
        if not title:
            continue
        papers.append({
            "title": title,
            "abstract": abstract,
            "year": year,
            "venue": venue or "arXiv",
            "source": "arXiv",
            "arxiv_id": arxiv_id,
            "doi": "",
            "url": f"https://arxiv.org/abs/{arxiv_id}",
            "authors": authors,
            "cited_by_count": None,
        })
    return papers


def search_arxiv(query, max_results=15, timeout=40, retries=3, delay=3.0, user_agent="", log=print):
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    }
    headers = {"User-Agent": user_agent or "Multinex-Novelty-Agent/1.0"}
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=timeout)
            if r.status_code == 200 and "<feed" in r.text:
                return parse_arxiv(r.text)
            log(f"[warn] arXiv HTTP {r.status_code} (attempt {attempt + 1})")
        except Exception as exc:  # noqa: BLE001
            log(f"[warn] arXiv error: {exc} (attempt {attempt + 1})")
        time.sleep(delay * (attempt + 1))
    return []


def abstract_from_inverted_index(inv):
    if not inv:
        return ""
    positions = {}
    for word, idxs in inv.items():
        for idx in idxs:
            positions[idx] = word
    return " ".join(positions[i] for i in sorted(positions))


def search_openalex(query, per_page=10, timeout=40, retries=2, delay=2.0, user_agent="", log=print):
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": per_page,
        "filter": "type:article|preprint",
        "sort": "relevance_score:desc",
    }
    headers = {"User-Agent": user_agent or "Multinex-Novelty-Agent/1.0"}
    data = _request_json(url, params, headers, timeout, retries, delay, log, "OpenAlex")
    if not data:
        return []
    papers = []
    for w in data.get("results", []):
        title = clean_text(w.get("title") or w.get("display_name") or "")
        if not title:
            continue
        loc = w.get("primary_location") or {}
        src = (loc.get("source") or {}) if isinstance(loc.get("source"), dict) else {}
        venue = clean_text(src.get("display_name") or "")
        doi = w.get("doi") or ""
        if doi.startswith("https://doi.org/"):
            doi = doi[len("https://doi.org/"):]
        papers.append({
            "title": title,
            "abstract": clean_text(abstract_from_inverted_index(w.get("abstract_inverted_index"))),
            "year": w.get("publication_year"),
            "venue": venue or "OpenAlex",
            "source": "OpenAlex",
            "arxiv_id": "",
            "doi": doi,
            "url": f"https://doi.org/{doi}" if doi else (w.get("id") or ""),
            "authors": [a.get("author", {}).get("display_name", "") for a in w.get("authorships", [])][:10],
            "cited_by_count": w.get("cited_by_count"),
        })
    return papers


def search_semantic_scholar(query, limit=10, timeout=40, retries=2, delay=5.0, user_agent="", log=print):
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,abstract,year,venue,authors,externalIds,citationCount,url",
    }
    headers = {"User-Agent": user_agent or "Multinex-Novelty-Agent/1.0"}
    data = _request_json(url, params, headers, timeout, retries, delay, log, "S2")
    if not data:
        return []
    papers = []
    for p in data.get("data", []):
        title = clean_text(p.get("title"))
        if not title:
            continue
        ext = p.get("externalIds") or {}
        arxiv_id = ext.get("ArXiv", "")
        papers.append({
            "title": title,
            "abstract": clean_text(p.get("abstract")),
            "year": p.get("year"),
            "venue": clean_text(p.get("venue")) or "Semantic Scholar",
            "source": "SemanticScholar",
            "arxiv_id": arxiv_id,
            "doi": ext.get("DOI", ""),
            "url": p.get("url") or (f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else ""),
            "authors": [a.get("name", "") for a in p.get("authors", [])][:10],
            "cited_by_count": p.get("citationCount"),
        })
    return papers


def dedupe_and_merge(papers):
    """按 arXiv id 或规范化标题去重；合并不同来源的字段（保留 arXiv 摘要优先）。"""
    merged = {}
    order = []
    for p in papers:
        key = p.get("arxiv_id") or norm_title(p.get("title"))
        if not key:
            continue
        if key not in merged:
            merged[key] = dict(p)
            order.append(key)
            continue
        cur = merged[key]
        # 补全缺失字段
        for field in ("abstract", "year", "doi", "arxiv_id", "url", "venue"):
            if not cur.get(field) and p.get(field):
                cur[field] = p[field]
        if p.get("source") == "arXiv" and p.get("abstract") and len(p["abstract"]) > len(cur.get("abstract") or ""):
            cur["abstract"] = p["abstract"]
            cur["venue"] = p.get("venue") or cur.get("venue")
        # 合并引用数（OpenAlex 才有）
        if p.get("cited_by_count") is not None:
            cur["cited_by_count"] = max(cur.get("cited_by_count") or 0, p["cited_by_count"])
        if p.get("source") and p["source"] not in (cur.get("sources") or [cur.get("source")]):
            cur["sources"] = sorted(set((cur.get("sources") or [cur.get("source")]) + [p["source"]]))
        else:
            cur.setdefault("sources", [cur.get("source")])
    return [merged[k] for k in order]


def is_relevant(paper, must_any, min_year=2017):
    text = f"{paper.get('title', '')} {paper.get('abstract', '')}".lower()
    if not any(k.lower() in text for k in must_any):
        return False
    year = paper.get("year")
    if year and int(year) < min_year:
        return False
    return True


def run_search(cfg, log=print):
    """按配置执行所有检索式，返回 (papers, query_log)。"""
    s = cfg["search"]
    delay = float(s.get("request_delay", 3.0))
    timeout = int(s.get("timeout", 40))
    retries = int(s.get("retries", 3))
    ua = s.get("user_agent", "")
    sources = s.get("sources", {})
    query_log = []
    all_papers = []

    for q in s.get("queries", []):
        entry = {"name": q.get("name", ""), "arxiv_query": q.get("arxiv", ""), "openalex_query": q.get("openalex", ""), "hits": {}}
        if sources.get("arxiv", True) and q.get("arxiv"):
            got = search_arxiv(q["arxiv"], max_results=int(s.get("arxiv_max_results", 15)),
                               timeout=timeout, retries=retries, delay=delay, user_agent=ua, log=log)
            entry["hits"]["arxiv"] = len(got)
            all_papers.extend(got)
            log(f"[search] arXiv  {len(got):3d} 条 <- {q['arxiv']}")
            time.sleep(delay)
        if sources.get("openalex", True) and q.get("openalex"):
            got = search_openalex(q["openalex"], per_page=int(s.get("openalex_per_page", 10)),
                                  timeout=timeout, retries=2, delay=2.0, user_agent=ua, log=log)
            entry["hits"]["openalex"] = len(got)
            all_papers.extend(got)
            log(f"[search] OpenAlex {len(got):3d} 条 <- {q['openalex']}")
            time.sleep(1.0)
        if sources.get("semantic_scholar", False) and q.get("openalex"):
            got = search_semantic_scholar(q["openalex"], limit=10, timeout=timeout, retries=2, delay=5.0,
                                          user_agent=ua, log=log)
            entry["hits"]["s2"] = len(got)
            all_papers.extend(got)
            log(f"[search] S2     {len(got):3d} 条 <- {q['openalex']}")
        query_log.append(entry)

    merged = dedupe_and_merge(all_papers)
    must_any = cfg["filter"]["must_any"]
    min_year = int(cfg["filter"].get("min_year", 2017))
    kept = [p for p in merged if is_relevant(p, must_any, min_year)]
    stats = {
        "raw_total": len(all_papers),
        "deduped": len(merged),
        "kept": len(kept),
        "dropped": len(merged) - len(kept),
    }
    log(f"[filter] 原始 {stats['raw_total']} 条 -> 去重 {stats['deduped']} 条 -> 相关 {stats['kept']} 条")
    return kept, query_log, stats
