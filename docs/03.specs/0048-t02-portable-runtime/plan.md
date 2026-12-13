---
title: "T02 portable runtime plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0048-PLAN-0001"
parent_ids: ["SPEC-0048"]
initial_authorization: "SPEC-0048-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# T02 portable runtime plan

## 문서 개요

### 목적과 독자

This Plan sequences the OS-neutral runtime adapters, Windows import fixes, and unit tests for [SPEC-0048](spec.md).

### 책임과 적용 범위

The Platform Engineer owns the `scripts/lib/` runtime adapters and unit tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/t02-portable-runtime` on branch `feat/t02-portable-runtime` from `main` (`dec6ecb`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver `scripts/lib/workspace_platform.py`, `scripts/lib/platform_scheduler.py`, Windows-safe import/locking in `execution_resources.py` and `validation_env_support.py`, and passing native Windows tests.

##### Constraints

Do not auto-register host schedulers, preserve POSIX behavior on Linux CI, keep scripts under 800 lines, and record unobserved macOS host runtime honestly.

###### Risks and Mitigations

Changing locking in `validation_env_support.py` must preserve Linux `fcntl.flock` behavior while enabling Windows `msvcrt.locking`. Mitigate by delegating through `workspace_platform.acquire_file_lock` / `release_file_lock` and verifying on both local Windows and hosted Linux/Windows CI.

###### Escalation

Escalate any cross-OS CI failure to the user.

#### Dependencies

##### Prerequisites

PR #10 (`SPEC-0047`, `dec6ecb`) merged into `main`.

##### Shared Resources

`scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `workspace_platform.py` & `platform_scheduler.py`, fix Windows-safe imports in `execution_resources.py` & `validation_env_support.py`, register in `scripts/README.md`, add `test_portable_runtime.py`, and author `SPEC-0048` | none | Platform Engineer | `scripts/lib/workspace_platform.py`, `scripts/lib/platform_scheduler.py`, `scripts/lib/execution_resources.py`, `scripts/lib/validation_env_support.py`, `scripts/README.md`, `tests/template_contract/runtime/test_portable_runtime.py`, `docs/03.specs/0048-t02-portable-runtime/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0048-TSK-0001](01.tasks/tsk-0001-t02-portable-runtime.md) |

##### Dependency Edges

Adapters, import fixes, tests, and `SPEC-0048` land in one clean commit.

###### Change and Rollback

Revert the single PR commit to restore prior `execution_resources.py` and `validation_env_support.py` cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Native Windows unit tests pass | `test_portable_runtime.py` | Local Windows Python | After edits | V-001 |
| CHK-002 | Contracts, paths, script-inventory, ruff, Prettier, and doc-readiness pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Lifecycle transitions pass with zero diagnostics | `dec6ecb..HEAD` | Local Git | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_portable_runtime.py`, `documents.py contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `workspace.py script-inventory`, `ruff format --check`, `prettier --check`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0048-TSK-0001](01.tasks/tsk-0001-t02-portable-runtime.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Docs Governance | [Scripts & Utilities](../../../scripts/README.md) | Register `lib/workspace_platform.py` and `lib/platform_scheduler.py` (`3.2.9`) | V-002 | [SPEC-0048-TSK-0001](01.tasks/tsk-0001-t02-portable-runtime.md) |

###### Durable Meaning

`scripts/lib/workspace_platform.py` and `scripts/lib/platform_scheduler.py` own OS-neutral runtime capabilities, locking, path confinement, and 3-OS scheduler plan rendering.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [T02 portable runtime and 3-OS scheduler adapters](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0048-TSK-0001](01.tasks/tsk-0001-t02-portable-runtime.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [T02 portable runtime and 3-OS scheduler adapters](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`T02-PORTABLE-RUNTIME.md`, `D10-template-main-portability.md`)
