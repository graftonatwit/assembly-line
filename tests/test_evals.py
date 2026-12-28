import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from evals.run import ROOT, TASKS, report, run_task

ALL = sorted(p for p in TASKS.iterdir() if p.is_dir())

FAKE_CLAUDE = f"""#!{sys.executable}
import json, os, shutil, sys
prompt = sys.argv[2]
result = "VERDICT: approve"
if "spec agent" in prompt:
    result = "## Open questions\\nNone"
elif "builder agent" in prompt:
    shutil.copytree(os.environ["FAKE_SOLUTION"], ".", dirs_exist_ok=True)
print(json.dumps({{"result": result, "total_cost_usd": 0.01}}))
"""


def hidden_passes(task, solve):
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(task / "repo", d, dirs_exist_ok=True)
        if solve:
            shutil.copytree(task / "solution", d, dirs_exist_ok=True)
        shutil.copy(task / "hidden_test.py", d)
        return subprocess.run([sys.executable, "-B", "-m", "unittest", "hidden_test"], cwd=d,
                              capture_output=True).returncode == 0


class TestTasks(unittest.TestCase):
    def test_hidden_tests_separate_solved_from_unsolved(self):
        self.assertTrue(ALL)
        for task in ALL:
            with self.subTest(task=task.name):
                self.assertFalse(hidden_passes(task, solve=False))
                self.assertTrue(hidden_passes(task, solve=True))


class TestRun(unittest.TestCase):
    """The real stages.sh and gate.sh, with a fake claude and no sandbox."""

    def run_with(self, solution):
        with tempfile.TemporaryDirectory() as d:
            al, work, tools = Path(d, "al"), Path(d, "work"), Path(d, "tools")
            for name in ("factory", "evals"):
                shutil.copytree(ROOT / name, al / name)
            (al / "factory" / "sandbox.sh").write_text('env -u PYTHONSAFEPATH bash "$CHECK"\n')
            work.mkdir()
            tools.mkdir()
            (tools / "claude").write_text(FAKE_CLAUDE)
            (tools / "claude").chmod(0o755)
            path = f"{tools}{os.pathsep}{os.environ['PATH']}"
            with mock.patch.dict(os.environ, PATH=path, FAKE_SOLUTION=str(solution)):
                return run_task(TASKS / "intervals", work, al=al, out=subprocess.DEVNULL)

    def test_good_build_passes(self):
        row = self.run_with(TASKS / "intervals" / "solution")
        self.assertEqual((row["passed"], row["outcome"]), (True, "approved"))
        self.assertAlmostEqual(row["cost"], 0.03)

    def test_report_says_why_a_human_is_needed(self):
        with tempfile.TemporaryDirectory() as big:
            shutil.copytree(TASKS / "intervals" / "solution", big, dirs_exist_ok=True)
            Path(big, "app", "extra.py").write_text("x = 1\n" * 60)
            row = self.run_with(big)
        self.assertIn("needs human: medium risk requires human approval", report([row]))

    def test_approved_but_wrong_is_counted(self):
        with tempfile.TemporaryDirectory() as wrong:
            Path(wrong, "app").mkdir()
            Path(wrong, "app", "intervals.py").write_text("def merge(x):\n    return x\n")
            row = self.run_with(wrong)
        self.assertEqual((row["passed"], row["outcome"]), (False, "approved"))
        self.assertIn("approved despite failing: 1", report([row]))
