---
title: "A10 3-provider quantile forecasting and safe operational logging"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0057"
initial_authorization: "SPEC-0057-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A10 3-provider quantile forecasting and safe operational logging

## 문서 개요

### 목적과 독자

This Spec defines the A10-FORECAST-OBSERVABILITY (15/19) implementation in `hermes-producer-plugin` (`main`): implementing `scripts/lib/provider_observability.py` and unit tests to extend P30/P50/P80 duration quantiles and safe operational logging across `codex`, `claude`, and `antigravity` surfaces without replacing existing `task_forecast.py` or `session-analysis.py`.

### 책임과 적용 범위

Platform Engineer owns `scripts/lib/provider_observability.py` and its unit tests under `tests/template_contract/runtime/`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0056` (`A09-RUNNERS-BOTS`, `16e1e2f`; Template-only `14/19 T03-PROJECT-INTAKE` excluded per user decision). Preserves existing `scripts/lib/task_forecast.py` and `scripts/harness/session-analysis.py`.

### 본문과 규칙

#### Overview

##### Goal

Deliver 3-provider cumulative-probability quantile estimation (`P30 <= P50 <= P80`) with cold-start/low-sample markers, generation fencing, expired-source exclusion, logical `task_id` deduplication, failure/cancel separation, and a strict operational log sanitizer rejecting raw prompts/responses/secrets.

###### Owning Requirements

Apply the observability and forecasting rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, `task_forecast.py` consumers, and subsequent cutover/acceptance stages (`A12`–`A13`).

#### Scope

##### In Scope

Scope: `scripts/lib/provider_observability.py`, `scripts/README.md` (`3.2.18`), `tests/template_contract/runtime/test_provider_observability.py`, `SPEC-0057`, `docs/03.specs/README.md` (`8.0.22`), and `docs/99.templates/registry.json` (`SPEC = 57`).

##### Out of Scope

Excludes adding paid periodic analysis APIs, modifying `task_forecast.py` existing schema, re-tagging legacy `gemini` samples as `antigravity`, or executing `A11-PRODUCT` (excluded as Template-only).

#### Behavior Contract

##### Inputs and Outputs

`provider_observability.py` exposes `compute_duration_quantiles` (NIST empirical quantiles with `cold_start` and `low_sample` flags) and `build_operational_log_entry` (safe metadata with `"UNKNOWN"` defaults for unobserved cost/exit).

##### Failure Behavior

Raises `ValueError` on unsupported/legacy provider names (`gemini-cli`), non-monotonic priors, or raw payload keys (`prompt`, `response`, `tool_payload`, `api_key`, `secret`) in operational logs.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Provider observability unit and CLI tests pass | `tests/template_contract/runtime/test_provider_observability.py` | Local Python | After edits | V-001 |
| CHK-002 | Script inventory and document contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `provider_observability.py` passes all 5 unit/CLI tests covering cold-start, quantile monotonicity, generation/expiry/dedup filtering, legacy rejection, and raw-payload log rejection | REQ-0001-FR-0003 |
| AC-0002 | `scripts/README.md`, `docs/03.specs/README.md`, and `registry.json` pass `script-inventory` and `contracts` | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_provider_observability.py` passes all 5 tests | Unit and CLI tests | `tests/template_contract/runtime/test_provider_observability.py` |
| V-002 | AC-0002 | `workspace.py script-inventory` and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a10-forecast-observability.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a10-forecast-observability.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A10-FORECAST-OBSERVABILITY (15/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A10 forecast observability plan](plan.md) inside `.worktrees/a10-forecast` and record observed evidence in [SPEC-0057-TSK-0001](01.tasks/tsk-0001-a10-forecast-observability.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for observability governance. |
| implements | [Workspace Maintenance](../../00.workspace/06.maintenance/workspace-maintenance.md) | Maintenance and observability policy. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A10-FORECAST-OBSERVABILITY.md`, `D09-forecast-observability.md`)
