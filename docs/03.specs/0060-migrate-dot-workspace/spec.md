---
title: "Migrate transient workspace root from _workspace to .workspace/** (Q12)"
version: "1.0.2"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0060"
initial_authorization: "SPEC-0060-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Migrate transient workspace root from _workspace to .workspace/** (Q12)

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Platform Engineer owns the path migration, validator regex update in `scripts/validation/workspace_constants.py`, and test updates.

Move the 7 tracked transient workspace README indexes to `.workspace/**`, update `.gitignore`, `registry.json`, `workspace_constants.py`, workflows, governance docs, scripts, and contract tests to `.workspace/**`, and verify zero regressions across workspace path, document contract, readiness, and lifecycle checks.

###### Owning Requirements

Apply the workspace path and transient-tree rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

All workspace scripts, hooks, GitHub workflows, documentation validators, and contract tests.

#### Scope

##### In Scope

Scope: `git mv _workspace .workspace/**`, `.gitignore`, `.graphifyignore`, `README.md`, `mkdocs.yml`, `.github/`, `.agents/`, `docs/00.workspace/`, `docs/99.templates/`, `scripts/`, `tests/`, `SPEC-0060`, and `docs/03.specs/README.md` (`8.0.25`).

##### Out of Scope

Excludes mutating closed historical Spec packages (`SPEC-0045`–`SPEC-0059`) or touching `.workspace-memory/` or `.worktrees/`.

#### Behavior Contract

##### Inputs and Outputs

Follows `SPEC-0059` (`A13-ACCEPT`, `4a86768`). Preserves historical closed Spec records (`0045`–`0059`) and protects `.workspace-memory/` and `.workspace-env/` from matching `.workspace/**` path tokens.

`workspace_constants.py` sets `WORKSPACE_PREFIX = ".workspace/**"` with regex lookahead `(?![A-Za-z0-9_-])` so `.workspace-memory` and `.workspace-env` are never misclassified as transient `.workspace/**` paths.

##### Failure Behavior

Unregistered `.workspace/**` paths or invalid tracked references fail `workspace.py paths` with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Workspace path, topology, shell token, and preview ignore contract tests pass | `tests/template_contract/workspace/` | Local Python | After edits | V-001 |
| CHK-002 | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, `runtime.py`, and `contracts` pass | Repository tree | Local repository | Before push/PR | V-002 |
| CHK-003 | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Workspace path/topology/preview contract tests pass with `.workspace/**` prefix | REQ-0001-FR-0003 |
| AC-0002 | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `contracts` exit 0 | REQ-0001-FR-0003 |
| AC-0003 | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Workspace contract test modules pass | Unit tests | [Owning Task](01.tasks/tsk-0001-migrate-dot-workspace.md) |
| V-002 | AC-0002 | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `contracts` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-migrate-dot-workspace.md) |
| V-003 | AC-0003 | `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-migrate-dot-workspace.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package completes the Q12 `_workspace` to `.workspace/**` migration in `hermes-producer-plugin`.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for workspace path governance. |
| implements | [Documentation Protocol](../../00.workspace/03.process/0002-documentation-protocol.md) | Transient workspace tree policy. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`Q12`, `D16-memory-layout-workspace-migration.md`)
