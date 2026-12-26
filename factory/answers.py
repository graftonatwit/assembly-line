"""Rebuild the approved spec from issue comments: the pipeline's spec plus the maintainer's answers.

Usage: python -m factory.answers <comments.jsonl> <owner/repo> <bot-login>
The file holds one GitHub issue comment (REST shape) per line, oldest first.
"""
import json
import subprocess
import sys

MARKER = "<!-- factory-spec -->"
HEADING = """## Answers from the maintainer
Posted after the spec. They answer its open questions and override it where they differ."""


def approved_spec(comments, bot, trusted):
    """Return the latest spec posted by `bot`, followed by later comments from trusted people.

    Anyone can comment on a public repo, so both the spec's author and each answer's author are
    checked. Raises ValueError when the pipeline has posted no spec.
    """
    specs = [
        i for i, c in enumerate(comments)
        if c["user"]["login"] == bot and (c["body"] or "").startswith(MARKER)
    ]
    if not specs:
        raise ValueError("no spec comment from the pipeline on this issue")
    last = specs[-1]
    out = comments[last]["body"].rstrip() + "\n"
    answers = [
        c["body"].strip() for c in comments[last + 1:]
        if c["user"]["type"] != "Bot" and (c["body"] or "").strip() and trusted(c["user"]["login"])
    ]
    if answers:
        out += f"\n{HEADING}\n\n" + "\n\n".join(answers) + "\n"
    return out


def can_write(repo, login):
    """Same rule as the workflow's labeler check."""
    path = f"repos/{repo}/collaborators/{login}/permission"
    r = subprocess.run(
        ["gh", "api", path, "--jq", ".permission"], capture_output=True, text=True, check=True
    )
    return r.stdout.strip() in ("admin", "write", "maintain")


def main():
    path, repo, bot = sys.argv[1:4]
    with open(path) as f:
        comments = [json.loads(line) for line in f if line.strip()]
    print(approved_spec(comments, bot, lambda login: can_write(repo, login)), end="")


if __name__ == "__main__":
    main()
