---
title: "Agent Bootstrap Governance"
version: "6.0.5"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Agent Bootstrap Governance

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define the smallest session-entry sequence needed to act under current
workspace authority.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
follows the Stage 00 policy control in [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

##### Applies To

Applies when an agent begins work, resumes a Spec Package, changes primary
role, or initializes a derived project.

###### Exclusions

This policy records no exclusion: its scope statement names only where it
applies.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Session entry; before working inside a folder | Load the routers (step 1) | Verification confirmation of the provider route (Mechanisms) | none |
| R2 | Session entry | Read Approval Boundaries and classify the next action (step 2) | Verification confirmation of the approval classification (Mechanisms) | none |
| R3 | Session entry | Select one primary role (step 3) | Verification confirmation of the primary role (Mechanisms) | none |
| R4 | Session entry | Read the current authorities, and only the policies that the scope needs (step 4) | Verification confirmation of current authorities and Spec ownership (Mechanisms) | none |
| R5 | The owner of a concern is unknown | Use the knowledge index, then read the owner (step 4) | none | none |
| R6 | Work is handed over or delegated | Carry the fields of the prompt contract (step 4) | none | none |
| R7 | Governed documents and forms | Resolve them through the Registry (step 5) | Verification confirmation of the selected Registry profile (Mechanisms) | none |
| R8 | Before a procedure | Read its `SKILL.md` first (step 5) | none | none |
| R9 | Transient context | Synchronize durable facts to the owning Task (step 6) | none | The owning Spec Task (Requirements, step 6). |
| R10 | While working | Follow Git Workflow and run the smallest focused checks (step 7) | none | none |
| R11 | Final input and handoff | The integrator applies Postflight; handoff alone needs no new aggregate (step 7) | integrator; Verification confirmation of applicable final-input evidence (Mechanisms) | Applicable final-input evidence, including retained observations and actual refreshed checks (Verification). |
| R12 | Derived-project initialization | Complete intake and environment classification first | none | none |
| R13 | Navigation READMEs and evaluations | They grant no authority | none | none |
| R14 | A parallel namespace, workflow, ledger or instruction source | Forbidden without a consumer and scoped adoption | none | none |
| R15 | Bootstrap verification | Confirm the facts listed under Verification | manual review | none |
| R16 | Optional tooling is missing | Deferral allowed in the owning Task with an owner, a compensating check and a trigger; the four listed duties cannot be skipped | none | The deferral recorded in the owning Spec Task with its named owner (Approval and Review). |

The rule text below is canonical; this table is its index.

1. Load the root router and matching provider note and, before working inside
   a folder, the closest folder `AGENTS.md`.
2. Read [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) and classify the next
   state-changing action.
3. Select one primary role from [Roles](../roles/README.md); add a reviewer or
   second owner only for a disjoint responsibility.
4. Read the current Requirement, applicable Architecture, active Spec Package,
   and only the policies needed for the assigned scope. When the owner of a
   concern is not already known, resolve it through the
   [knowledge index](../knowledge/README.md) rather than by searching; that
   index shortens the search and never substitutes for the read it points at.
   When work arrives from another runtime or session, or is delegated onward,
   the applicable [prompt contract](../prompts/README.md) states the fields that
   request or handoff must carry.
5. Resolve governed documents and forms through the Stage 99 Registry. Select
   an applicable procedure from the [Skill catalog](../skills/README.md) and
   read its linked `SKILL.md` before executing it. This mandatory policy-reading route
   is independent of provider-native Skill discovery and explicit invocation.
6. Use `.workspace/**` and provider context only as transient support; synchronize
   durable scope, blockers, approvals, and evidence to the owning Spec Task.
7. Follow [Git Workflow](../../docs/00.workspace/03.process/0003-git-workflow.md) for authoring regression and the
   smallest focused checks while working. The integrator applies
   [Postflight](../../docs/00.workspace/04.quality/0004-postflight.md) to final-input evidence and the review its Review risk requires;
   handoff alone does not require a new aggregate.

For derived-project initialization, complete project intake and environment
classification before authoring downstream records or enabling optional tools.

The common tree separates policy meaning, role responsibility, Skill procedure,
prompt request shape, knowledge orientation and provider-native differences.
A navigation README routes to these owners and grants no authority. Evaluations
are evidence owned by Agent Evaluator, never Task approval or policy. Do not add
a parallel namespace, workflow, ledger or instruction source without an actual
consumer and scoped adoption.

##### Exceptions

Missing optional tooling may be deferred in the owning Spec Task with a named
owner, compensating check, and activation trigger. Current authority, secret
hygiene, role ownership, and applicable final-input verification cannot be skipped.

###### Approval and Review

This policy records no separate approver or review step for an exception. The
deferral above is recorded in the owning Spec Task with its named owner.

#### Enforcement

##### Mechanisms

###### Verification

Confirm the provider route, primary role, current authorities, Spec ownership,
approval classification, selected Registry profile, and applicable final-input
evidence, including retained observations and actual refreshed checks.

##### Limits

This policy names no automated mechanism for rules without a named mechanism
in Mechanisms.

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records.
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) requires approval before a Stage 00
policy changes authority, lifecycle, form, runtime route, permission, hook, or
model selection. This policy records no separate reviewer.

##### Review Triggers

The front matter `version` and `updated` fields identify this
policy's current revision. An amendment updates its affected consumers under the same scope, as
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) requires.

###### Related Documents

- [Agent Governance Hub](../README.md)
- [SDLC](../../docs/00.workspace/03.process/0006-sdlc.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Project Initialization Intake](../../docs/00.workspace/03.process/0005-project-initialization-intake.md)
- [Provider Support](./provider-support.md)
