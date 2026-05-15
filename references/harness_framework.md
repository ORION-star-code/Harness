# Harness Engineering Reference

This reference condenses the provided Harness Engineering document into rules for project bootstrapping. Load it when creating, repairing, or reviewing an initial agent-ready project framework.

## Five Subsystems

1. Instruction subsystem: create `AGENTS.md` or `CLAUDE.md` with project purpose, stack and versions, allowed commands, hard constraints, and links to deeper docs.
2. Tool subsystem: make the required tool access explicit and keep permissions minimal.
3. Environment subsystem: make the environment self-describing with dependency locks, runtime version files, Docker/devcontainer when useful, and reproducible setup commands.
4. State subsystem: maintain `PROGRESS.md` for completed work, active work, blockers, next steps, and latest validation state.
5. Feedback subsystem: put explicit validation commands in the agent landing page. The complete check should include tests, static checks, lint, and end-to-end checks when work crosses component boundaries.

## Four Repository Principles

- Knowledge close to code: module-specific constraints live beside that module, such as `src/api/ARCHITECTURE.md` or `src/db/CONSTRAINTS.md`.
- Standard landing file: `AGENTS.md` or `CLAUDE.md` should let a fresh agent answer what the project is, how to run it, and how to verify it in roughly 50 to 100 lines.
- Minimal but complete: keep only rules with a clear decision-making use case. Every cold-start question must still have an answer.
- Update with code: documentation changes should travel with code changes, and CI should remind maintainers when docs may be stale.

## Baseline Layout

```text
project/
  AGENTS.md
  PROGRESS.md
  DECISIONS.md
  Makefile
  docs/
    features.json
    QUALITY.md
    SPRINT_CONTRACT.md
  harness/
    validate.py
  src/
  tests/
```

Add module-level docs where the architecture needs hard boundaries:

```text
src/api/ARCHITECTURE.md
src/db/CONSTRAINTS.md
```

## Initialization Contract

Treat initialization as its own phase. Do not start feature implementation until the repo has:

- runnable environment
- installed or lockable dependencies
- at least one passing smoke test
- standardized setup, dev, test, lint, and check commands
- explicit progress and decision records
- a task or feature inventory with at least three work items
- a clean checkpoint if git work is in scope

Cold-start acceptance checklist:

- `make setup` works from a clean checkout, or the equivalent setup command is documented.
- `make test` has at least one passing test.
- a fresh agent can read the repo and answer how to run and how to verify it.
- feature inventory exists and contains at least three items.
- current status and next steps are written in `PROGRESS.md`.

## Session Continuity

Start every session by reading:

1. `PROGRESS.md`
2. `DECISIONS.md`
3. `docs/features.json`
4. `AGENTS.md` or `CLAUDE.md`

Then run the repo's complete validation command if practical.

End every session by:

1. updating `PROGRESS.md`
2. updating `DECISIONS.md` if a durable decision changed
3. updating feature states and evidence
4. running validation or recording the blocker
5. leaving clear next steps

## Feature Inventory Rules

The feature inventory is a harness primitive, not an optional note. It is the single source of truth for what should be built.

Each feature item must include:

- `id`: stable feature id, such as `F01`
- `behavior`: externally visible behavior
- `verification`: executable command that proves the behavior
- `state`: one of `not_started`, `active`, `blocked`, `passing`
- `evidence`: commit, log, test output, or reason for current state

State transitions are controlled by verification:

- only one item may be `active`
- `active` can become `passing` only after the verification command succeeds
- `passing` should not be edited casually
- new work should not start while another item is `active`

## Completion Definition

Completion is objective evidence, not the agent's confidence.

Use layered validation:

1. syntax and static checks
2. unit tests
3. integration tests
4. end-to-end or runtime checks for cross-component behavior

For every failed check, write error messages that include:

- what failed
- why it matters
- how to fix or where to inspect next

## Observability

Design two layers:

- runtime observability: logs, process status, health checks, traces, critical path execution, resource use, and errors
- process observability: sprint contract, acceptance criteria, scoring rubric, progress trail, and feature evidence

For larger projects, create a sprint contract before coding:

```markdown
# Sprint Contract: Feature Name

## Scope
- ...

## Verification Standards
- ...

## Exclusions
- ...
```

Use a quality rubric when evaluating outputs:

```markdown
| Dimension | A | B | C | D |
| --- | --- | --- | --- | --- |
| Correctness | all checks pass | main path passes | partial pass | compile/runtime failure |
| Architecture | fully compliant | minor drift | major drift | hard violation |
| Tests | main and edge paths | main path only | skeleton only | no tests |
```

## Clean Exit

A session is not complete unless:

- build or complete check status is known
- tests are passing or blockers are written down
- feature inventory is updated
- progress is updated
- no stale debug artifacts remain
- standard startup path still works or blocker is recorded

Use immediate cleanup at the end of each session and periodic cleanup for accumulated structural drift.
