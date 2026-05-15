# Harness Project Bootstrap Skill

This repository contains a Codex skill that creates or repairs an
agent-ready project scaffold based on Harness Engineering principles.

## Contents

- `SKILL.md` - skill trigger, purpose, and workflow.
- `scripts/bootstrap_harness.py` - scaffold generator.
- `agents/openai.yaml` - agent configuration notes.
- `references/harness_framework.md` - source framework reference.

## Use

Install or reference this repository as the `harness-project-bootstrap`
skill, then ask Codex to bootstrap a new project scaffold. The skill will
generate agent handoff docs, a feature inventory, validation scripts, and
standard setup/test/check commands for the target project.
