# -*- coding: utf-8 -*-
"""抽取式摘要、规则分类与参数量抽取。

说明：本 Agent 默认不依赖任何大模型 API，全部基于论文摘要原文做"抽取式"归纳，
保证文献内容真实、可复现；如配置了 LLM（后续可扩展），可在此基础上替换为生成式摘要。
"""
import re

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")

PROBLEM_KW = [
    "however", "challeng", "difficult", "problem", "suffer", "limited", "degrad",
    "often", "due to", "struggle", "fail", "insufficient", "unstable", "underexposed",
    "low-light images", "low light images", "poor visibility", "noise", "dark",
]
METHOD_KW = [
    "we propose", "we present", "we introduce", "we design", "we develop", "we build",
    "we formulate", "we leverage", "we adopt", "we construct", "this paper", "this work",
    "a novel", "we first", "in this paper",
]
RESULT_KW = [
    "experiment", "results", "outperform", "achieve", "state-of-the-art", "sota",
    "surpass", "improve", "demonstrate", "extensive", "benchmark", "effective",
]
LIMIT_KW = [
    "however", "limitation", "fail", "struggle", "cannot", "remains", "future work",
]

CATEGORY_RULES = [
    ("无监督 / 零参考", ["zero-reference", "zero reference", "unsupervised", "self-supervised",
                          "unpaired", "without paired", "no paired", "without reference"]),
    ("Retinex 分解与光照估计", ["retinex", "reflectance", "illumination", "intrinsic", "decomposition"]),
    ("轻量化与边缘部署", ["lightweight", "light-weight", "efficient", "real-time", "realtime",
                          "mobile", "edge device", "compression", "pruning"]),
    ("多色彩空间与先验引导", ["color space", "colour space", "ycbcr", "hsv", "hvi", "chrominance",
                              "luminance", "color constancy", "prior", "hue"]),
    ("端到端 CNN / Transformer / 扩散", ["transformer", "diffusion", "cnn", "convolutional",
                                          "attention", "u-net", "unet", "gan", "generative", "network"]),
]
SURVEY_RE = re.compile(r"\b(survey|review|challenge|benchmark)\b", re.I)
DEFAULT_CATEGORY = "其他 / 综合方法"


def split_sentences(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    if not text:
        return []
    parts = SENT_SPLIT.split(text)
    return [p.strip() for p in parts if len(p.strip()) >= 25]


def _score(sentence, keywords):
    s = sentence.lower()
    return sum(1 for k in keywords if k in s)


def pick_sentence(sentences, keywords, exclude=None, min_score=1, prefer="first"):
    exclude = exclude or set()
    best, best_score = None, 0
    for i, s in enumerate(sentences):
        if i in exclude:
            continue
        sc = _score(s, keywords)
        better = sc > best_score or (prefer == "last" and sc == best_score and sc > 0)
        if better:
            best, best_score = i, sc
    if best is not None and best_score >= min_score:
        return best, sentences[best]
    return None, None


def truncate(text, max_len=240):
    text = (text or "").strip()
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + " …"


def summarize_abstract(abstract):
    """从摘要中抽取 问题 / 方法 / 结果 / 局限 四类句子（均为原文，不改写）。"""
    sents = split_sentences(abstract)
    if not sents:
        return {"problem": "", "method": "", "result": "", "limitation": ""}
    used = set()
    out = {}
    # 问题句优先在前半部分找，避免把结尾的 "However, ... limitation" 误判为问题
    head = sents[: max(2, (len(sents) + 1) // 2)]
    i, s = pick_sentence(head, PROBLEM_KW)
    if i is not None:
        used.add(i)
    out["problem"] = s or sents[0]
    i, s = pick_sentence(sents, METHOD_KW, exclude=used)
    if i is not None:
        used.add(i)
    out["method"] = s or (sents[1] if len(sents) > 1 else sents[0])
    i, s = pick_sentence(sents, RESULT_KW, exclude=used)
    if i is not None:
        used.add(i)
    out["result"] = s or ""
    # 局限句偏向靠后的句子
    i, s = pick_sentence(sents, LIMIT_KW, exclude=used, prefer="last")
    out["limitation"] = s or ""
    return {k: truncate(v) for k, v in out.items()}


def classify(title, abstract):
    """按关键词打分把论文归入 5 类之一（规则分类，可解释）。"""
    title_l = (title or "").lower()
    abs_l = (abstract or "").lower()
    if SURVEY_RE.search(title or ""):
        return "综述与基准"
    best_cat, best_score = DEFAULT_CATEGORY, 0
    for cat, kws in CATEGORY_RULES:
        score = 0
        for k in kws:
            if k in title_l:
                score += 3
            if k in abs_l:
                score += 1
        if score > best_score:
            best_cat, best_score = cat, score
    return best_cat


PARAM_RE = re.compile(r"(\d+(?:\.\d+)?)\s*([KkMm]?)\s*(?:trainable\s+)?(?:parameters|params)\b", re.I)
PARAM_CN_RE = re.compile(r"(?:仅|只有|约)\s*(\d+(?:\.\d+)?)\s*([KkMm]?)\s*个?参数")


def extract_params(text):
    text = text or ""
    for rx in (PARAM_RE, PARAM_CN_RE):
        m = rx.search(text)
        if m:
            num, unit = m.group(1), m.group(2).upper()
            return f"{num}{unit}" if unit else num
    return "—"


def short_name(title):
    """从标题生成方法短名：优先括号里的缩写，其次冒号前的部分，再退化为前几个词。"""
    title = (title or "").strip()
    m = re.search(r"\(([A-Z][A-Za-z0-9\-]{1,15})\)", title)
    if m:
        return m.group(1)
    if ":" in title:
        left = title.split(":", 1)[0].strip()
        if 2 <= len(left) <= 42:
            return left
    for sep in (" — ", " – ", " - "):
        if sep in title:
            left = title.split(sep, 1)[0].strip()
            if 2 <= len(left) <= 42:
                return left
    words = title.split()
    return " ".join(words[:4]) if len(words) > 4 else title


def author_year_label(paper):
    authors = paper.get("authors") or []
    first = authors[0].split()[-1] if authors else "Anon"
    year = paper.get("year") or "n.d."
    return f"{first} et al., {year}"


def keyword_hits(text, keywords):
    text_l = (text or "").lower()
    return sum(1 for k in keywords if k.lower() in text_l)
