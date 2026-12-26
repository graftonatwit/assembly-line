# Assembly Line roadmap

Chosen on 2026-12-26. Goal: a workflow that holds up on longer, real coding projects and is simple
to use.

## Phase 1: safe and measurable

- [ ] Pass the human's answers to the spec's open questions on to the builder. Today, `spec-ok`
      reuses only the spec comment (`run.yml`).
- [ ] Lock down the builder. It runs tests it wrote while `GH_TOKEN` and the Claude token are in
      the job's environment.
- [ ] Eval suite: a fixed set of harder tasks, scored on pass rate and cost.

## Phase 2: easier to use

- [ ] One settings file per repo (check command, limits, risk rules).
- [ ] Looser risk rules, set in that file (size limits, dependency files).
- [ ] One label to start; reply `go` or your answers to approve.
- [ ] Comment on a PR and the builder revises that branch.
- [ ] One `al` command: set up, health check, start work, status.

## Phase 3: longer projects

- [ ] Planning on the Mac: `grill-me`, `to-spec`, `to-tickets`, with blocking links between issues.
- [ ] Project memory: notes that each run reads first and updates after.
- [ ] An agreed "done" list in each spec, passed or failed item by item in review.
- [ ] Builder follows `tdd`; reviewers follow `code-review` (standards and spec).
- [ ] `retro` after runs, proposing checks and rules to approve.

## Phase 4: see it work

- [ ] A reviewer that runs the app and clicks through it.
- [ ] Local web dashboard: what needs you, what is running, what is queued, and cost.

## Not chosen for now

Bigger run budget, auto-running the queue, running the pipeline locally, a test run before
building, reviewer tuning, model per stage, full agent traces, one status comment, `wayfinder`,
`diagnosing-bugs`.

## Notes

- Without auto-run, you start each planned issue yourself, in blocking order.
- Matt Pocock's skills are set to run only when a person calls them, so the pipeline needs their
  instructions built into its own prompts. Check the licence before copying any text.
- The pipeline will not merge changes to `factory/` or workflows, so this work is done by hand.

## Research

- https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- https://www.anthropic.com/engineering/harness-design-long-running-apps
