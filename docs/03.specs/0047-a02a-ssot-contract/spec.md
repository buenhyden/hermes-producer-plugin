---
title: "A02A common core 1.1.1 and governance ownership 1.0.1"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Docs Governance"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0047"
initial_authorization: "SPEC-0047-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A02A common core 1.1.1 and governance ownership 1.0.1

## 문서 개요

### 목적과 독자

This Spec defines the A02A-SSOT-CONTRACT (3/19) adoption in `hermes-producer-plugin` (`main`): patching `common-document-contract.json` from `1.1.0` to `1.1.1`, adopting `WORKSPACE-GOVERNANCE-OWNERSHIP` `1.0.1` (`governance-ownership.schema.json` and `governance-ownership.json`), and enforcing workspace-relative path boundaries in `scripts/validation/docs_ownership.py`.

### 책임과 적용 범위

Docs Governance owns the Stage 99 contracts, Registry adoption records, ownership validator, and unit tests under this package.

## 내용 계약

### 입력과 전제

Follows `SPEC-0046` (`A02-DOCUMENTS`, `ae505b2`). Preserves identical 4 H2 / 8 H3 / 32 payload semantics in `WORKSPACE-DOCUMENT-CORE` `1.1.1` while removing the transient `D04` dependency from `authority` and `profile_payload_owner`.

### 본문과 규칙

#### Overview

##### Goal

Adopt `WORKSPACE-DOCUMENT-CORE` `1.1.1` (semantic SHA-256 `06557d66f41bcd69ba4523c2dabfe21b897848689259a3a65602546db6b0fc48`), adopt `WORKSPACE-GOVERNANCE-OWNERSHIP` `1.0.1` with 8 active entries and 1 planned `PROVIDER-ANTIGRAVITY` entry, and enforce `1.0.0`/`1.0.1` schema and strict `workspaceRelativePath` + canonical root containment checks via `scripts/validation/docs_ownership.py` wired into `readiness.py`.

###### Owning Requirements

Apply the registered-profile and contract-adoption requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Docs Governance, Governance Architect, Platform Engineer, `scripts/validation/readiness.py`, and subsequent provider stages (`A03-NATIVE`, `A06-HOOKS`).

#### Scope

##### In Scope

Scope: `docs/99.templates/01.contracts/common-document-contract.json` (`1.1.1`), `common-document-bindings.json` (`1.1.1`), `governance-ownership.schema.json` (`1.0.1`), `governance-ownership.json` (`1.0.1`), `docs/99.templates/registry.json`, `docs/99.templates/README.md`, `scripts/lib/registry_role_graphs.py`, `scripts/validation/docs_ownership.py`, `scripts/validation/readiness.py`, `scripts/README.md`, `tests/template_contract/documents/test_governance_ownership.py`, `SPEC-0047`, and `docs/03.specs/README.md`.

##### Out of Scope

Excludes `T01-MAIN-CONTRACT` (Template-only), modifying 4 H2 / 8 H3 / 32 payload semantics, activating `PROVIDER-ANTIGRAVITY` before `A03-NATIVE`/`A06-HOOKS`, and P17 renumbering or Git history reset.

#### Behavior Contract

##### Inputs and Outputs

`common-document-contract.json` `1.1.1` updates `/version`, `/authority`, and `/profile_payload_owner` only while keeping `state: "designed-for-local-adoption"`. `docs_ownership.py` reads `1.0.0` and `1.0.1` ownership instances, validates closed schema structure, enforces `workspaceRelativePath` on every source/consumer/projection/generator field, verifies canonical root containment, and resolves active files and JSON Pointers.

##### Failure Behavior

Reject absolute paths, Windows drive/UNC/URI paths, `..` traversal, backslashes, trailing newlines, control characters, root-escaping symlinks/junctions, duplicate `rule_id`s, missing active targets, and broken JSON Pointers with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Core `1.1.1` and ownership `1.0.1` Registry adoptions, digests, and derived README view agree | `docs/99.templates/**` | Local repository | After Stage 99 edits | V-001 |
| CHK-002 | `docs_ownership.py` passes live repo and rejects invalid paths/pointers/duplicates | Live tree and unit fixtures | Local Python | After validator edits | V-002 |
| CHK-003 | Formatting, script inventory, readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `WORKSPACE-DOCUMENT-CORE` `1.1.1` (exact digest `06557d66...`) and `WORKSPACE-GOVERNANCE-OWNERSHIP` `1.0.1` are adopted in `registry.json` and projected into `docs/99.templates/README.md` | REQ-0001-FR-0003 |
| AC-0002 | `docs_ownership.py` passes on the live repository (`8 active` + `1 planned` `PROVIDER-ANTIGRAVITY`) and rejects `1.0.1` path/pointer/duplicate counterexamples | REQ-0001-FR-0003 |
| AC-0003 | Selective contract, readiness, inventory, ruff, Prettier, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `documents.py contracts --mode registry`, `--mode paths`, and `derive-adoption-view.py` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a02a-ssot-contract.md) |
| V-002 | AC-0002 | `docs_ownership.py` exits 0 and `test_governance_ownership.py` + `test_stage99_registry.py` + `test_adoption_ledger.py` + `test_template_definition_projection.py` pass | Unit and CLI tests | `tests/template_contract/documents/test_governance_ownership.py` |
| V-003 | AC-0003 | `readiness.py doc-readiness`, `workspace.py paths`, `workspace.py script-inventory`, `ruff format --check`, `prettier --check`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a02a-ssot-contract.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A02A-SSOT-CONTRACT (3/19) adoption in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A02A SSOT contract plan](plan.md) inside `.worktrees/a02a-ssot-contract` and record observed evidence in [SPEC-0047-TSK-0001](01.tasks/tsk-0001-a02a-ssot-contract.md).

### 확인 기준

All selective contract, unit test, readiness, formatting, inventory, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for registered document profiles. |
| implements | [Documentation Protocol](../../00.workspace/03.process/documentation-protocol.md) | Stage 00 documentation authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02A-SSOT-CONTRACT.md`, `D15`, `common-document-contract-diff.json`, `governance-ownership.schema.json`, `ownership-contract-patch-1.0.1.md`)
