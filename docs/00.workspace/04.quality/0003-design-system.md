---
title: "Design System Governance"
version: "3.0.2"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
artifact_id: "WS-QUA-0003"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Design System Governance

## 문서 개요

### 목적과 독자

Document: Design System Governance. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Makes root `DESIGN.md` the authority for UI tokens, components, accessibility, responsive behavior, and visual constraints that frontend, mobile, and app specifications must consume.

This rule defines the frontend/mobile/app design-system check for AI agents.

###### Authority

Governance Architect owns this policy, as its front matter records. This policy
cites no separate basis for amending it. Any Stage 00 policy change still
falls under the first row of the [Approval Boundaries](0001-approval-boundaries.md)
Surface or action table.

##### Applies To

Applies to `DESIGN.md`, UI-bearing Spec Packages,
frontend/mobile/app implementation, generated visual assets, and the design or
accessibility evidence used to approve those changes.

###### Exclusions

This policy records no exclusion: its scope statement names only where it
applies.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | UI and frontend visual design decisions | `DESIGN.md` at the repository root is the single source of truth for all of them; it is intentionally kept at the workspace root and is not promoted into `docs/99.templates/` [Requirements: Authority] | none | none |
| R2 | New projects using this repository as a template | They must fill root `DESIGN.md` in place before frontend/mobile/app/UI Stage 03 specs are approved [Requirements: Authority] | `python3 scripts/validation/readiness.py design-initialization` | none |
| R3 | Frontend, mobile, app, or UI implementation is in scope | The owning Spec must include the registered frontend design contract [Requirements: Authority] | none | each UI-bearing spec contains a topic-specific `Frontend Design Contract` |
| R4 | A design deviation that cannot be expressed through `DESIGN.md` tokens | It requires an ADR in `docs/02.architecture/02.decisions/` [Requirements: Authority] | none | the ADR |
| R5 | Frontend Spec Tasks | They must capture evidence that implementation references DESIGN.md token groups [Requirements: Authority] | none | the captured evidence |
| R6 | Before writing any frontend/mobile/app code | Read `DESIGN.md` [Constraints] | none | none |
| R7 | `version` or `name` is absent or still `<string>` | Stop immediately; the agent must ask the product owner to define the design system before frontend implementation proceeds [Constraints] | `python3 scripts/validation/readiness.py design-initialization` | none |
| R8 | Frontend code | It must reference tokens from `DESIGN.md` for colors, typography, spacing, radius, and component styling and states [Token Requirements] | none | none |
| R9 | Hardcoded visual values | They are forbidden unless an ADR records the exception and the feature spec links that ADR [Token Requirements] | none | the ADR and the feature spec link |
| R10 | Frontend specs | They must record the `DESIGN.md` link using `../../../DESIGN.md` from the feature spec package, design system readiness status, token groups used by the feature, new reusable components introduced, and token deviations or the absence of deviations [Spec Contract] | none | the spec record |
| R11 | Design-system templates | Do not create a design-system template under `docs/99.templates/`; root `DESIGN.md` is the fill-in-place source for project-specific design systems [Update Rules] | none | none |
| R12 | New component token groups | Add them to `DESIGN.md` before closing implementation tasks [Update Rules] | none | none |
| R13 | A breaking design-system change | Bump the design system version [Update Rules] | none | none |
| R14 | Frontend work is complete | Record implementation evidence in the owning Spec Task [Update Rules] | none | the owning Spec Task record |
| R15 | Creating or approving frontend/mobile/app Stage 03 Specs | Keep DESIGN.md initialized before doing so [Update Rules] | `python3 scripts/validation/readiness.py design-initialization` | none |
| R16 | Changed components | Retain visual, responsive, and accessibility evidence [Verification] | none | visual, responsive, and accessibility evidence |
| R17 | A project with no user-interface surface | Design System checks may be recorded as not applicable when the scope evidence says so; a shipped interface cannot waive its accessibility and token-consistency obligations through that classification [Exceptions] | none | the scope evidence |

The rule text below is canonical; this table is its index.

###### Authority

- `DESIGN.md` at the repository root is the single source of truth for all UI and frontend visual design decisions.
- `DESIGN.md` is intentionally kept at the workspace root and is not promoted into `docs/99.templates/`.
- New projects that use this repository as a template must fill root `DESIGN.md` in place before frontend/mobile/app/UI Stage 03 specs are approved.
- The owning Spec must include the registered frontend design
  contract when frontend, mobile, app, or UI implementation is in scope.
- Design deviations that cannot be expressed through `DESIGN.md` tokens require an ADR in `docs/02.architecture/02.decisions/`.
- Frontend Spec Tasks must capture evidence that implementation
  references DESIGN.md token groups.

###### Constraints

Before writing any frontend/mobile/app code, read `DESIGN.md`.

Stop immediately when either condition is true:

- `version` is absent or still `<string>`
- `name` is absent or still `<string>`

The agent must ask the product owner to define the design system before frontend implementation proceeds.

###### Token Requirements

Frontend code must reference tokens from `DESIGN.md` for:

- colors
- typography
- spacing
- radius
- component styling and states

Hardcoded visual values are forbidden unless an ADR records the exception and the feature spec links that ADR.

###### Spec Contract

Frontend specs must record:

- `DESIGN.md` link using `../../../DESIGN.md` from the feature spec package
- design system readiness status
- token groups used by the feature
- new reusable components introduced
- token deviations or the absence of deviations

###### Update Rules

- Do not create a design-system template under `docs/99.templates/`; root `DESIGN.md` is the fill-in-place source for project-specific design systems.
- Add new component token groups to `DESIGN.md` before closing implementation tasks.
- Bump the design system version when a breaking design-system change is introduced.
- Record implementation evidence in the owning Spec Task after
  frontend work is complete.
- Keep DESIGN.md initialized before creating or approving frontend/mobile/app Stage 03 Specs.

##### Exceptions

Design System checks may be recorded as not applicable for a project with no
user-interface surface when the scope evidence says so. A shipped interface
cannot waive its accessibility and token-consistency obligations through that
classification.

###### Approval and Review

This policy records no separate approver for the not-applicable
classification. A hardcoded visual value needs an ADR that records the
exception and that the feature spec links, as Token Requirements states.

#### Enforcement

##### Mechanisms

###### Verification

Run `python3 scripts/validation/readiness.py design-initialization`, confirm each UI-bearing spec contains a topic-specific `Frontend Design Contract`, and retain visual, responsive, and accessibility evidence for changed components. Follow [Quality Standards](0005-quality-standards.md) and [Postflight](0004-postflight.md) for final-input evidence and any broader verification needed before handoff.

##### Limits

This policy names no automated mechanism for rules without a named mechanism
in Mechanisms.

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. This
policy records no separate reviewer or approver.

##### Review Triggers

The front matter `version` and `updated` fields identify this
policy's current revision. This policy records no separate migration or adoption step.

###### Related Documents

- `.agents/README.md`
- [Documentation Protocol](../03.process/0002-documentation-protocol.md)
- [Quality Standards](0005-quality-standards.md)
- [SDLC Gates](../03.process/0007-sdlc-gates.md)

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
