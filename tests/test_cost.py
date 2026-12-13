import json
import os
import tempfile
import unittest

from factory import cost


class CostLogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["RUNNER_TEMP"] = self.tmp.name

    def tearDown(self):
        del os.environ["RUNNER_TEMP"]
        self.tmp.cleanup()

    def test_record_sums_cost_and_prints_result(self):
        f = os.path.join(self.tmp.name, "a.json")
        for c in (0.5, 1.25):
            with open(f, "w") as h:
                json.dump({"result": "hi", "total_cost_usd": c}, h)
            cost.record("spec", f)
        self.assertAlmostEqual(cost.total(), 1.75)

    def test_bad_json_counts_zero(self):
        f = os.path.join(self.tmp.name, "bad.json")
        open(f, "w").write("not json")
        cost.record("build", f)
        self.assertEqual(cost.total(), 0.0)

    def test_render_has_stages_decisions_and_total(self):
        cost.append(type="agent", stage="spec", cost=0.4)
        cost.append(type="decide", stage="ci", kind="review", tier="low", reason="", verdicts=[])
        out = cost.render()
        self.assertIn("agent: spec", out)
        self.assertIn("review (tier low)", out)
        self.assertIn("**$0.40**", out)
        self.assertTrue(out.startswith("**Assembly Line used $0.40 of Claude usage**"))

    def test_no_log_outside_workflow(self):
        del os.environ["RUNNER_TEMP"]
        cost.append(type="agent", stage="x", cost=1.0)
        self.assertEqual(cost.total(), 0.0)
        os.environ["RUNNER_TEMP"] = self.tmp.name


if __name__ == "__main__":
    unittest.main()
