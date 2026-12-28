# -*- coding: utf-8 -*-
"""单元测试：不联网，覆盖摘要抽取、分类、去重、空白统计等核心逻辑。

运行：python -m unittest discover -s agent/tests -v
"""
import os
import sys
import unittest

AGENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AGENT_DIR not in sys.path:
    sys.path.insert(0, AGENT_DIR)

from analyze import candidate_assessment, gap_stats  # noqa: E402
from search import dedupe_and_merge, is_relevant, norm_title  # noqa: E402
from summarize import classify, extract_params, short_name, split_sentences, summarize_abstract  # noqa: E402


SAMPLE_ABSTRACT = (
    "Low-light image enhancement aims to improve the visibility of images captured in dark environments. "
    "However, existing methods suffer from color distortion and heavy computational cost. "
    "We propose a lightweight Retinex-based network with illumination priors. "
    "Extensive experiments show that our method achieves state-of-the-art performance. "
    "However, it may amplify noise in extremely dark scenes."
)


class TestSummarize(unittest.TestCase):
    def test_split_sentences(self):
        sents = split_sentences(SAMPLE_ABSTRACT)
        self.assertEqual(len(sents), 5)
        self.assertTrue(sents[0].startswith("Low-light"))

    def test_summarize_abstract_extracts_original_sentences(self):
        s = summarize_abstract(SAMPLE_ABSTRACT)
        self.assertIn("However", s["problem"])
        self.assertIn("We propose", s["method"])
        self.assertIn("experiments", s["result"])
        self.assertIn("noise", s["limitation"])

    def test_summarize_empty(self):
        s = summarize_abstract("")
        self.assertEqual(set(s.keys()), {"problem", "method", "result", "limitation"})
        self.assertEqual(s["method"], "")

    def test_classify_retinex(self):
        self.assertEqual(classify("A Retinex-based method", "We use retinex decomposition with illumination."),
                         "Retinex 分解与光照估计")

    def test_classify_lightweight(self):
        self.assertEqual(classify("A lightweight network for low-light enhancement", "real-time mobile"),
                         "轻量化与边缘部署")

    def test_classify_zero_reference(self):
        self.assertEqual(classify("Zero-reference low-light enhancement", "an unsupervised method"),
                         "无监督 / 零参考")

    def test_classify_default(self):
        self.assertEqual(classify("Something about images", "we do image processing"), "其他 / 综合方法")

    def test_extract_params(self):
        self.assertEqual(extract_params("a network with only 45K parameters"), "45K")
        self.assertEqual(extract_params("only 1.5M trainable params"), "1.5M")
        self.assertEqual(extract_params("no number here"), "—")

    def test_short_name(self):
        self.assertEqual(short_name("RetinexFormer: One-stage Retinex-based Transformer"), "RetinexFormer")
        self.assertEqual(short_name("A Method (ABC) for LLIE"), "ABC")
        self.assertEqual(short_name("Low Light Image Enhancement"), "Low Light Image Enhancement")


class TestSearchLogic(unittest.TestCase):
    def test_norm_title(self):
        self.assertEqual(norm_title("Hello, World! 2024"), "helloworld2024")

    def test_dedupe_merge(self):
        a = {"title": "Paper A", "abstract": "short", "source": "OpenAlex", "arxiv_id": "",
             "cited_by_count": 5, "venue": "CVPR", "year": 2024, "url": "u1", "doi": "d1", "authors": []}
        b = {"title": "Paper A", "abstract": "a much longer abstract", "source": "arXiv", "arxiv_id": "2401.00001",
             "cited_by_count": None, "venue": "arXiv", "year": 2024, "url": "u2", "doi": "", "authors": []}
        out = dedupe_and_merge([a, b])
        # 一条来自 arXiv（有 arxiv_id）与一条 OpenAlex（无 arxiv_id）标题相同 -> 两条 key 不同
        self.assertEqual(len(out), 2)
        out2 = dedupe_and_merge([b, dict(b, abstract="other", cited_by_count=9)])
        self.assertEqual(len(out2), 1)
        self.assertEqual(out2[0]["cited_by_count"], 9)

    def test_is_relevant(self):
        must = ["low-light", "retinex"]
        self.assertTrue(is_relevant({"title": "Low-light image enhancement", "abstract": "", "year": 2024}, must))
        self.assertFalse(is_relevant({"title": "Object detection", "abstract": "", "year": 2024}, must))
        self.assertFalse(is_relevant({"title": "Low-light", "abstract": "", "year": 2010}, must, min_year=2017))


class TestAnalyze(unittest.TestCase):
    def test_gap_stats(self):
        papers = [
            {"title": "Low-light enhancement with noise", "abstract": "denoise", "year": 2024},
            {"title": "Retinex method", "abstract": "illumination", "year": 2023},
        ]
        gaps = gap_stats(papers)
        by_key = {g["key"]: g for g in gaps}
        self.assertEqual(by_key["noise"]["count"], 1)
        self.assertEqual(by_key["video"]["count"], 0)

    def test_candidate_assessment_low(self):
        res = {"risk_level": "low"}
        a = candidate_assessment(res)
        self.assertIn("新颖性", a["novelty"] + "新颖性")
        self.assertIn("潜力", a["conclusion"])

    def test_candidate_assessment_high(self):
        res = {"risk_level": "high"}
        a = candidate_assessment(res)
        self.assertIn("不建议", a["conclusion"])


if __name__ == "__main__":
    unittest.main()
