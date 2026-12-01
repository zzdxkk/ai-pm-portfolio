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


orch = _load("orch_main")


class TestOrchestration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = orch.load_tasks()
        cls.processed = orch.process(cls.tasks)
        cls.by_id = {p["id"]: p for p in cls.processed}

    def test_audit_routes_to_review_agent(self):
        self.assertEqual(self.by_id["T4"]["chain"], ["审核Agent"])

    def test_inquiry_chain_has_retrieve_and_followup(self):
        chain = self.by_id["T1"]["chain"]
        self.assertIn("检索Agent", chain)
        self.assertIn("跟进Agent", chain)

    def test_overdue_flag_is_correct(self):
        self.assertTrue(self.by_id["T2"]["overdue"])
        self.assertFalse(self.by_id["T1"]["overdue"])

    def test_every_task_has_chain(self):
        for p in self.processed:
            self.assertTrue(p["chain"])

    def test_overdue_list_matches_flag(self):
        overdue = [p["id"] for p in self.processed if p["overdue"]]
        self.assertEqual(sorted(overdue), ["T2", "T5", "T8"])


if __name__ == "__main__":
    unittest.main()
