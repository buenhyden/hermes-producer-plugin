---
title: "Extend the delivery guard and repair the release body"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0072"
initial_authorization: "SPEC-0072-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Extend the delivery guard and repair the release body

## 문서 개요

### 목적과 독자

This Spec closes the gaps that the check of the agent surface found: a Git delivery guard that some sessions never run, and a release preparation that always fails.

### 책임과 적용 범위

Platform Engineer owns the scripts and their checks, and Governance Architect the policy text and the Claude hook settings, under the user's instruction received on 2026-12-22.

## 내용 계약

### 입력과 전제

Follows PR #41 (`8ab7076`). Locked `producer/` files, `source-lock.json`, permission rules and existing tags stay unchanged.

### 본문과 규칙

#### Overview

##### Goal

Apply the two Git delivery limits in every shell tool that Claude can use and in the Antigravity adapter, and let the release workflow build its PR body again.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, AI agents, and the release producer.

#### Scope

##### In Scope

- `.claude/hooks/git-delivery-guard.py`, its matcher in `.claude/settings.json` and the check of that matcher.
- `scripts/harness/antigravity-hook-adapter.py`.
- `scripts/lib/release_pr_body.py` and one word of the PR template, with the four tests that SPEC-0069 skipped.
- The wording on a hand-made tag in the CI/CD Workflow and Versioning, the limits in Provider Support, and one note in `scripts/AGENTS.md`.
- One path form in `test_bootstrap_transition`.

##### Out of Scope

- A native Antigravity `hooks.json`, and any new permission rule.
- A guard for Codex.
- Text changes to `CLAUDE.md` files.

#### Behavior Contract

##### Inputs and Outputs

- A push that reaches `main` or `dev`, or a forced merge, is denied when it arrives in a plain form through the Bash or the PowerShell tool, also as `git.exe` or `gh.exe`. Provider Support lists the forms that the guard does not read.
- The Antigravity adapter gives the same answer as the Claude guard, and still denies a force push.
- The renderer returns a body for the current PR template.

##### Failure Behavior

A guard failure on a line that holds a push or a merge asks. A PR template without an expected text stops the renderer.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The delivery limits hold in the guard, its settings and the Antigravity adapter | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The release body renders from the current template | Worktree repository | Local repository | Before commit | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The policy texts on tags, hooks and script support agree with the settings and with Approval Boundaries | REQ-0001-FR-0003 |
| AC-0002 | The two delivery limits hold for the plain forms in Bash, PowerShell and the Antigravity adapter | REQ-0001-FR-0003 |
| AC-0003 | The release PR body renders from the current PR template, and no test for it is skipped | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |
| V-002 | AC-0002 | The guard, adapter and runtime contract modules pass on Linux | Contract tests | [Owning Task](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |
| V-003 | AC-0003 | The delivery workflow module passes with its four body tests | Contract tests | [Owning Task](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Repairs the defect that the review of SPEC-0069 found in its AC-0002.

## 적용과 확인

### 적용 방법

Execute WU1 to WU3 of the [plan](plan.md) and record evidence in [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md).

### 확인 기준

CHK-001 to CHK-003 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
