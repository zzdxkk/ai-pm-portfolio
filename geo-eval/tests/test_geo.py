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


geo = _load("geo_main")


class TestGeoEval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = geo.load_rows()
        cls.result = geo.evaluate(cls.rows)

    def test_mention_rate_within_range(self):
        for m in self.result.values():
            self.assertGreaterEqual(m["mention_rate"], 0.0)
            self.assertLessEqual(m["mention_rate"], 1.0)

    def test_unmentioned_not_counted_in_avg_position(self):
        brand = self.result["竞品乙"]
        mentioned = [r for r in self.rows if r["brand"] == "竞品乙" and r["mentioned"] == "1"]
        expected = sum(int(r["position"]) for r in mentioned) / len(mentioned)
        self.assertAlmostEqual(brand["avg_pos"], expected, places=1)

    def test_score_between_zero_and_hundred(self):
        for m in self.result.values():
            self.assertGreaterEqual(m["score"], 0.0)
            self.assertLessEqual(m["score"], 100.0)

    def test_unmentioned_recorded_as_zero(self):
        for r in self.rows:
            if r["mentioned"] == "0":
                self.assertEqual(r["position"], "0")
                self.assertEqual(r["product_covered"], "0")


if __name__ == "__main__":
    unittest.main()
