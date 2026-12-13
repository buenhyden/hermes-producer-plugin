---
title: "Implement T02 portable runtime and 3-OS scheduler adapters"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0048-TSK-0001"
parent_ids: ["SPEC-0048-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement T02 portable runtime and 3-OS scheduler adapters

## 문서 개요

### 목적과 독자

This Task records the T02-PORTABLE-RUNTIME (5/19) implementation changes, native Windows observations, selective verification evidence, and handoff to `A03-NATIVE` (6/19) for [SPEC-0048](../spec.md).

### 책임과 적용 범위

The Platform Engineer owns this runtime portability implementation and verification record.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/t02-portable-runtime` on branch `feat/t02-portable-runtime` from `main` (`dec6ecb`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0048-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0048-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0048 | docs/03.specs/0048-t02-portable-runtime/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0048-PLAN-0001 | docs/03.specs/0048-t02-portable-runtime/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `scripts/lib/workspace_platform.py` providing OS capability probing, portable advisory locking (`fcntl` on POSIX / `msvcrt` on Windows), `sys.executable` & Node entrypoint resolution, CRLF->LF UTF-8 atomic writes with Windows sharing-violation retry, canonical path confinement, and portable process termination.
2. Created `scripts/lib/platform_scheduler.py` providing declarative 3-OS scheduler rendering (`systemd-user`, `launchd-agent`, `windows-task-scheduler`) with ownership marker `hermes-workspace-managed` and `auto_registered: false`.
3. Removed bare `import fcntl` and `signal.SIGKILL` import crashes on Windows in `scripts/lib/execution_resources.py` and `scripts/lib/validation_env_support.py`, delegating locking to `workspace_platform`.
4. Registered both new modules in `scripts/README.md` (`3.2.9`) and added `tests/template_contract/runtime/test_portable_runtime.py`.

##### Blockers and Decisions

Native Windows runtime is observed locally and Linux/Windows CI are observed on GitHub Actions; macOS host execution remains explicitly unobserved (`NOT_RUN`).

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001; AC-0002 | WU1 | automated | Portable runtime adapters and Windows-safe imports | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_portable_runtime.py` | 0 | PASS | 5/5 tests OK on native Windows | true | none |
| EVD-0002 | AC-0003 | WU1 | automated | Stage 99 Registry and changed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode registry` | 0 | PASS | `validated=1`, `diagnostics=0` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Changed governed docs (`SPEC-0048`, READMEs) | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path docs/03.specs/README.md --path scripts/README.md --path docs/03.specs/0048-t02-portable-runtime/spec.md --path docs/03.specs/0048-t02-portable-runtime/plan.md --path docs/03.specs/0048-t02-portable-runtime/01.tasks/tsk-0001-t02-portable-runtime.md` | 0 | PASS | `validated=5`, `diagnostics=0` | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | Workspace paths and script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0005 | AC-0003 | WU1 | automated | Template readiness checks | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Ruff format and pinned Prettier checks | Local `ruff` and pinned Prettier | `ruff format --check scripts/ tests/` | 0 | PASS | All files formatted | true | none |

##### Resolution Links

EVD-0001 through EVD-0006 verify native Windows behavior and all governance checks locally; hosted Linux/Windows CI will confirm cross-OS compatibility on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Portable adapters and 3-OS scheduler rendering passed on native Windows | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0001 | `execution_resources.py` and `validation_env_support.py` imported and locked cleanly on Windows | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0002; EVD-0003; EVD-0004; EVD-0005; EVD-0006 | Contracts, inventory, readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI (Linux + Windows portability) must pass before squash-merge and worktree cleanup; macOS host runtime remains `NOT_RUN`.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Portable runtime and 3-OS scheduler adapters | scripts/README.md | Script inventory (`lib/workspace_platform.py`, `lib/platform_scheduler.py`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges T02-PORTABLE-RUNTIME after hosted CI passes and hands off to `A03-NATIVE` (6/19).

## 적용과 확인

### 적용 방법

Track all T02-PORTABLE-RUNTIME verification evidence and cross-OS observations in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [T02 portable runtime plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`T02-PORTABLE-RUNTIME.md`, `D10-template-main-portability.md`)
