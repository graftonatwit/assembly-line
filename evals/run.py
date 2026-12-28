"""Run the pipeline on fixed tasks and score it with hidden tests and cost.

Usage, from the repo root: python -m evals.run [task ...]
Runs this checkout's spec, build and gate code. GitHub is faked, so nothing is created or merged.
Each agent call is real and uses Claude usage.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "evals" / "tasks"
CHECK = "python -m unittest discover -s tests -t .\n"
SOURCE = 'source "$AL/factory/agent.sh"; source "$AL/factory/stages.sh"; '


def run_task(task, work, al=ROOT, out=None):
    """Run one task in the empty directory `work`; return its result row."""
    repo, tmp, tools = work / "repo", work / "tmp", work / "bin"
    shutil.copytree(task / "repo", repo)
    tmp.mkdir()
    tools.mkdir()
    shutil.copy(al / "evals" / "gh", tools / "gh")
    (tmp / "check.sh").write_text(CHECK)

    env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN")}
    env.update(
        PATH=os.pathsep.join([str(tools), os.path.dirname(sys.executable), env["PATH"]]),
        PY=sys.executable, PYTHONPATH=str(al), PYTHONSAFEPATH="1", PYTHONDONTWRITEBYTECODE="1",
        AL=str(al), RUNNER_TEMP=str(tmp), CHECK=str(tmp / "check.sh"),
        N="1", BASE="main", AUTOMERGE="false", CI_WAIT="0", EVAL_ISSUE=str(task / "issue.md"),
    )

    def sh(script, **extra):
        try:
            return subprocess.run(["bash", "-c", script], cwd=repo, env={**env, **extra},
                                  stdout=out, stderr=out, timeout=1200).returncode
        except subprocess.TimeoutExpired:  # one hung task must not lose the other results
            return 124

    sh('git init -q -b main && git config user.name eval && git config user.email eval@localhost '
       '&& git add -A && git commit -qm start && git init -q --bare ../origin.git '
       '&& git remote add origin ../origin.git && git push -q -u origin main')

    shutil.copy(task / "issue.md", repo / "issue.md")
    sh(SOURCE + "spec_agent > spec.md")
    sh('"$PY" -m factory.cli spec --spec spec.md --cost "$("$PY" -m factory.cost total)"')
    kind, reason = decision(tmp)
    built = False
    if kind == "build":
        built = sh(SOURCE + "build_stage") == 0
        if built:
            sh('bash "$AL/factory/gate.sh"')
            kind, reason = decision(tmp)
            outcome = "approved" if kind == "merge" else "needs human"
        else:
            outcome, reason = "build failed", ""
    else:
        outcome = "paused at spec"

    passed = False
    if built:
        shutil.copy(task / "hidden_test.py", repo / "hidden_test.py")
        (tmp / "hidden.sh").write_text("python -m unittest hidden_test\n")
        passed = sh('bash "$AL/factory/sandbox.sh"', CHECK=str(tmp / "hidden.sh")) == 0
    return {"task": task.name, "passed": passed, "outcome": outcome, "reason": reason,
            "cost": cost(tmp)}


def rows(tmp):
    log = tmp / "runlog.jsonl"
    return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []


def decision(tmp):
    """The policy's latest decision and its reason, as logged by factory.cli."""
    return next(((r["kind"], r["reason"]) for r in reversed(rows(tmp)) if r["type"] == "decide"),
                ("", ""))


def cost(tmp):
    return sum(r.get("cost", 0.0) for r in rows(tmp) if r["type"] == "agent")


def report(results):
    out = ["**Eval results**", "", "| task | hidden tests | pipeline said | cost |",
           "|---|---|---|---|"]
    for r in results:
        verdict = "pass" if r["passed"] else "FAIL"
        said = f"{r['outcome']}: {r['reason']}" if r["reason"] else r["outcome"]
        out.append(f"| {r['task']} | {verdict} | {said} | ${r['cost']:.2f} |")
    passed = sum(r["passed"] for r in results)
    bad = sum(r["outcome"] == "approved" and not r["passed"] for r in results)
    out += ["", f"Passed {passed}/{len(results)}, total ${sum(r['cost'] for r in results):.2f}, "
            f"approved despite failing: {bad}"]
    return "\n".join(out)


def main(names):
    if sys.platform != "linux":
        sys.exit("evals need the Linux sandbox: run the Eval workflow on GitHub")
    tasks = [TASKS / n for n in names] or sorted(p for p in TASKS.iterdir() if p.is_dir())
    missing = [t.name for t in tasks if not t.is_dir()]
    if missing:
        sys.exit(f"no such task: {', '.join(missing)}")
    results = []
    for task in tasks:
        print(f"=== {task.name}", flush=True)
        with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as work:
            results.append(run_task(task, Path(work)))
    text = report(results)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        Path(summary).write_text(text + "\n")
    if not any(r["cost"] for r in results):
        sys.exit("no agent call was billed: the eval did not really run")


if __name__ == "__main__":
    main(sys.argv[1:])
