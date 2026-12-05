"""Glue: read git diff facts for a branch, feed decide(), print the action as JSON."""
import argparse
import json
import subprocess

from factory.decide import StageResult, decide


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_facts(base):
    paths, lines = [], 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, removed, path = row.split("\t", 2)
        paths.append(path)
        lines += int(added if added.isdigit() else 0) + int(removed if removed.isdigit() else 0)
    return paths, lines


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage")
    p.add_argument("--base", default="origin/main")
    p.add_argument("--ci", choices=["green", "red"], default="red")
    p.add_argument("--verdict", action="append", default=[])
    p.add_argument("--llm-tier")
    a = p.parse_args()
    paths, lines = diff_facts(a.base)
    # ponytail: coverage delta not measured yet, always 0.
    r = StageResult(a.stage, paths, lines, 0.0, a.ci == "green", a.verdict, a.llm_tier)
    print(json.dumps(decide(r).__dict__))


if __name__ == "__main__":
    main()
