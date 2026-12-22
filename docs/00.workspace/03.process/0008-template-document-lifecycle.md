---
title: "Template Document Lifecycle and Ownership"
version: "11.2.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
artifact_id: "WS-PRC-0008"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Template Document Lifecycle and Ownership

## 문서 개요

### 목적과 독자

Document: Template Document Lifecycle and Ownership. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Keep the working tree limited to current authority, current evidence, and
current work while delegating each document's state machine to Stage 99.

###### Authority

The Governance Architect owns this policy, as its front matter records.
This file cites no amendment basis of its own. Any Stage 00 policy change still
falls under the first row of the [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
Surface or action table.

##### Applies To

Applies to governed documents, reusable forms, derived-project seeds, current
Spec Packages, Stage 90 evidence, and exceptional Stage 98
Tombstones.

###### Exclusions

This policy records no separate exclusion. The Requirements state its
boundary with other owners: the selected Registry profile owns each
document's lifecycle states and transitions, and the
[Documentation Protocol](0002-documentation-protocol.md) owns disposition.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Document path, identity, sections, lifecycle and retention | The selected Registry profile owns path, identity, allowed keys and sections, lifecycle states and transitions, form, exception class, and retention mode; prose explains meaning and must not define a second state graph [Requirements] | Registry/document validation | none |
| R2 | Profile vocabulary | Profiles select only the common vocabulary their family actually produces; Requirement approval, ADR acceptance, Task execution, Incident response, and Postmortem publication remain distinct domain semantics; withdrawal or supersession exists only where the profile declares and can satisfy it [Requirements] | Registry/document validation | none |
| R3 | Stage contents | Stage 01, 02, 05, and standing Stage 00/99 documents retain current authority; Stage 03 contains current Spec work; Stage 90 contains only selected current Audit, Research, and Data evidence on the maintenance surface; Stages 01-03 hold no superseded, deprecated, retired, rejected or cancelled document other than a cancelled Task in a live package [Requirements] | none | no replaced, withdrawn, or resolved payload remains current authority |
| R4 | Spec Package identity and execution | A Spec declares `SPEC-####` in `artifact_id`; its Plan and Tasks reference the direct owner through one-element `parent_ids`, Plan to Spec and Task to Plan; Tasks own execution input; under the authority-only contract, Spec and Plan retain authority status and the shared read-only view derives execution and completion [Requirements] | Registry/document validation | none |
| R5 | Package completion | Completion requires Task evidence, full acceptance coverage, review and the sole Promotion receipt carrying durable meaning to its current Stage 00, 01, 02 or 05 owner [Requirements] | none | Task evidence and the Promotion receipt |
| R6 | Lifecycle state and disposition | They are separate contracts; the Documentation Protocol owns disposition meaning, movement, citation, and current-authority boundaries [Requirements] | none | none |
| R7 | Retention | Every profile selects one registered retention mode; Git history owns provenance for a former Stage 98 body under ADR-0014 [Requirements] | none | none |
| R8 | Historical-evidence citation and current-link repair | They follow the Documentation Protocol; no lifecycle state creates a redirect, compatibility copy, or current authority dependency by itself [Requirements] | current-link validation | compatibility copies and redirects are absent |
| R9 | Maintenance surface, release projection and generated evidence | The maintenance surface retains its selected current Stage 90 evidence; the release-template projection keeps the registered empty routing structure; generated evidence remains transient under `.workspace/**` unless a registered profile and approved owner explicitly promote it [Requirements] | strict distribution checks | the release output retains only the skeleton admitted by the distribution validator |
| R10 | Runtime caches, diagnostics, previews, auth material, personal notes, and provider memory | They are never document authority [Requirements] | none | none |
| R11 | Derived-project bootstrap | It creates only the smallest current seed required by intake; template-maintenance Stage 90 bodies are omitted from the release projection and are not copied into a derived project [Requirements] | strict distribution checks | none |
| R12 | Completed Stage 03 packages | They stay only for a reason a Task records and leave only by explicitly authorized removal to Git history [Verification] | none | the Task-recorded reason |
| R13 | A standing Incident or Postmortem | It may remain when law, audit, or operations policy defines a current retention need; the owning Operations policy must name that need; no exception creates a redirect or SHA-based recovery contract [Exceptions] | none | the owning Operations policy naming the need |
| R14 | Stage 98 archive admission and reset | `docs/98.archive/` retains only superseded, retired or deprecated persistent documents (all `deprecated` in the common lifecycle) that need audit or security evidence, carrying `archived_at`, `archive_reason`, and `superseded_by` when superseded; promoted Stage 02 artifacts, completed Stage 03 packages, and one-off `.workspace/**` outputs are removed at P17 rather than archived; archived bodies are read-only and never normative targets for active persistent documents; P17 resets `docs/98.archive/` to `README.md` [Requirements] | `scripts/lib/architecture_archive.py` | archive metadata and P17 reset state |
| R15 | Stage 90 reference reset | After P17, `docs/90.references/` retains only `README.md`, `01.research/README.md`, `02.audits/README.md`, `03.data/README.md`, and its folder routers; any durable findings are promoted to Stage 00 or Stage 05 before P17 removal [Requirements] | `scripts/lib/architecture_archive.py` | `architecture-archive-contract.json` reference disposition |

The rule text below is canonical; this table is its index.

1. The selected Registry profile owns path, identity, allowed keys and sections,
   lifecycle states and transitions, form, exception class, and retention mode.
   Prose explains meaning and must not define a second state graph.
2. Profiles select only the common vocabulary their family actually produces.
   Requirement approval, ADR acceptance, Task execution, Incident response, and
   Postmortem publication remain distinct domain semantics. Withdrawal or
   supersession exists only where the profile declares and can satisfy it.
3. Stage 01, 02, 05, and standing Stage 00/99 documents retain current authority.
   Stage 03 contains current Spec work. Stage 90 contains only selected current
   Audit, Research, and Data evidence on the maintenance surface. Stages 01-03
   hold no superseded, deprecated, retired, rejected or cancelled document
   other than a cancelled Task in a live package.
4. A Spec declares `SPEC-####` in `artifact_id`; its Plan and Tasks reference the
   direct owner through one-element `parent_ids`: Plan to Spec and Task to Plan.
   Tasks own execution input. Under the authority-only contract, Spec and Plan
   retain authority status and the shared read-only view derives execution and
   completion. Historical packages keep their bounded behavior under Documentation Protocol. Indexes carry navigation.
   Completion requires Task evidence, full acceptance coverage, review and the
   sole Promotion receipt carrying durable meaning to its current Stage 00, 01,
   02 or 05 owner.
5. Lifecycle state and disposition are separate contracts. The
   [Documentation Protocol](0002-documentation-protocol.md) owns disposition
   meaning, movement, citation, and current-authority boundaries.
6. Every profile selects one registered retention mode. Git history owns
   provenance for a former Stage 98 body under ADR-0014.
7. Historical-evidence citation and current-link repair follow the Documentation
   Protocol. No lifecycle state creates a redirect, compatibility copy, or
   current authority dependency by itself.
8. The maintenance surface retains its selected current Stage 90 evidence. The
   release-template projection keeps the registered empty routing structure. Generated evidence remains
   transient under `.workspace/**` unless a registered profile and approved
   owner explicitly promote it.
9. Runtime caches, diagnostics, previews, auth material, personal notes, and
   provider memory are never document authority. Hosted or live outcomes are
   not inferred from repository-static validation.
10. `docs/98.archive/` retains only superseded, retired or deprecated
    persistent documents (all `deprecated` in the common lifecycle) requiring
    audit or security evidence; any other non-current body leaves through Git
    history. An admitted document has `archived_at`, `archive_reason`,
    and `superseded_by` (when superseded) recorded before freeze. Promoted
    `docs/02.architecture/` artifacts, completed `docs/03.specs/` packages, and
    one-off `.workspace/**` outputs are discarded at P17 rather than archived to
    prevent ROT accumulation. Archived payloads are read-only and active
    persistent documents (`docs/00.workspace/`, `docs/05.operations/`,
    `.agents/`) must not cite concrete `docs/02.architecture/` or
    `docs/98.archive/` payloads as normative targets outside explicit pre-P17
    migration exceptions. P17 resets `docs/98.archive/` to `README.md` only.
11. After P17 cutover, `docs/90.references/` retains only `README.md`,
    `01.research/README.md`, `02.audits/README.md`, `03.data/README.md`, and
    folder routers. Durable findings are relocated to `docs/00.workspace/` or
    `docs/05.operations/`, and any remaining pre-P17 evidence files are tracked
    for `DELETE_AT_P17` in `architecture-archive-contract.json`.

Derived-project bootstrap creates only the smallest current seed required by
intake. Template-maintenance Stage 90 bodies are omitted from the release
projection and are not copied into a derived project.

##### Exceptions

A standing Incident or Postmortem may remain when law, audit, or operations
policy defines a current retention need. The owning Operations policy must name
that need. No exception creates a redirect or SHA-based recovery contract.

###### Approval and Review

The owning Operations policy names the retention need, as Exceptions states. This policy names no separate approver and records no
review or withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Run Registry/document validation, lifecycle tests, current-link validation, and
strict distribution checks. Confirm no replaced, withdrawn, or resolved payload
remains current authority, completed Stage 03 packages stay only for a reason a Task records and leave
only by explicitly authorized removal to Git history, and unselected Stage 90 packages, compatibility
copies, and redirects are absent. Confirm the maintenance source keeps its
current evidence while the release output retains only the skeleton admitted
by the distribution validator, with no maintenance records or broken links.

##### Limits

Hosted or live outcomes are not inferred from repository-static validation
(Requirements item 9).

#### Ownership

##### Owner

The Governance Architect writes this policy, as its front matter records.
This policy names no separate reviewer or approver for itself.

##### Review Triggers

The front matter `version` and `updated` fields identify the current revision.
This policy records no separate migration or adoption step.

###### Related Documents

- [SDLC](0006-sdlc.md)
- [Documentation Protocol](0002-documentation-protocol.md)
- Project Architecture (`docs/02.architecture/README.md`)
- Document Registry (`docs/99.templates/registry.json`)

## 적용과 확인

### 적용 방법

Application: [Rules](#rules).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
