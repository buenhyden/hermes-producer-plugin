---
title: "A08 selective quality gate, initial-root range, and aggregate verdict"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0055"
initial_authorization: "SPEC-0055-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A08 selective quality gate, initial-root range, and aggregate verdict

## 문서 개요

### 목적과 독자

This Spec defines the A08-QUALITY-GIT (12/19) implementation in `hermes-producer-plugin` (`main`): implementing `scripts/lib/selective_quality_gate.py` and unit tests to encode initial-root/missing-base classification, always-concluding CI aggregate semantics, content-bound evidence reuse, and risk-tiered review classification while preserving existing selective CI and Git hooks.

### 책임과 적용 범위

Platform Engineer owns `scripts/lib/selective_quality_gate.py` and its unit tests under `tests/template_contract/runtime/`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0054` (`A07-SKILLS`, `eec4cf2`). Preserves existing `.github/workflows/ci-global.yml`, `scripts/validation/validation_impact.py`, `scripts/validation/index_snapshot.py`, and `scripts/harness/git-hooks/pre-push`.

### 본문과 규칙

#### Overview

##### Goal

Deliver deterministic selective-quality helpers for parentless initial-root/tag-0/zero-before-SHA handling, always-concluding aggregate verdicts distinguishing unselected skips from required failures and runner-unassigned unavailability (`runner_id=0, steps=0`), content-bound evidence reuse keys, and risk-tier classification.

###### Owning Requirements

Apply the selective quality and Git delivery rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, CI quality workflows, and subsequent runner/cutover stages (`A09`–`A13`).

#### Scope

##### In Scope

Scope: `scripts/lib/selective_quality_gate.py`, `scripts/README.md` (`3.2.16`), `tests/template_contract/runtime/test_selective_quality_gate.py`, `SPEC-0055`, `docs/03.specs/README.md` (`8.0.20`), and `docs/99.templates/registry.json` (`SPEC = 55`).

##### Out of Scope

Excludes rewriting Git history (`Q01` excluded for derived workspace), replacing existing `ci-global.yml`, or adding redundant full-suite runs on every commit.

#### Behavior Contract

##### Inputs and Outputs

`selective_quality_gate.py` provides `classify_git_range`, `aggregate_ci_verdict`, `compute_reuse_key`, `can_reuse_evidence`, and `classify_change_risk`.

##### Failure Behavior

Fails closed on truncated diffs or unresolved base SHAs (`ERROR_TRUNCATED_OR_UNRESOLVED`), marks skipped/cancelled/missing required leaves as `FAIL`, marks `runner_id=0, steps=0` failures as `EXECUTION_UNAVAILABLE` (never `PASS`), and rejects evidence reuse on failed/cancelled prior outcomes or mismatched OS/validator/policy digests.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Selective quality gate unit tests pass | `tests/template_contract/runtime/test_selective_quality_gate.py` | Local Python | After edits | V-001 |
| CHK-002 | Script inventory and document contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `selective_quality_gate.py` passes all 5 unit/CLI tests covering initial-root/truncated ranges, aggregate verdicts, content-bound reuse, and risk tiers | REQ-0001-FR-0003 |
| AC-0002 | `scripts/README.md`, `docs/03.specs/README.md`, and `registry.json` pass `script-inventory` and `contracts` | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_selective_quality_gate.py` passes all 5 tests | Unit and CLI tests | `tests/template_contract/runtime/test_selective_quality_gate.py` |
| V-002 | AC-0002 | `workspace.py script-inventory` and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a08-quality-git.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a08-quality-git.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A08-QUALITY-GIT (12/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A08 quality git plan](plan.md) inside `.worktrees/a08-quality-git` and record observed evidence in [SPEC-0055-TSK-0001](01.tasks/tsk-0001-a08-quality-git.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for quality and Git governance. |
| implements | [Git Workflow](../../00.workspace/03.process/git-workflow.md) | Existing Git workflow policy preserved by this helper. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A08-QUALITY-GIT.md`, `D07-selective-quality-git.md`)
