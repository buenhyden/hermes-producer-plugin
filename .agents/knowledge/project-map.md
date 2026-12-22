---
title: "Project Map"
version: "2.0.3"
type: "governance/knowledge"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Project Map

## 문서 개요

### 목적과 독자

Document: Project Map. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope).

### 본문과 규칙

#### Purpose

Let a reader find the owner of a concern without searching the tree, by naming
the one place each kind of question is answered and the route that reaches it.

#### Scope

Covers the top-level surfaces a session actually reads or changes, the
validation and generation routes between them, and the direction each route
runs. Excludes rule content, role behavior, document form, and any statement
about the state of current work.

#### Entries

##### What this repository is

A native Windows Hermes research-report Producer, whose product code is in
`producer/`. It is derived from a workspace template, so it also carries the
governance system and its checks, which support development and validation. The
Python and Bash toolchain under `scripts/` maintains that inherited workspace.

##### Where a concern is answered

| Question | Owner | Route |
| --- | --- | --- |
| What may I do without asking? | [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) | Read before the next state-changing action |
| What must I read to start? | [Bootstrap](../governance/bootstrap.md) | Read at session entry and on role change |
| Which role am I? | [Roles](../roles/README.md) | Select one primary role |
| How does work move? | [SDLC](../../docs/00.workspace/03.process/0006-sdlc.md) and [SDLC Gates](../../docs/00.workspace/03.process/0007-sdlc-gates.md) | Three transitions, no fourth |
| Which layer owns this rule, and what record does my change need? | [SDLC](../../docs/00.workspace/03.process/0006-sdlc.md) Responsibility Layers and Proportional Records | One layer per policy; a typo fix needs no Spec Package |
| What does a version value mean, and when does it change? | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md) | One field, rule and producer per versioned object |
| What shape must this document have? | Stage 99 Registry (`docs/99.templates/registry.json`) | Resolve the profile, copy its template |
| How do I run this procedure? | [Skills](../skills/README.md) | Read the selected `SKILL.md` before executing |
| What is the current work? | Spec Packages (`docs/03.specs/README.md`) | The owning Tasks; query their package through `documents.py execution` |
| What did we decide, and why? | Architecture Decisions (`docs/02.architecture/02.decisions/`) | One accepted ADR per decision |
| Where does a reviewed fact belong? | [Memory and Context](../governance/memory-and-context.md) and [Common Knowledge](./README.md) | Keep its existing owner; common knowledge holds only reviewed facts without one, with source evidence in Stage 90 when needed |
| What does a provider actually support? | [Provider Support Matrix](../governance/provider-support.md) | Product support, adoption, and evidence kept separate |
| Which model may a role use? | [Model Policy](../governance/model-policy.md) | Abstract class intent and routes to native model sources |
| What is enforced versus advised? | [Budget and Context](../governance/budget-and-context.md) | An enforced row names its mechanism |
| How do I hand off between runtimes? | [Agent Handoff](../prompts/agent-handoff.md) | Derived from the owning Task |

##### How the surfaces connect

Common authority under `.agents/` is provider-neutral. `.claude/**` and
`.codex/**` hold provider-owned native sources and generated adapters. Adapters
combine the common role/class manifest, each native source and registered
Stage 99 forms through
`scripts/harness/render-provider-projections.py`. Change the owning common or native source and
regenerate; a rendered adapter is never the place to make a change.

`scripts/validation/**` owns read-only checks and execution queries, including the read-only `sync-status` preview. `scripts/qa/**` may format and may write
evidence. `scripts/harness/**` coordinates execution.
`tests/template_contract/**` holds the executable contract tests. `.workspace/**`
is ignored transient support and is never authority.

##### Which route verifies what

| Need | Route |
| --- | --- |
| Prerequisite status without installing | `bash scripts/ws.sh setup` |
| Current document profiles, relations, links and lifecycle; unknown scope expands within the selected stage | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` |
| The complete registered check set | `bash scripts/ws.sh validate --profile full` |
| Adapter drift without writing | `python3 scripts/harness/render-provider-projections.py --check` |
| One focused runtime family | `python3 scripts/validation/runtime.py <contracts\|harness-contract\|skill-quality\|doc-governance>` |

The aggregate route already composes the focused checks. Running the whole
contract suite again after a passing full profile repeats work rather than
adding evidence.

#### Maintenance

The Governance Architect owns this map. An entry is added only when a reader
would otherwise search for the owner, and is removed in the same change that
moves or retires its target, so a stale row cannot outlive what it points at.

Map rows record structure, never Task state or a duplicate rule. Keep a fact
at an existing owner; only the knowledge admission rule permits a separately
identified reviewed fact in Entries. No fact record is needed merely to keep
this navigation map populated.

A reader who finds this map disagreeing with a named document follows the
document and reports the map as defective. That report is a change to this file,
not an exception to the document.

#### Related Documents

- [Common Knowledge Index](./README.md)
- [Repository Vocabulary](./glossary.md)
- [Agent Governance Hub](../README.md)
- [Scripts Inventory](../../scripts/README.md)
- [Repository README](../../README.md)

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
