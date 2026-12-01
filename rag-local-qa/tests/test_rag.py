# -*- coding: utf-8 -*-
import importlib.util
import os
import unittest

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(APP, "main.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rag = _load("rag_main")


class TestRagLocalQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = rag.load_kb()
        cls.idf = rag.idf_map(cls.kb)

    def test_answerable_question_hits_expected_topic(self):
        res = rag.answer("采购商发来询盘后多久之内要回复", self.kb, self.idf)
        self.assertTrue(res["hit"])
        self.assertEqual(res["topic"], "询盘回复时效")
        self.assertTrue(res["source"])

    def test_out_of_scope_question_is_abstained(self):
        res = rag.answer("下个月平台佣金会上涨多少", self.kb, self.idf)
        self.assertFalse(res["hit"])
        self.assertEqual(res["source"], "")

    def test_hit_answer_carries_citation(self):
        res = rag.answer("样品运费一般由谁承担", self.kb, self.idf)
        self.assertTrue(res["hit"])
        self.assertIn("样品", res["answer"])
        self.assertTrue(res["source"])

    def test_low_overlap_is_gated(self):
        res = rag.answer("竞争对手报价比我们低该怎么应对", self.kb, self.idf)
        self.assertFalse(res["hit"])


if __name__ == "__main__":
    unittest.main()
