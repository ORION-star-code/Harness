---
name: harness-project-bootstrap
description: Create or repair an agent-ready initial project scaffold based on Harness Engineering principles. Use when Codex needs to bootstrap a new repository, add AGENTS.md or CLAUDE.md, define startup/test/check commands, create PROGRESS.md, DECISIONS.md, feature inventory, WIP=1 task boundaries, validation gates, observability notes, or clean handoff rules before feature work begins.
---

# Harness Project Bootstrap

## Purpose

Use this skill to make a repository immediately usable by a fresh coding agent. The first pass is an initialization phase: create the project skeleton, harness documents, executable validation path, task inventory, and handoff state before doing business feature implementation.

For the full design notes from the source document, read `references/harness_framework.md` when deciding what to include or how strict the scaffold should be.

## Workflow

1. Identify the target project root, project purpose, stack, and at least three initial feature or work items. If the user did not name a stack, choose the smallest conventional stack that fits the request and record the decision in `DECISIONS.md`.
2. Run `scripts/bootstrap_harness.py` to create harness files:

```bash
python scripts/bootstrap_harness.py --project-root /path/to/project --project-name "Project Name" --purpose "One sentence purpose" --stack "Python 3.11, FastAPI, PostgreSQL" --feature "F01|POST /api/items creates an item|pytest tests/test_items.py -q" --feature "F02|GET /api/items lists items|pytest tests/test_items.py -q" --feature "F03|make check completes successfully|make check"
```

3. Add or generate the actual stack-specific project files. Replace placeholder commands with real commands that can run on a clean checkout.
4. Ensure the repository has a self-checking path:
   - setup command
   - dev or startup command
   - test command with at least one passing smoke test
   - lint or static check command when practical
   - complete `check` command that includes the required layers
5. Calibrate the feature inventory so each item has a behavior, verification command, state, and evidence field. Keep active work to WIP=1.
6. Run the complete validation command. Do not declare the scaffold complete until validation passes or blockers are recorded in `PROGRESS.md`.
7. Update `PROGRESS.md` and `DECISIONS.md` before ending the session. Commit only if the user asked for git work or the current task includes creating a checkpoint.

## Required Scaffold

Create or preserve these files unless the target repo has equivalent local conventions:

- `AGENTS.md` or `CLAUDE.md`: landing page for agents with overview, stack, commands, hard rules, session start/end workflow, and validation levels.
- `PROGRESS.md`: current state, completed work, active work, blockers, next steps, and last validation result.
- `DECISIONS.md`: dated decisions with reason, rejected alternatives, and constraints.
- `docs/features.json`: single source of truth for planned behavior. Each item is `(behavior, verification, state, evidence)`.
- `docs/QUALITY.md`: module quality notes and cleanup priorities.
- `docs/SPRINT_CONTRACT.md`: scope, verification standards, and exclusions for the active task.
- `harness/validate.py`: lightweight mechanical checks for required files, feature inventory shape, state values, and WIP=1.
- `Makefile` or equivalent package scripts: standardized `setup`, `dev`, `test`, `lint`, and `check` entrypoints.

## Harness Rules

- Keep knowledge close to code. Put module rules in local module docs instead of one giant global document.
- Keep `AGENTS.md` concise. It should answer: what is this system, how is it organized, how does it run, how is it verified, and what is the current status?
- Externalize state. A new agent should not need hidden conversation context to continue.
- Do one task at a time. A feature can move to `passing` only after its verification command succeeds.
- Use completion evidence, not confidence. "Looks done" is not a valid state transition.
- Include at least one end-to-end or integrated check for cross-component work.
- Make failure messages actionable: what failed, why it matters, and how to fix it.
- End every session cleanly: build/check status known, progress recorded, no stale temporary artifacts, and startup path still valid.

## Validation

After creating or updating this skill's output, run the generated harness validator in the target repo:

```bash
python harness/validate.py
```

Then run the repo's complete verification command, usually:

```bash
make check
```

If validation cannot pass yet, record the exact blocker and next step in `PROGRESS.md` instead of silently leaving an ambiguous state.
