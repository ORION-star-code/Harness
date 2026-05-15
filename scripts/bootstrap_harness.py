#!/usr/bin/env python3
"""Create an agent-ready harness scaffold for a project."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path


ALLOWED_STATES = {"not_started", "active", "blocked", "passing"}


VALIDATE_SCRIPT = r'''#!/usr/bin/env python3
"""Validate the lightweight project harness."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ALLOWED_STATES = {"not_started", "active", "blocked", "passing"}


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = []

    entry_exists = (root / "AGENTS.md").exists() or (root / "CLAUDE.md").exists()
    if not entry_exists:
        errors.append("Missing AGENTS.md or CLAUDE.md. Add an agent landing page with commands and rules.")

    for relative in ["PROGRESS.md", "DECISIONS.md", "docs/features.json", "docs/QUALITY.md"]:
        if not (root / relative).exists():
            errors.append(f"Missing {relative}. Create it so a fresh agent can continue safely.")

    features_path = root / "docs" / "features.json"
    if features_path.exists():
        try:
            data = json.loads(features_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"docs/features.json is not valid JSON: {exc}")
        else:
            features = data.get("features")
            if not isinstance(features, list):
                errors.append("docs/features.json must contain a 'features' list.")
            elif len(features) < 3:
                errors.append("docs/features.json should contain at least three feature or work items.")
            else:
                active_count = 0
                seen_ids = set()
                for index, item in enumerate(features, 1):
                    prefix = f"features[{index}]"
                    if not isinstance(item, dict):
                        errors.append(f"{prefix} must be an object.")
                        continue
                    for key in ["id", "behavior", "verification", "state", "evidence"]:
                        if key not in item:
                            errors.append(f"{prefix} missing required key '{key}'.")
                    state = item.get("state")
                    if state not in ALLOWED_STATES:
                        errors.append(f"{prefix}.state must be one of {sorted(ALLOWED_STATES)}.")
                    if state == "active":
                        active_count += 1
                    feature_id = item.get("id")
                    if feature_id in seen_ids:
                        errors.append(f"Duplicate feature id: {feature_id}")
                    seen_ids.add(feature_id)
                    if "TODO" in str(item.get("behavior", "")).upper():
                        errors.append(f"{prefix}.behavior still contains TODO placeholder text.")
                    if "TODO" in str(item.get("verification", "")).upper():
                        errors.append(f"{prefix}.verification still contains TODO placeholder text.")
                if active_count > 1:
                    errors.append(f"WIP=1 violation: {active_count} features are active.")

    if errors:
        print("Harness validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Harness validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bootstrap a project harness.")
    parser.add_argument("--project-root", default=".", help="Target project root.")
    parser.add_argument("--project-name", help="Human-readable project name.")
    parser.add_argument("--purpose", default="TODO: describe the project purpose in one sentence.")
    parser.add_argument("--stack", action="append", default=[], help="Stack entry, repeat as needed.")
    parser.add_argument(
        "--feature",
        action="append",
        default=[],
        help="Feature as ID|behavior|verification or ID|behavior|verification|state|evidence.",
    )
    parser.add_argument("--entry-file", choices=["AGENTS.md", "CLAUDE.md"], default="AGENTS.md")
    parser.add_argument("--force", action="store_true", help="Overwrite existing scaffold files.")
    parser.add_argument("--no-makefile", action="store_true", help="Do not create a Makefile.")
    return parser.parse_args()


def safe_project_name(root: Path, provided: str | None) -> str:
    if provided:
        return provided.strip()
    return root.resolve().name or "Project"


def parse_features(values: list[str]) -> list[dict[str, str]]:
    features: list[dict[str, str]] = []
    for index, value in enumerate(values, 1):
        parts = [part.strip() for part in value.split("|")]
        if len(parts) not in (3, 5):
            raise SystemExit(
                f"Invalid --feature #{index}. Use ID|behavior|verification or ID|behavior|verification|state|evidence."
            )
        feature_id, behavior, verification = parts[:3]
        state = parts[3] if len(parts) == 5 else "not_started"
        evidence = parts[4] if len(parts) == 5 else ""
        if state not in ALLOWED_STATES:
            raise SystemExit(f"Invalid state for {feature_id}: {state}. Allowed: {sorted(ALLOWED_STATES)}")
        features.append(
            {
                "id": feature_id,
                "behavior": behavior,
                "verification": verification,
                "state": state,
                "evidence": evidence,
            }
        )

    if not features:
        features = [
            {
                "id": "F01",
                "behavior": "TODO: replace with the first user-visible behavior",
                "verification": "TODO: replace with an executable verification command",
                "state": "not_started",
                "evidence": "",
            },
            {
                "id": "F02",
                "behavior": "TODO: replace with the second user-visible behavior",
                "verification": "TODO: replace with an executable verification command",
                "state": "not_started",
                "evidence": "",
            },
            {
                "id": "F03",
                "behavior": "TODO: replace with the third user-visible behavior",
                "verification": "TODO: replace with an executable verification command",
                "state": "not_started",
                "evidence": "",
            },
        ]
    return features


def write_text(path: Path, content: str, force: bool, created: list[str], skipped: list[str]) -> None:
    if path.exists() and not force:
        skipped.append(str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    created.append(str(path))


def make_commands() -> dict[str, str]:
    return {
        "setup": "make setup",
        "dev": "make dev",
        "test": "make test",
        "lint": "make lint",
        "check": "make check",
    }


def render_agents(project_name: str, purpose: str, stack: list[str], entry_file: str) -> str:
    stack_lines = "\n".join(f"- {item}" for item in stack) if stack else "- TODO: record runtime, framework, database, and key versions"
    commands = make_commands()
    return f"""# {project_name}

## Project Purpose
{purpose}

## Stack
{stack_lines}

## Standard Commands
- Setup: `{commands["setup"]}`
- Dev server: `{commands["dev"]}`
- Test: `{commands["test"]}`
- Lint/static checks: `{commands["lint"]}`
- Complete validation: `{commands["check"]}`

## Hard Rules
- Keep WIP=1. Only one feature in `docs/features.json` may be `active`.
- A feature is `passing` only after its `verification` command succeeds.
- Update `PROGRESS.md` before ending a session.
- Record durable design choices in `DECISIONS.md`.
- Keep module-specific rules close to the module code.
- Do not start refactors or extra features until current validation evidence is recorded.

## Session Start
1. Read `PROGRESS.md`.
2. Read `DECISIONS.md`.
3. Read `docs/features.json`.
4. Run `{commands["check"]}` when practical.
5. Continue from the first `active` item, or choose one `not_started` item and mark only that item active.

## Session End
1. Update `PROGRESS.md`.
2. Update feature state and evidence in `docs/features.json`.
3. Run `{commands["check"]}` or record the exact blocker.
4. Leave clear next steps.

## Validation Levels
1. Syntax/static checks.
2. Unit tests.
3. Integration tests.
4. End-to-end or runtime checks for cross-component behavior.

## References
- `docs/features.json`: single source of truth for planned behavior.
- `docs/QUALITY.md`: quality and cleanup priorities.
- `docs/SPRINT_CONTRACT.md`: active task scope and acceptance criteria.
- `harness/validate.py`: mechanical harness checks.
"""


def render_progress(project_name: str) -> str:
    today = date.today().isoformat()
    return f"""# Project Progress

## Current Status
- Project: {project_name}
- Latest checkpoint: none yet
- Last validation: not run yet
- Current WIP: none

## Completed
- [x] Harness scaffold created on {today}

## In Progress
- [ ] Replace scaffold placeholders with project-specific setup, commands, tests, and features

## Blocked
- None recorded

## Next Steps
1. Confirm the stack and project-specific startup command.
2. Replace placeholder feature items with real behavior and verification commands.
3. Add at least one smoke test and run the complete validation command.
"""


def render_decisions(project_name: str, stack: list[str]) -> str:
    today = date.today().isoformat()
    stack_text = ", ".join(stack) if stack else "to be confirmed"
    return f"""# Design Decisions

## {today}: Create a harness-first scaffold
- Decision: Initialize {project_name} with an agent-ready harness before feature work.
- Reason: Fresh agent sessions need durable context, validation commands, progress state, and task boundaries.
- Rejected alternatives: Start coding features from an empty directory without a documented bootstrap contract.
- Constraints: Keep WIP=1, define executable completion evidence, and keep project knowledge in versioned files.

## {today}: Initial stack
- Decision: {stack_text}
- Reason: Selected during project bootstrap; update this entry if the stack changes.
- Rejected alternatives: Not recorded yet.
- Constraints: Setup, dev, test, lint, and check commands must remain accurate.
"""


def render_features(features: list[dict[str, str]]) -> str:
    data = {
        "schema_version": 1,
        "rules": {
            "wip_limit": 1,
            "allowed_states": sorted(ALLOWED_STATES),
            "passing_requires": "The verification command succeeds and evidence is recorded.",
        },
        "features": features,
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def render_quality(project_name: str) -> str:
    return f"""# Quality Notes

## {project_name} Bootstrap (Quality: C)
- Verification passed: not yet
- Agent understandable: partial, pending real feature inventory and command replacement
- Test stability: unknown
- Architecture boundaries: pending
- Code conventions: pending

## Cleanup Priorities
1. Replace all TODO placeholders before starting feature work.
2. Add module-level architecture or constraint docs when boundaries become non-obvious.
3. Promote repeated review feedback into automated checks.
"""


def render_sprint_contract(project_name: str) -> str:
    return f"""# Sprint Contract: Bootstrap {project_name}

## Scope
- Establish agent landing page, progress, decisions, feature inventory, validation, and quality notes.
- Add real setup, dev, test, lint, and check commands for the chosen stack.
- Add at least one smoke test.

## Verification Standards
- `python harness/validate.py` passes.
- Complete repo validation command passes, or blockers are written in `PROGRESS.md`.
- A fresh agent can answer how to run, how to test, and what to do next from repository files alone.

## Exclusions
- Business feature implementation beyond smoke tests.
- Large refactors unrelated to bootstrap readiness.
"""


def render_makefile() -> str:
    return """PYTHON ?= python

.PHONY: setup dev test lint harness-check check

setup:
\t@echo "TODO: replace with project-specific dependency installation"

dev:
\t@echo "TODO: replace with project-specific startup command"

test:
\t$(PYTHON) -m unittest discover -s tests

lint:
\t$(PYTHON) -m py_compile harness/validate.py

harness-check:
\t$(PYTHON) harness/validate.py

check: lint test harness-check
"""


def render_smoke_test() -> str:
    return """import json
import unittest
from pathlib import Path


class HarnessBootstrapTest(unittest.TestCase):
    def test_feature_inventory_exists(self):
        root = Path(__file__).resolve().parents[1]
        data = json.loads((root / "docs" / "features.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["features"]), 3)


if __name__ == "__main__":
    unittest.main()
"""


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    project_name = safe_project_name(root, args.project_name)
    features = parse_features(args.feature)
    created: list[str] = []
    skipped: list[str] = []

    write_text(root / args.entry_file, render_agents(project_name, args.purpose, args.stack, args.entry_file), args.force, created, skipped)
    write_text(root / "PROGRESS.md", render_progress(project_name), args.force, created, skipped)
    write_text(root / "DECISIONS.md", render_decisions(project_name, args.stack), args.force, created, skipped)
    write_text(root / "docs" / "features.json", render_features(features), args.force, created, skipped)
    write_text(root / "docs" / "QUALITY.md", render_quality(project_name), args.force, created, skipped)
    write_text(root / "docs" / "SPRINT_CONTRACT.md", render_sprint_contract(project_name), args.force, created, skipped)
    write_text(root / "harness" / "validate.py", VALIDATE_SCRIPT, args.force, created, skipped)
    write_text(root / "tests" / "test_bootstrap.py", render_smoke_test(), args.force, created, skipped)
    if not args.no_makefile:
        write_text(root / "Makefile", render_makefile(), args.force, created, skipped)

    print(f"Harness scaffold target: {root}")
    if created:
        print("Created/updated:")
        for path in created:
            print(f"- {path}")
    if skipped:
        print("Skipped existing files (rerun with --force to overwrite):")
        for path in skipped:
            print(f"- {path}")
    print("Next: replace TODO commands/features, then run `python harness/validate.py` and the full repo check.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
