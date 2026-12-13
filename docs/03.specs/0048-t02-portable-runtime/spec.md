---
title: "T02 portable runtime and 3-OS scheduler adapters"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0048"
initial_authorization: "SPEC-0048-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# T02 portable runtime and 3-OS scheduler adapters

## 문서 개요

### 목적과 독자

This Spec defines the T02-PORTABLE-RUNTIME (5/19) implementation in `hermes-producer-plugin` (`main`): OS-neutral capability probes, portable file locking, UTF-8/LF atomic writes, canonical path confinement, Windows-safe imports for `execution_resources.py` and `validation_env_support.py`, and the 3-OS declarative scheduler adapter (`platform_scheduler.py`).

### 책임과 적용 범위

The Platform Engineer owns `scripts/lib/workspace_platform.py`, `scripts/lib/platform_scheduler.py`, Windows-safe import updates in `execution_resources.py` and `validation_env_support.py`, and unit tests in `tests/template_contract/runtime/test_portable_runtime.py`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0047` (`A02A-SSOT-CONTRACT`, `dec6ecb`), skipping Template-only `T01-MAIN-CONTRACT` (4/19) per user decision. Native Windows host execution is observed locally; Linux and macOS host scheduler registration remain explicitly unobserved (`NOT_RUN` outside CI).

### 본문과 규칙

#### Overview

##### Goal

Eliminate unconditional POSIX-only imports (`fcntl`, `signal.SIGKILL`) from shared execution helpers and provide unified OS-neutral platform and 3-OS scheduler adapters without auto-registering host jobs on import or clone.

###### Owning Requirements

Apply the portable runtime and verification boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, `scripts/lib/execution_resources.py`, `scripts/lib/validation_env_support.py`, and subsequent memory/session/hook stages (`A03`–`A06`).

#### Scope

##### In Scope

Scope: `scripts/lib/workspace_platform.py`, `scripts/lib/platform_scheduler.py`, Windows-safe import/locking updates in `scripts/lib/execution_resources.py` and `scripts/lib/validation_env_support.py`, `scripts/README.md` (`3.2.9`), `tests/template_contract/runtime/test_portable_runtime.py`, `SPEC-0048`, `docs/03.specs/README.md` (`8.0.13`), and `docs/99.templates/registry.json` (`SPEC = 48`).

##### Out of Scope

Excludes Template-only `T01-MAIN-CONTRACT` export gating, live host scheduler installation on developer machines, `A04A` `.workspace-memory` 3-DB layout migration, and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

`workspace_platform.py` provides OS capability probing, portable advisory locking (`fcntl` on POSIX, `msvcrt` on Windows), `sys.executable` / Node entrypoint resolution, CRLF->LF UTF-8 atomic writes, canonical path confinement, and portable process termination. `platform_scheduler.py` renders declarative plans for `systemd-user`, `launchd-agent`, and `windows-task-scheduler` with explicit ownership markers and `auto_registered: false`.

##### Failure Behavior

Reject drive/UNC/traversal/root-escaping paths, raise `BlockingIOError` on lock contention rather than silently succeeding, and never silently treat unsupported OS primitives as PASS.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Portable adapters and Windows-safe imports pass unit tests on native Windows | `scripts/lib/**`, `tests/template_contract/runtime/test_portable_runtime.py` | Local Windows Python | After runtime edits | V-001 |
| CHK-002 | Script inventory, ruff format, Prettier, contracts, and doc-readiness pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `dec6ecb..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `workspace_platform.py` and `platform_scheduler.py` pass native Windows tests for capabilities, Korean/CRLF atomic writes, path-escape rejection, advisory lock contention, and 3-OS declarative plans | REQ-0001-FR-0003 |
| AC-0002 | `execution_resources.py` and `validation_env_support.py` import and execute portable locking cleanly on Windows without `fcntl`/`SIGKILL` errors | REQ-0001-FR-0003 |
| AC-0003 | Script inventory, ruff, Prettier, contracts, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_portable_runtime.py` passes portable adapter and 3-OS scheduler checks on native Windows | Unit tests | `tests/template_contract/runtime/test_portable_runtime.py` |
| V-002 | AC-0002 | `test_portable_runtime.py` verifies `execution_resources.py` and `validation_env_support.py` import and lock cleanly on Windows | Unit tests | `tests/template_contract/runtime/test_portable_runtime.py` |
| V-003 | AC-0003 | `contracts`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-t02-portable-runtime.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the T02-PORTABLE-RUNTIME (5/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [T02 portable runtime plan](plan.md) inside `.worktrees/t02-portable-runtime` and record observed evidence in [SPEC-0048-TSK-0001](01.tasks/tsk-0001-t02-portable-runtime.md).

### 확인 기준

All selective unit tests, inventory, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for portable runtime boundaries. |
| implements | [Environment Readiness](../../00.workspace/05.environment/environment-readiness.md) | Stage 00 environment readiness authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`T02-PORTABLE-RUNTIME.md`, `D10-template-main-portability.md`)
