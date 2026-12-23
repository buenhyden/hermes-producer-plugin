---
title: "Architecture and archive document contract"
version: "1.0.3"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0044"
initial_authorization: "SPEC-0044-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Architecture and archive document contract

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Implement the A02B architecture, template-kind, archive, and reference-reset contract while preserving existing flat Frontmatter syntax, existing template paths, and explicit pre-P17 migration exceptions.

The Governance Architect owns the Stage 00 policy boundary and Docs Governance owns the Stage 99 Registry, forms, and contract tests under this package. Product runtime code is out of scope.

###### Owning Requirements

Apply the registered-profile requirement in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Workspace maintainers, Docs Governance, Governance Architect, and automated document validators.

#### Scope

##### In Scope

Scope: `docs/99.templates/01.contracts/architecture-archive-contract.json`, Stage 99 Registry and schema updates, 10 template kinds under existing `docs/99.templates/02.templates/` paths (5 new workspace templates plus alignment of existing templates and `tombstone.template.md`), Stage 00 lifecycle and Stage 90/98 README policy updates, `scripts/lib/architecture_archive.py` wired into `documents.py` and `readiness.py`, and contract/negative-counterexample tests.

##### Out of Scope

Excludes Producer product runtime code, bulk rewriting of pre-P17 unnumbered Stage 00 documents or `AD-0001`/`ADR-0030`, and direct commits to `main`.

#### Behavior Contract

##### Inputs and Outputs

Use the existing flat single-line Frontmatter grammar, the existing template paths under `docs/99.templates/02.templates/`, and the user's 2026-12-13 approval to implement A02B in a dedicated worktree.

The contract `docs/99.templates/01.contracts/architecture-archive-contract.json` declares the 10 template kinds, folder-to-prefix bindings, Stage 98 archive metadata requirements, persistent-document reference restrictions, Stage 90 reset rules, and explicit pre-P17 migration exceptions. `scripts/lib/architecture_archive.py` verifies the folder prefixes, the required sections, the archive metadata and the references deterministically, and fails closed with a nonzero exit on any violation or stale exception. A reviewer confirms the Stage 90 reset by hand.

##### Failure Behavior

Reject folder-prefix mismatches, missing kind-required H4 sections, missing Stage 98 archive metadata (`lifecycle: deprecated`, `archived_at`, `archive_reason`, and `superseded_by` when superseded), forbidden links from persistent roots (`docs/00.workspace/`, `docs/05.operations/`, `.agents/`) to concrete files under `docs/02.architecture/` or `docs/98.archive/`, and stale migration exceptions or contract digest drift.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Registry, schema, templates and adoption ledger agree | `docs/99.templates/**` | Local repository | Any Stage 99 change | V-001 |
| CHK-002 | Deterministic enforcement rejects all 4 violation classes | Live tree and 4 negative fixtures | Local Python | Any validator or contract change | V-002 |
| CHK-003 | Policy, Stage 90/98 READMEs and script inventory stay coherent | Stage 00/90/98/scripts | Local repository | Before handoff | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | All 10 A02B template kinds, flat Frontmatter keys and Registry profiles validate cleanly under existing paths | REQ-0001-FR-0003 |
| AC-0002 | Validator deterministically rejects all 4 A02B violation classes with nonzero exit while preserving pre-P17 exceptions | REQ-0001-FR-0003 |
| AC-0003 | Stage 00 lifecycle policy, Stage 90/98 reset contracts and script inventory pass readiness checks | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Registry, templates, all-documents and TemplateDefinition projection pass | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-implement-a02b-contract.md) |
| V-002 | AC-0002 | Live check exits 0 and 4 negative counterexample tests fail closed nonzero | Unit and CLI tests | `tests/template_contract/documents/test_architecture_archive_contract.py` |
| V-003 | AC-0003 | `cross-links`, `lifecycle`, `doc-readiness`, and `script-inventory` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-implement-a02b-contract.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This governance package records the approved A02B contract adoption in the derived workspace.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for registered document profiles. |
| implements | [Template Document Lifecycle and Ownership](../../00.workspace/03.process/0008-template-document-lifecycle.md) | Stage 00 lifecycle and retention authority. |

### 외부 근거

- ISO/IEC/IEEE 42010 and arc42 (architecture descriptions)
- MADR (architecture decision records)
- Diataxis (reference, how-to, explanation separation)
- ISO/IEC 25010 (quality standards) and ISO 15489-1 (records management)
