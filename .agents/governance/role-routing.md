---
title: "Role Routing"
version: "5.0.2"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Role Routing

## 문서 개요

### 목적과 독자

Document: Role Routing. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Ensure every provider adapter projects the canonical role files without
copying role policy or relying on a second inventory fixture.

###### Authority

The Governance Architect owns this policy, as its front matter records.
This file cites no amendment basis of its own. Any Stage 00 policy change still
falls under the first row of the [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
Surface or action table.

##### Applies To

Applies when work is assigned to a canonical role or handed to a
provider-native subagent.

###### Exclusions

Role accountability stays apart from the file
ownership scope of the actual executor.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | For each `<id>` in the canonical inventory, the current Markdown filename set under `.agents/roles/` excluding its README | `.claude/agents/<id>.md` provides Claude-native metadata and one link to `roles/<id>.md` (Requirements). | runtime validation (Mechanisms) | Focused runtime validation records canonical/adaptor set equality and route cardinality (Evidence). |
| R2 | For each `<id>` in the canonical inventory | `.codex/agents/<id>.toml` provides Codex-native metadata and one route to `roles/<id>.md` (Requirements). | runtime validation (Mechanisms) | Focused runtime validation records canonical/adaptor set equality and route cardinality (Evidence). |
| R3 | Role metadata | The common role manifest owns descriptions and abstract model classes; each provider-owned `role-projections.json` owns native model, effort, permission and Skill metadata (Requirements). | runtime validation (Mechanisms) | Focused runtime validation records provider metadata shape (Evidence). |
| R4 | Every Claude role projection | It declares a `tools` allowlist granting what its canonical Inputs and Outputs require and nothing further; an absent Claude allowlist grants every subagent tool and is a defect (Requirements). | none | none |
| R5 | Mission, permissions, hard stops, and handoffs | They exist only in the canonical role file (Requirements). | runtime validation rejects copied role sections (Mechanisms) | none |
| R6 | Role availability and activation | A canonical definition establishes role availability; discovery does not activate the role for a Task; activation and its intake prerequisites belong to Role Activation (Requirements). | none | none |
| R7 | Runtime validation | It derives the role set from canonical role filenames and rejects a missing, extra, duplicate, or mismatched adapter; more than one canonical route; copied role sections; and concrete provider model metadata on common role assets; it validates the common and both native source sets together (Mechanisms). | runtime validation | Focused runtime validation records canonical/adaptor set equality, route cardinality and provider metadata shape (Evidence). |
| R8 | Intake | It keeps model mappings empty without dropping permission restrictions (Mechanisms). | intake | none |
| R9 | The role inventory | No TSV, count-only fixture, or document table owns it (Mechanisms). | none | none |
| R10 | Verifying a role or adapter change | Run `python3 scripts/validation/runtime.py contracts` and `python3 scripts/validation/runtime.py skill-quality`, then inspect the changed role and adapter diff (Verification). | `scripts/validation/runtime.py` | Focused runtime validation records (Evidence). |
| R11 | A role alias, addition, removal, or rename | There are no aliases; a role addition, removal, or rename changes the canonical role file, both provider adapters, indexes, and runtime tests in one approved logical change (Exceptions). | none | none |

The rule text below is canonical; this table is its index.

The canonical inventory is the current Markdown filename set under
`.agents/roles/`, excluding its README. For each `<id>`:

- `.claude/agents/<id>.md` provides Claude-native metadata and one link to
  `roles/<id>.md`;
- `.codex/agents/<id>.toml` provides Codex-native metadata and one route to
  `roles/<id>.md`.

The common role manifest owns descriptions and abstract model classes. Each
provider-owned `role-projections.json` owns native model, effort, permission
and Skill metadata. Every Claude role projection declares a `tools` allowlist
granting what its canonical Inputs and Outputs require and nothing further;
an absent Claude allowlist grants every subagent tool and is a defect. The allowlist is tool-level and does not enforce
the role's path ownership. Mission, permissions, hard stops, and handoffs exist
only in the canonical role file.

A canonical definition establishes role availability. A generated adapter does
not prove provider discovery, and discovery does not activate the role for a
Task. Activation and its intake prerequisites belong to
[Role Activation](./role-activation.md).

##### Exceptions

There are no aliases. A role addition, removal, or rename changes the canonical
role file, both provider adapters, indexes, and runtime tests in one approved
logical change.

###### Approval and Review

This policy permits no alias, so it names no exception approver. A role
addition, removal, or rename is one approved logical change; this file
does not name its approver and records no separate review or withdrawal
step.

#### Enforcement

##### Mechanisms

Runtime validation derives the role set from canonical role filenames and
rejects a missing, extra, duplicate, or mismatched adapter; more than one
canonical route; copied role sections; and concrete provider model metadata on common
role assets. It validates the common and both native source sets together;
intake keeps model mappings empty without dropping permission restrictions. No TSV, count-only fixture, or document table owns the role inventory.

###### Evidence

Focused runtime validation records canonical/adaptor set equality, route
cardinality and provider metadata shape.

###### Verification

Run `python3 scripts/validation/runtime.py contracts` and
`python3 scripts/validation/runtime.py skill-quality`, then inspect the changed
role and adapter diff.

##### Limits

The allowlist is tool-level and does not enforce the role's path ownership,
and a generated adapter does not prove provider discovery (Requirements).

#### Ownership

##### Owner

The Governance Architect writes this policy, as its front matter records.
Runtime validation carries out the checks under Enforcement. This policy
names no separate reviewer or approver for itself.

##### Review Triggers

The front matter `version` and `updated` fields identify the current revision.
A role addition, removal, or rename is adopted as the one approved
logical change that Exceptions describes; this policy records no
other migration or adoption step.

###### Related Documents

- [Roles](../roles/README.md)
- [Role Activation](./role-activation.md)
- [Provider Support](./provider-support.md)
- [Harness Governance](./harness-library.md)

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
