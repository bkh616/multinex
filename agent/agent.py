# -*- coding: utf-8 -*-
"""Multinex 查新 Agent 主入口。

用法（在 multinex 仓库根目录）：
    python agent/agent.py --config agent/config.yaml

流程（仿 HW2 AIDE 的 Plan → 执行 → 反馈 → 评估 骨架）：
    Plan（读取配置的检索式） → Search（arXiv/OpenAlex） → 去重/筛选
    → Summarize（摘要抽取 + 规则分类） → Compare（对比表）
    → Gap（覆盖度统计 + limitation 对照） → Propose & Verify（候选创新点 + 反查）
    → Write（生成 agent产生的相关进展综述.md 与 JSON 证据）
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from analyze import candidate_assessment, check_candidate, gap_stats  # noqa: E402
from enhance import (llm_candidate_judge, llm_category_summaries, llm_gap,  # noqa: E402
                     llm_overview, save_llm_evidence)
from llm import LLMClient  # noqa: E402
from search import run_search  # noqa: E402
from summarize import classify, extract_params, short_name, summarize_abstract  # noqa: E402
from writer import CATEGORY_ORDER, build_markdown  # noqa: E402


class Logger:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.fh = open(path, "w", encoding="utf-8")

    def __call__(self, msg):
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
        try:
            print(line)
        except UnicodeEncodeError:
            print(line.encode("ascii", "replace").decode("ascii"))
        self.fh.write(line + "\n")
        self.fh.flush()

    def close(self):
        self.fh.close()


def enrich(papers):
    for p in papers:
        p["summary"] = summarize_abstract(p.get("abstract", ""))
        p["category"] = classify(p.get("title", ""), p.get("abstract", ""))
        p["params"] = extract_params(p.get("abstract", ""))
        p["short_name"] = short_name(p.get("title", ""))
    return papers


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass

    ap = argparse.ArgumentParser(description="Multinex novelty-search agent")
    ap.add_argument("--config", default=os.path.join(HERE, "config.yaml"))
    ap.add_argument("--no-novelty", action="store_true", help="跳过候选创新点查新（调试用）")
    ap.add_argument("--no-llm", action="store_true", help="跳过 LLM 综述生成，只用抽取式")
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    base = os.path.dirname(cfg_path)
    with open(cfg_path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    out_cfg = cfg["output"]
    log_path = os.path.normpath(os.path.join(base, out_cfg["log"]))
    logger = Logger(log_path)
    t0 = time.time()
    logger(f"Agent 启动 | 输入论文: {cfg['paper']['title']}")

    # 1) Plan + Search
    logger("== Step 1/6: Plan & Search（检索相关工作） ==")
    papers, query_log, stats = run_search(cfg, log=logger)

    # 2) Summarize + Classify
    logger("== Step 2/6: Summarize & Classify（摘要抽取 + 规则分类） ==")
    enrich(papers)
    cat_counts = {}
    for p in papers:
        cat_counts[p["category"]] = cat_counts.get(p["category"], 0) + 1
    for k, v in sorted(cat_counts.items(), key=lambda kv: -kv[1]):
        logger(f"  - {k}: {v} 篇")

    # 3) Gap
    logger("== Step 3/6: Gap analysis（覆盖度统计） ==")
    gaps = gap_stats(papers)
    for g in gaps:
        logger(f"  - {g['label']}: {g['count']}/{len(papers)} ({g['ratio']}%)")

    # 4) Propose + Verify
    cand_results = []
    if not args.no_novelty:
        logger("== Step 4/6: Propose & Verify（候选创新点查新） ==")
        for cand in cfg["novelty"].get("candidates", []):
            res = check_candidate(cand, cfg, log=logger)
            res["assessment"] = candidate_assessment(res)
            cand_results.append(res)
            time.sleep(float(cfg["search"].get("request_delay", 3.0)))
    else:
        logger("== Step 4/6: 跳过候选创新点查新（--no-novelty） ==")

    # 4.5) LLM 增强（可选）
    llm_text = {"overview": None, "categories": {}, "gap": None, "candidates": {}}
    client = LLMClient(cfg, base, log=logger)
    if client.enabled and not args.no_llm:
        logger("== Step 4.5/6: LLM 综述生成（基于检索结果，禁止编造文献） ==")
        if cfg.get("llm", {}).get("overview", True):
            llm_text["overview"] = llm_overview(
                client, cfg, papers, gaps, stats,
                [f"{c['id']}「{c['title']}」" for c in cand_results if c.get("risk_level") != "high"],
            )
            logger(f"  overview: {'ok' if llm_text['overview'] else '跳过/失败'}")
        if cfg.get("llm", {}).get("category_summaries", True):
            llm_text["categories"] = llm_category_summaries(client, cfg, papers, CATEGORY_ORDER)
            logger(f"  category summaries: {len(llm_text['categories'])} 个类别")
        if cfg.get("llm", {}).get("gap", True):
            llm_text["gap"] = llm_gap(client, cfg, papers, gaps)
            logger(f"  gap: {'ok' if llm_text['gap'] else '跳过/失败'}")
        if cfg.get("llm", {}).get("candidates", True):
            for c in cand_results:
                t = llm_candidate_judge(client, cfg, c)
                if t:
                    llm_text["candidates"][c["id"]] = t
            logger(f"  candidate analyses: {len(llm_text['candidates'])}/{len(cand_results)}")
        save_llm_evidence(os.path.join(base, "outputs", "llm_outputs.json"), llm_text)
    elif args.no_llm:
        logger("== Step 4.5/6: 跳过 LLM 综述生成（--no-llm） ==")

    # 5) Write
    logger("== Step 5/6: Write（生成综述 Markdown） ==")
    meta = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed": time.time() - t0,
        "command": "python agent/agent.py --config agent/config.yaml",
        "config": os.path.relpath(cfg_path, os.path.dirname(base)).replace("\\", "/"),
        "llm_model": client.model if client.enabled and not args.no_llm else "",
    }
    md = build_markdown(cfg, papers, query_log, stats, gaps, cand_results, meta, llm_text=llm_text)
    report_path = os.path.normpath(os.path.join(base, out_cfg["report"]))
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(md)
    logger(f"综述已写入: {report_path} ({len(md)} 字符)")

    # 6) Evidence JSON
    logger("== Step 6/6: Save evidence JSON ==")
    os.makedirs(os.path.join(base, "outputs"), exist_ok=True)
    raw_path = os.path.normpath(os.path.join(base, out_cfg["raw_json"]))
    papers_path = os.path.normpath(os.path.join(base, out_cfg["papers_json"]))
    novelty_path = os.path.normpath(os.path.join(base, out_cfg["novelty_json"]))
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump({"query_log": query_log, "stats": stats}, f, ensure_ascii=False, indent=2)
    with open(papers_path, "w", encoding="utf-8") as f:
        json.dump(papers, f, ensure_ascii=False, indent=2)
    with open(novelty_path, "w", encoding="utf-8") as f:
        json.dump(cand_results, f, ensure_ascii=False, indent=2)
    logger(f"证据文件: {raw_path} | {papers_path} | {novelty_path}")

    logger(f"完成，用时 {time.time() - t0:.1f}s | 文献 {len(papers)} 篇 | 候选 {len(cand_results)} 个")
    logger.close()
    print(f"\nDone. Report: {report_path}")


if __name__ == "__main__":
    main()
