"""Factory policy core: map one stage result to the next action.

Pure: no LLM or GitHub calls. Workflows feed it facts and act on the answer.
Retry (#7), spec gate (#6) and cost cap (#9) extend this module later.
"""
import os
from dataclasses import dataclass, field
from fnmatch import fnmatch

TIERS = ["low", "medium", "high"]
ROLES = {
    "low": ["general"],
    "medium": ["correctness", "security"],
    "high": ["correctness", "security", "tests"],
}
REVIEWERS = {t: len(r) for t, r in ROLES.items()}

# Always escalate: the factory must not edit its own guardrails or supply chain.
FORBIDDEN = [
    ".github/workflows/*", "*CODEOWNERS", ".env*", "*/.env*", "secrets/*",
    "*/secrets/*", "requirements*.txt", "pyproject.toml", "package.json",
    "*.lock", "*-lock.json", "*lock.yaml", "factory/*", "ruff.toml",
] + os.environ.get("AL_FORBIDDEN", "").split()  # per-repo extras from the caller workflow
SENSITIVE = ["*auth*", "*migrations*", "*.github/*"] + os.environ.get("AL_SENSITIVE", "").split()

# ponytail: fixed thresholds, tune after the 10-issue acceptance run (#10).
MAX_COST_USD = 5.0  # per workflow run, checked at each decision
MAX_RETRIES = 2  # CI failures and reviewer rejections share this budget
LOW_MAX_LINES, LOW_MAX_FILES = 50, 3
HIGH_MIN_LINES, HIGH_MIN_FILES = 301, 11


@dataclass
class StageResult:
    stage: str  # "spec" | "ci" | "review"
    paths: list[str]
    lines_changed: int = 0
    coverage_delta: float = 0.0
    ci_green: bool = False
    verdicts: list[str] = field(default_factory=list)  # "approve" | "reject"
    llm_tier: str | None = None  # LLM opinion; can only raise the tier
    open_questions: bool = False  # spec agent flagged ambiguity
    retries: int = 0  # builder retries already used
    cost_usd: float = 0.0  # spend so far this run


@dataclass
class Action:
    kind: str  # "build" | "pause_spec" | "review" | "retry" | "merge" | "needs_human"
    reason: str = ""
    reviewers: int = 0
    roles: list[str] = field(default_factory=list)


def _match(path, patterns):
    return any(fnmatch(path, p) for p in patterns)


def risk_tier(r: StageResult) -> str:
    files = len(r.paths)
    if (r.lines_changed >= HIGH_MIN_LINES or files >= HIGH_MIN_FILES
            or any(_match(p, SENSITIVE) for p in r.paths)):
        tier = "high"
    elif (r.lines_changed > LOW_MAX_LINES or files > LOW_MAX_FILES
            or r.coverage_delta < 0):
        tier = "medium"
    else:
        tier = "low"
    if r.llm_tier in TIERS:
        tier = max(tier, r.llm_tier, key=TIERS.index)
    return tier


def _retry_or_escalate(r: StageResult, why: str) -> Action:
    if r.retries < MAX_RETRIES:
        return Action("retry", why)
    return Action("needs_human", f"{why}; retry cap ({MAX_RETRIES}) reached")


def decide(r: StageResult) -> Action:
    bad = [p for p in r.paths if _match(p, FORBIDDEN)]
    if bad:
        return Action("needs_human", f"forbidden paths touched: {', '.join(bad)}")
    if r.cost_usd > MAX_COST_USD:
        return Action(
            "needs_human", f"run cost ${r.cost_usd:.2f} exceeds ${MAX_COST_USD:.2f} cap"
        )
    tier = risk_tier(r)
    if r.stage == "spec":
        if r.open_questions:
            return Action("pause_spec", "spec has open questions")
        if tier != "low":
            return Action("pause_spec", f"spec predicts {tier} risk")
        return Action("build")
    if r.stage == "ci":
        if not r.ci_green:
            return _retry_or_escalate(r, "CI failed")
        return Action("review", reviewers=REVIEWERS[tier], roles=ROLES[tier])
    if r.stage == "review":
        if not r.ci_green:
            return Action("needs_human", "CI not green at review")
        if "reject" in r.verdicts:
            return _retry_or_escalate(r, "reviewer requested changes")
        if len(r.verdicts) < REVIEWERS[tier] or any(v != "approve" for v in r.verdicts):
            return Action("needs_human", f"reviews incomplete or rejected: {r.verdicts}")
        if tier != "low":
            return Action("needs_human", f"{tier} risk requires human approval")
        return Action("merge")
    return Action("needs_human", f"unknown stage: {r.stage}")
