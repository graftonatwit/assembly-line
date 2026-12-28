# Assembly Line

A GitHub Actions pipeline that turns a labeled issue into a reviewed PR using Claude Code agents:
spec, spec gate, builder, checks, reviewers, then merge or `needs-human`.
Other repos use it through `install.sh`.

## Commands

Same checks as CI (Python 3.11, venv in `.venv/`):

```bash
.venv/bin/ruff check .
```

```bash
.venv/bin/python -m unittest discover -s tests -t .
```

Tests use `unittest`, not pytest. Ruff line length is 100.

## Layout

- `factory/decide.py`: all policy (risk tiers, reviewer roles, retry and cost caps, forbidden and
  sensitive paths). Pure functions, no LLM or GitHub calls. Put new rules here, with tests.
- `factory/cli.py`: reads the git diff or the spec, calls `decide()`, prints the action as JSON.
- `factory/cost.py`: per-run cost log and the run-log comment.
- `factory/agent.sh`: runs one `claude -p` call and records its cost.
- `factory/gate.sh`: the loop of checks, reviewers and builder retries.
- `.github/workflows/run.yml`: the reusable pipeline. `factory.yml` is this repo's own caller.
- `install.sh`: adds secrets, labels and a caller workflow to another repo.
- `app/`: a small sandbox app (`calc.py`, `stats.py`) that the pipeline builds against.

## Gotchas

- `main` is live. Installed repos call `run.yml@main`, and `run.yml` clones `factory/` at `main`
  by default, so a merge there changes every repo's next run.
- For the same reason, pipeline runs do not exercise `factory/` changes that are only on a branch.
- Caller workflows and `install.sh` depend on the `run.yml` input names and the `factory`,
  `spec-ok` and `needs-human` labels. Renaming one breaks installed repos.
- The pipeline never merges changes to its own guardrails (`FORBIDDEN` in `decide.py`), so work on
  `factory/`, workflows or `ruff.toml` is done by hand.
