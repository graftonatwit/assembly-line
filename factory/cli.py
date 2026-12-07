"""Glue: read git diff facts for a branch, feed decide(), print the action as JSON."""
import argparse
import json
import os
import subprocess

from factory.cost import append
from factory.decide import StageResult, decide, risk_tier


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_facts(base):
    paths, lines = [], 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, removed, path = row.split("\t", 2)
        paths.append(path)
        lines += int(added if added.isdigit() else 0) + int(removed if removed.isdigit() else 0)
    return paths, lines


def parse_spec(text):
    """Return (predicted paths, has open questions) from the spec agent's markdown."""
    paths, open_q, section = [], False, ""
    for line in text.splitlines():
        t = line.strip()
        if t.startswith("## "):
            section = t[3:].strip().lower()
        elif section == "predicted files" and t.startswith("- "):
            paths.append(t[2:].strip().strip("`"))
        elif section == "open questions" and t and t.strip(".*- ").lower() != "none":
            open_q = True
    return paths, open_q


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage")
    p.add_argument("--base", default="origin/" + os.environ.get("BASE", "main"))
    p.add_argument("--ci", choices=["green", "red"], default="red")
    p.add_argument("--verdict", action="append", default=[])
    p.add_argument("--llm-tier")
    p.add_argument("--retries", type=int, default=0)
    p.add_argument("--cost", type=float, default=0.0)
    p.add_argument("--spec", help="spec markdown file (spec stage)")
    a = p.parse_args()
    open_q = False
    if a.spec:
        paths, open_q = parse_spec(open(a.spec).read())
        lines = 0  # ponytail: predicted size unknown, tier from file count and paths only
    else:
        paths, lines = diff_facts(a.base)
    # ponytail: coverage delta not measured yet, always 0.
    r = StageResult(
        a.stage, paths, lines, 0.0, a.ci == "green", a.verdict, a.llm_tier, open_q, a.retries,
        a.cost,
    )
    action = decide(r)
    tier = risk_tier(r)
    append(type="decide", stage=a.stage, kind=action.kind, tier=tier,
           reason=action.reason, verdicts=a.verdict)
    print(json.dumps({**action.__dict__, "tier": tier}))


if __name__ == "__main__":
    main()
