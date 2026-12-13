"""Cost tracking and run log for the shell glue. Log: JSON lines in $RUNNER_TEMP/runlog.jsonl.

Usage: python -m factory.cost record <stage> <claude.json> | total | render
"""
import json
import os
import sys


def _path():
    d = os.environ.get("RUNNER_TEMP")
    return os.path.join(d, "runlog.jsonl") if d else None


def append(**row):
    p = _path()
    if p:  # no-op outside a workflow run
        with open(p, "a") as f:
            f.write(json.dumps(row) + "\n")


def rows():
    p = _path()
    if not p or not os.path.exists(p):
        return []
    with open(p) as f:
        return [json.loads(line) for line in f if line.strip()]


def total():
    return sum(r.get("cost", 0.0) for r in rows() if r["type"] == "agent")


def render():
    out = [f"**Assembly Line used ${total():.2f} of Claude usage**", ""]
    out += ["| step | detail | cost |", "|---|---|---|"]
    for r in rows():
        if r["type"] == "agent":
            out.append(f"| agent: {r['stage']} | | ${r['cost']:.2f} |")
        else:
            why = f" - {r['reason']}" if r.get("reason") else ""
            verdicts = f" verdicts={r['verdicts']}" if r.get("verdicts") else ""
            what = f"{r['kind']} (tier {r['tier']}){verdicts}{why}"
            out.append(f"| decide: {r['stage']} | {what} | |")
    out.append(f"| **total** | | **${total():.2f}** |")
    return "\n".join(out)


def record(stage, json_file):
    """Log one claude call's cost and print its text result."""
    try:
        with open(json_file) as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    append(type="agent", stage=stage, cost=float(d.get("total_cost_usd") or 0.0))
    print(d.get("result", ""))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "record":
        record(sys.argv[2], sys.argv[3])
    elif cmd == "total":
        print(f"{total():.4f}")
    elif cmd == "render":
        print(render())
