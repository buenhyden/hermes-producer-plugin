# AGENTS.md

> Common agent entrypoint for every provider.

`hermes-producer-plugin` is a native Windows Hermes research-report Producer; the inherited workspace tools support its governed development and validation.

## Scope

### Allowed Scope

This router covers the whole repository for every provider. The selected canonical role, the owning Spec Task and approval boundaries set who may write and where.

#### Non-goals

This router states no policy of its own; policy meaning, procedures and provider differences stay with the owners under Instruction Precedence.

### Instruction Precedence

- Load [bootstrap](.agents/governance/bootstrap.md), check [approval boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md), and select a [canonical role](.agents/roles/README.md).
- Resolve document identity and forms through the Stage 99 registry (`docs/99.templates/registry.json`).
- Select an applicable procedure from the [common Skill catalog](.agents/skills/README.md) and read its linked `SKILL.md` before using it; bootstrap keeps this reading separate from native Skill invocation.
- Provider differences, including native delegation syntax, live in the [Claude surface](.claude/README.md) and the [Codex surface](.codex/README.md).
- Precedence and edition: the current user instruction and applicable repository instructions govern; Stage 00 owns policy and Stage 99 owns forms ([Standards](docs/00.workspace/01.project/0001-standards.md#1-authority-and-precedence)). A source's current edition is its front matter `version`; a Registry form is bound by its `contract_version`.

## Workflow

### Intake

Obligations here are pointers to the sources above and the closest folder `AGENTS.md`.

### Execution

- Work only inside the owning Spec Task's scope.
- Before working inside a folder, read the closest folder `AGENTS.md` on its path when one exists; it names that folder's owning role, procedure and provider projections.

## Boundaries

### Authority

Approval boundaries state when a protected operation stops for new authorization, and postflight states what blocks completion. On a conflict or failure, stop only the affected mutation, record the blocker, current evidence, required authority and recovery trigger in the owning Task, and recover by reverting through a new commit or PR.

### Secrets and External Effects

A state-changing action outside the approved scope stops for user approval; a passing check never authorizes it.

## Verification

### Checks

Run from the repository root in the environment [Environment Readiness](docs/00.workspace/05.environment/0001-environment-readiness.md) prepares. At commit, the installed pre-commit hook runs the changed-path selection of `scripts/validation/cli.py` with `--profile changed --base HEAD --stage commit`; run it directly, as `bash scripts/ws.sh validate --profile changed --base HEAD --stage commit`, only where `bash scripts/ws.sh setup` reports that hook inactive, not again before a hooked commit; at a final handoff with unresolved impact, `bash scripts/ws.sh validate`. Exit 0 passes; any other exit or `NOT_RUN` is a failure that blocks completion under [postflight](docs/00.workspace/04.quality/0004-postflight.md). Folder routers add their folder's commands under the same rule.

### Reporting

Record actual results, checks not run and acceptance in the owning Spec Task, as postflight requires.

#### Handoff

The owning Spec Task alone records status, blockers, approvals and evidence; memory, chat and summaries never replace it.
