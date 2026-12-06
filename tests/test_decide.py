import unittest

from factory.decide import Action, StageResult, decide, risk_tier


def result(**kw):
    base = dict(stage="review", paths=["app/calc.py"], lines_changed=10,
                coverage_delta=0.0, ci_green=True, verdicts=["approve"],
                llm_tier=None)
    base.update(kw)
    return StageResult(**base)


class RiskTierTest(unittest.TestCase):
    cases = [
        # (paths, lines, coverage_delta, llm_tier, expected)
        (["app/calc.py"], 10, 0.0, None, "low"),
        (["app/calc.py"], 50, 0.0, None, "low"),
        (["app/calc.py"], 51, 0.0, None, "medium"),
        (["a.py", "b.py", "c.py", "d.py"], 10, 0.0, None, "medium"),
        (["app/calc.py"], 10, -0.5, None, "medium"),
        (["app/calc.py"], 301, 0.0, None, "high"),
        ([f"f{i}.py" for i in range(11)], 10, 0.0, None, "high"),
        (["app/auth/login.py"], 5, 0.0, None, "high"),
        (["db/migrations/001.sql"], 5, 0.0, None, "high"),
        # LLM may raise, never lower
        (["app/calc.py"], 10, 0.0, "high", "high"),
        (["app/calc.py"], 10, 0.0, "medium", "medium"),
        (["app/auth/login.py"], 5, 0.0, "low", "high"),
        (["app/calc.py"], 51, 0.0, "low", "medium"),
    ]

    def test_table(self):
        for paths, lines, cov, llm, want in self.cases:
            with self.subTest(paths=paths, lines=lines, cov=cov, llm=llm):
                r = result(paths=paths, lines_changed=lines,
                           coverage_delta=cov, llm_tier=llm)
                self.assertEqual(risk_tier(r), want)


class ForbiddenPathTest(unittest.TestCase):
    def test_forbidden_paths_force_needs_human(self):
        for p in [".github/workflows/ci.yml", ".env", "config/.env.prod",
                  "secrets/key.txt", "CODEOWNERS", ".github/CODEOWNERS",
                  "requirements.txt", "pyproject.toml", "package.json",
                  "package-lock.json", "poetry.lock", "factory/decide.py", "ruff.toml"]:
            for stage in ("spec", "ci", "review"):
                with self.subTest(path=p, stage=stage):
                    a = decide(result(stage=stage, paths=["app/calc.py", p]))
                    self.assertEqual(a.kind, "needs_human")
                    self.assertIn(p, a.reason)


class FlowTest(unittest.TestCase):
    def test_spec_low_goes_to_build(self):
        self.assertEqual(decide(result(stage="spec")).kind, "build")

    def test_ci_green_reviewer_count_by_tier(self):
        want = {
            10: ["general"],
            100: ["correctness", "security"],
            500: ["correctness", "security", "tests"],
        }
        for lines, roles in want.items():
            with self.subTest(lines=lines):
                a = decide(result(stage="ci", lines_changed=lines))
                self.assertEqual(a, Action("review", reviewers=len(roles), roles=roles))

    def test_spec_open_questions_pause(self):
        a = decide(result(stage="spec", open_questions=True))
        self.assertEqual(a.kind, "pause_spec")
        self.assertIn("open questions", a.reason)

    def test_spec_medium_or_high_prediction_pauses(self):
        for paths in (["a.py", "b.py", "c.py", "d.py"], ["app/auth/login.py"]):
            with self.subTest(paths=paths):
                a = decide(result(stage="spec", paths=paths, lines_changed=0))
                self.assertEqual(a.kind, "pause_spec")

    def test_unknown_stage_needs_human(self):
        self.assertEqual(decide(result(stage="bogus")).kind, "needs_human")


class RetryTest(unittest.TestCase):
    def test_ci_red_retries_until_cap(self):
        for used, want in [(0, "retry"), (1, "retry"), (2, "needs_human")]:
            with self.subTest(used=used):
                a = decide(result(stage="ci", ci_green=False, retries=used))
                self.assertEqual(a.kind, want)

    def test_reject_retries_until_cap_shared_counter(self):
        for used, want in [(0, "retry"), (1, "retry"), (2, "needs_human")]:
            with self.subTest(used=used):
                a = decide(result(verdicts=["reject"], retries=used))
                self.assertEqual(a.kind, want)

    def test_cap_reason_mentions_cap(self):
        a = decide(result(stage="ci", ci_green=False, retries=2))
        self.assertIn("retry cap", a.reason)

    def test_forbidden_path_beats_retry(self):
        a = decide(result(stage="ci", ci_green=False, paths=["requirements.txt"]))
        self.assertEqual(a.kind, "needs_human")


class CostCapTest(unittest.TestCase):
    def test_cap_boundary_at_every_stage(self):
        for stage in ("spec", "ci", "review"):
            for cost, want_cap in [(0.0, False), (5.0, False), (5.01, True)]:
                with self.subTest(stage=stage, cost=cost):
                    a = decide(result(stage=stage, cost_usd=cost))
                    self.assertEqual("cap" in a.reason, want_cap)
                    if want_cap:
                        self.assertEqual(a.kind, "needs_human")
                        self.assertIn("$5.01", a.reason)


class MergeEligibilityTest(unittest.TestCase):
    def test_low_green_all_approve_merges(self):
        self.assertEqual(decide(result()).kind, "merge")

    def test_not_merged(self):
        cases = {
            "medium tier": result(lines_changed=100, verdicts=["approve"] * 2),
            "high tier": result(lines_changed=500, verdicts=["approve"] * 3),
            "ci red": result(ci_green=False),
            "garbled verdict": result(verdicts=["???"]),
            "no verdicts": result(verdicts=[]),
            "too few verdicts": result(lines_changed=10, llm_tier="medium",
                                       verdicts=["approve"]),
        }
        for name, r in cases.items():
            with self.subTest(name):
                a = decide(r)
                self.assertEqual(a.kind, "needs_human")
                self.assertTrue(a.reason)


if __name__ == "__main__":
    unittest.main()
