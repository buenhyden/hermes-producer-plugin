---
title: "Resolve policy conflicts and derived-workspace contract tests"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-22"
layer: "specs"
artifact_id: "SPEC-0068"
initial_authorization: "SPEC-0068-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Resolve policy conflicts and derived-workspace contract tests

## 문서 개요

### 목적과 독자

This Spec settles four policy conflicts that the prompt audit found and repairs the contract tests that already failed on `main` in this derived repository.

### 책임과 적용 범위

Governance Architect owns the policy text, Platform Engineer the scripts, and QA Inspector the contract tests, under the user's decisions of 2026-12-22.

## 내용 계약

### 입력과 전제

Follows PR #37 (`051baf4`). Locked `producer/` files, `source-lock.json` and Stage 99 forms stay unchanged.

### 본문과 규칙

#### Overview

##### Goal

Give each of the four rules one meaning, and make a contract-test failure in this repository mean a real defect again.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, AI agents, and users of the session capture, analysis and memory scripts.

#### Scope

##### In Scope

- Archive retention, session record location, the release transition exception, and the tag and release delegation, with the policies, scripts and tests that carry them.
- The 30 contract modules that failed on this Windows host before the change, and `test_release_projection`.
- The agent surface: provider model settings, hooks, Skills, roles, governance registries and README statements that no longer match this repository.

##### Out of Scope

- Contract modules outside those 30 that also fail on unmodified `main`.
- Moving an existing `.workspace-capture/` directory; its owner does that.

#### Behavior Contract

##### Inputs and Outputs

- A superseded, retired or deprecated body moves to Stage 98 only when it is needed as audit or security evidence; otherwise Git history keeps it.
- Capture, analysis and memory stores share `.workspace-memory/`. Capture `status` reports `legacy_archive` when `.workspace-capture/` still exists.
- No release transition exception exists: R34, `release_projection.py` and its test are removed.
- The standing Git delegation covers dispatch of the release workflow, not direct tag creation or release publication.
- Each provider source declares a configured model and effort for every role class, and the generated agents carry them. Claude uses family aliases; Codex uses exact identifiers.
- The Git delivery guard decides on native Windows as on Linux. A direct tag or release command asks first.
- A test bound to a document that only the template repository holds is skipped here, and still fails in the template repository when that document is missing.

##### Failure Behavior

The memory quota ignores only the known sibling store files and still refuses any other irregular entry. Release transitions fail closed as ordinary transitions do.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The capture, analysis and memory-store contract suites pass on Linux | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The 30 previously failing contract modules pass on Windows and Linux, and no other module newly fails | Worktree repository | Local repository | Before commit | V-003 |
| CHK-004 | The agent-surface contract modules pass and the generated agents match their sources | Worktree repository | Local repository | Before commit | V-004 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The four rules read the same in every policy, router and README that states them, and the changed-path validation passes | REQ-0001-FR-0003 |
| AC-0002 | Session records, analysis and memory use `.workspace-memory/`, and their contract suites pass | REQ-0001-FR-0002 |
| AC-0003 | The 30 modules pass on Windows and Linux without a weakened assertion, and each skip names what is absent | REQ-0001-NFR-0001 |
| AC-0004 | Agent settings, hooks, registries and READMEs describe and enforce the current state | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `ws.sh validate --profile changed` exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| V-002 | AC-0002 | Capture, analysis and memory suites exit 0 on Linux | Automated tests | [Owning Task](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| V-003 | AC-0003 | Module results before and after the change | Automated tests | [Owning Task](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| V-004 | AC-0004 | Agent-surface modules and the projection check exit 0 | Automated tests | [Owning Task](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0002 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0003 | V-003 |
| REQ-0001-FR-0003 | AD-0001 | AC-0004 | V-004 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Continues the documentation cleanup merged in PR #37.

## 적용과 확인

### 적용 방법

Execute WU1 to WU4 of the [plan](plan.md) and record evidence in [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md).

### 확인 기준

CHK-001 to CHK-004 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |
| implements | [Documentation Protocol](../../00.workspace/03.process/0002-documentation-protocol.md) | Archive retention. |
| implements | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | Removal of the release transition exception. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
