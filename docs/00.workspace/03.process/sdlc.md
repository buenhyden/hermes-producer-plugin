---
title: "Autonomous SDLC Workflow"
version: "14.1.2"
type: "governance/workflow"
status: "active"
owner: "Governance Architect"
updated: "2026-12-09"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Autonomous SDLC Workflow

## 문서 개요

### 목적과 독자

Document: Autonomous SDLC Workflow. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define one autonomous, evidence-driven flow from intent to operated behavior
without creating a second work-state or history system.

###### Authority

The Governance Architect owns this workflow, as its front matter records.
Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/approval-boundaries.md), which this workflow cites.

##### Applies To

###### Authority Boundary

What each document Stage owns is stated once, in
[Documentation Protocol section 2](documentation-protocol.md#2-stage-boundaries);
Git holds change history and recovery, not current document authority. A
document Stage is where an SDLC stage is recorded, never the SDLC stage itself:
the two are separate axes, as [Git Workflow](git-workflow.md) also states.

###### Exclusions

Stage 00, 90, 98, and 99 are support planes. Support planes are not SDLC Gates
and do not add approval merely because work touches them.

Stage 00 has no tracked methodology or progress record. Current execution state
belongs to the owning Tasks under `docs/03.specs/*/`; transient agent and tool
state under `_workspace/**` is never SDLC authority. A coherent completed
package remains reviewable in Stage 03 until a separately authorized removal
deletes it; Git history keeps it.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Work touches Stage 00, 90, 98 or 99 | Support planes are not SDLC Gates and do not add approval merely because work touches them (Exclusions). | none | none |
| R2 | Recording current execution state | Stage 00 has no tracked methodology or progress record; current execution state belongs to the owning Tasks under `docs/03.specs/*/`; transient agent and tool state under `_workspace/**` is never SDLC authority (Exclusions). | none | The owning Tasks under `docs/03.specs/*/` (Exclusions). |
| R3 | A coherent completed package | It remains reviewable in Stage 03 until a separately authorized removal deletes it; Git history keeps it (Exclusions). | none | Git history (Exclusions). |
| R4 | Any SDLC work | Follow the canonical flow `Requirement → Architecture ↔ Spec → Plan → Task → Implementation & Verification → Acceptance → Promotion → Retirement/Removal`; a Spec that would move a design boundary returns to the architecture owner; Operations runs beside this flow and records only what the implemented scope triggers; existing source, design, work and verification references connect the same bounded guarantee without duplicate research or document-count conditions (Contract). | manual review | none |
| R5 | Intake | Intake identifies purpose, stakeholders, constraints, data, security, and stack facts without inventing unknowns; before an affected mutation, show the current request's understood goal, scope, preservation/change, assumptions, questions and selected checks; prior valid authority persists and only work dependent on material ambiguity waits (Contract). | Agent Handoff's common intake and native provider adapters; actual message observation is separate | The owning Task's scoped evidence |
| R6 | Stage 01 and Stage 02 records | Stage 01 records measurable current requirements and explicit non-goals; Stage 02 records current boundaries and accepted significant decisions (Contract). | none | Stage 01 and Stage 02 records (Contract). |
| R7 | Opening or resuming Stage 03 work | Stage 03 opens or resumes one `SPEC-####` package; the `sdlc:spec` profile owns its lifecycle (Contract). | none | none |
| R8 | Bounded work under an approved Spec and Plan | The approved Spec and Plan authorize bounded work divided into owned Tasks; one primary canonical role owns each work unit; independent review is added when risk or separation of duties requires it; Task execution has one source under Documentation Protocol, including registered multiple-item Tasks (Contract). | manual review | none |
| R9 | A blocked item, resume or re-review | A blocked item stops its own work, its handoff and overall completion, while an independent item may continue within the current authorization; resume requires current parent approval and actual executable work; re-review preserves Task facts while blocking active execution and completion until parent approval is restored (Contract). | none | none |
| R10 | Task evidence | Tasks record observed implementation, documentation, review, and verification evidence; checks are proportional to the changed behavior and risk; TDD evidence is required for behavior changes, not for prose-only or mechanically verifiable edits (Contract). | none | Task evidence (Contract). |
| R11 | Stage 05 records | Stage 05 records only procedures or incident evidence triggered by the implemented scope (Contract). | none | Stage 05 records (Contract). |
| R12 | Completion | Completion promotes durable facts to their current Stage 00, 01, 02, or 05 owner as the Documentation Protocol states, repairs current links, and derives package completion from Task execution, acceptance evidence, review and the selected contract's sole Promotion receipt; the Plan's Promotion Map plans each durable meaning and its owner; under the authority-only contract, approved Spec and Plan retain authority status while the shared read-only view reports execution and completion; the Stage 03 README is navigation without manual progress columns; validated cancellations leave no unfulfilled mandatory acceptance (Contract). | none | The integration Task's Handoff > Promotion Receipt (Contract). |
| R13 | Later removal of a completed Spec Package | It requires separate explicit authorization and follows the Documentation Protocol (Contract). | none | none |
| R14 | Governance maintenance | It may enter Stage 03 directly when the user approves the exact policy/runtime scope and no product requirement or architecture choice is being inferred; the Spec owns scope and acceptance; its Plan owns work ordering and its Tasks own execution, risk observations and evidence (Contract). | none | The Tasks' risk observations and evidence (Contract). |
| R15 | Gates and approval | The Scope Gate, Authorization Gate, and Integration Gate are defined in SDLC Gates; approval is checked only at a protected action or transition boundary; a phase, handoff, check, or fixture does not create another approval requirement (Contract). | none | none |
| R16 | Executable verification | Checks and validation profiles describe read-only evidence production and composition; they do not establish, complete, or rename a lifecycle transition (Contract). | none | none |
| R17 | Each SDLC stage | Each stage carries the guarantee, owner and state writer, exclusion and record location the SDLC Stages table states (SDLC Stages). | none | The location in the Recorded in column (SDLC Stages). |
| R18 | Each status axis | Each axis has one writer and one place, as the Status Axes table states; no axis implies another; no new lifecycle key is added for an axis that an existing record already carries; a version value is none of these axes and Versioning owns it (Status Axes). | none | The single writer and location for each axis (Status Axes). |
| R19 | A status change | A transition is an event with an actor, a precondition and evidence; editing a field without them is not a transition; every status edge of the Stage 99 Registry belongs to exactly one event in the Transition Events table, and the Registry lists which edges each profile allows (Transition Events). | The Registry's edge lists, the frozen-acceptance and Resolves checks, the package view and the Registry loader for `transition_events`; for other profiles, the owning Task and the review its Review risk requires (Transition Events) | The Evidence column of the Transition Events table (Transition Events). |
| R20 | Required upstream authority, protected-action approval, ownership, rollback, or verification evidence is missing | Stop the affected transition; record the blocker in the current Spec Task; do not manufacture a placeholder approval, create a compatibility document, or weaken a validator to make progress look complete (Failure Behavior). | none | The blocker in the current Spec Task (Failure Behavior). |
| R21 | A Spec, Plan, Task or the implementation shows a current Requirement or Architecture is incomplete, contradicted or wrong | Stop the affected Task and record the divergence as its blocker, naming both sources; while the blocker is open the higher tier governs use under the Documentation Protocol context precedence, but neither side may be amended to fit the other: do not rewrite the upstream document to match the code, change behavior to match the document, or narrow or relax a requirement or acceptance criterion until the Stage 01 or Stage 02 owner records a disposition; the disposition amends the Requirement, the Architecture Description or an ADR, or directs a corrected Spec; the changed parent then returns to re-review; the current instruction may already authorize the bounded owner disposition, and an ordinary implementation mismatch does not create a repeated approval request (Failure Behavior). | manual review | The divergence recorded as the Task's blocker (Failure Behavior). |
| R22 | A recorded open question that could change an acceptance criterion is unanswered by its deciding owner | It leaves the Authorization Gate bounded-scope entry criterion unmet (Failure Behavior). | none | none |
| R23 | A Plan would change a cited component boundary, interface ownership, dependency direction or accepted quality target | It leaves the current upstream authority entry criterion unmet until the System Architect records the ADR or Architecture Description amendment that Documentation Protocol requires (Failure Behavior). | manual review | The ADR or Architecture Description amendment (Failure Behavior). |
| R24 | Verifying this workflow | Confirm the enforcement and failure boundaries this document sets against the current target and actual inputs, and record the observations and the unconfirmed extent in the owning Task (Verification). | manual review | The observations and the unconfirmed extent in the owning Task (Verification). |
| R25 | Assigning a common rule | Each common rule has one meaning owner among the responsibility layers W, P, R, C, A, I and T; the same meaning is not edited independently in two layers; approval meaning belongs to W in Approval Boundaries, and A and I keep only how an agent or a guard checks the approval source, pointing to it; machine inputs stay in their native files; every Stage 00 policy has the one layer, W, A or I, that the policy table states; the W policies live in `docs/00.workspace/` and the A and I policies in `.agents/governance/`, and moving a policy between them is a structural change that needs the user's decision (Responsibility Layers). | `tests/template_contract/documents/test_responsibility_layers.py` (one layer per policy) | none |
| R26 | Choosing the records for a change | The change type sets the records it needs, as the Proportional Records table states, while Quality Standards section 1 sets its evidence and checks; a typo or unambiguous link fix needs no new Spec Package, and without an owning Task its Git actions need per-action approval with the PR body as the record; protected actions still follow Approval Boundaries; no sprint, ceremony or role is created for a method not adopted (Proportional Records). | none | The record the table names (Proportional Records). |
| R27 | A Plan's Work Units | Every Spec criterion is covered by a Work Unit bound to a Task of the package, every issued Task that is not cancelled is named by a Work Unit, and a `WU<number>` in a Work Unit's Depends On names a Work Unit of the same Plan, with no cycle; work outside the Plan is named by its Spec or Task ID (Contract, step 5). | `scripts/validation/spec_evidence.py` package Work Unit findings | none |
| R28 | A Task forecasts its completion time | The forecast is P30, P50 and P80 quantiles of one stated time, active or elapsed, in seconds, fixed in the Task no later than the start its row defines and finished after it; a changed scope adds a new revision and never edits a committed row; cancelled, failed and incomplete outcomes stay apart from completed ones; a label is `uncalibrated` unless enough earlier completed samples of the same type exist; a forecast is never an approval, deadline or timeout, running past it never removes a required check, and per-task P80 values are not summed into a parallel P80 (Forecasts). | `scripts/lib/task_forecast.py` in the Stage 03 readiness check | The Task's Forecast and Forecast Outcome tables (Forecasts). |

The rule text below is canonical; this table is its index.

###### Contract

The canonical flow is:

`Requirement → Architecture ↔ Spec → Plan → Task → Implementation & Verification → Acceptance → Promotion → Retirement/Removal`

Architecture and Spec check each other: the design constrains the change
contract, and a Spec that would move a design boundary returns to the
architecture owner. Operations runs beside this flow and records only what the
implemented scope triggers. The SDLC Stages table below states each stage's
guarantee; the numbered steps say where it is recorded.

Research and source evidence inform this flow without becoming a new stage or
execution authority. The existing Task inputs and traceability name the relevant
external findings or supplied summary, the adopted design, the concrete owned
work and the checks that judge its normal and failure behavior. A sufficient
supplied design is reused; only changed facts need further investigation. These
references connect the same guarantee rather than copy it into parallel records.
Neither a new research document nor a fixed number of documents or stages is an
additional completion condition. Release events stay with the actual Operations
procedure and its external evidence, not a common Release lifecycle.

1. Intake identifies purpose, stakeholders, constraints, data, security, and
   stack facts without inventing unknowns.
   Before the first affected mutation, show the user a concise understanding
   brief covering goal, scope, retained and changed behavior, material inputs,
   actual authority, important assumptions/questions and selected checks.
   Read-only discovery needed to understand the request remains available.
   A ready record or hook context is not proof that a response was displayed.
   Keep valid existing authorization under its actual conditions; a new turn
   or brief revision adds no approval requirement. Only an assignment depending
   on material ambiguity waits; independent authorized work continues.
   On resume or changed inputs, reassess the affected binding and show only
   the changed understanding. Harmless evidence-only changes need no repeated
   full research. The [Agent Handoff](../../../.agents/prompts/agent-handoff.md)
   procedure supplies common request binding; Provider Support owns native
   discovery, trust and observation limits. Briefs neither grant approval nor
   duplicate raw request history; Data Handling and Memory and Context retain
   content/retention authority.
2. Stage 01 records measurable current requirements and explicit non-goals.
3. Stage 02 records current boundaries and accepted significant decisions.
4. Stage 03 opens or resumes one `SPEC-####` package. The `sdlc:spec`
   profile owns its lifecycle.
5. The approved Spec and Plan authorize bounded work divided into owned Tasks.
   One primary canonical role owns each work unit; independent review is added
   when risk or separation of duties requires it. Task execution has one source
   under Documentation Protocol, including registered multiple-item Tasks.
   A blocked item stops its own work, its handoff and overall completion, while
   an independent item may continue within the current authorization. Resume
   requires current parent approval and actual
   executable work. Re-review preserves Task facts while
   blocking active execution and completion until parent approval is restored.
   The Plan's Work Units cover every Spec criterion and name every issued
   Task that is not cancelled. A `WU<number>` in a Depends On cell names a
   Work Unit of the same Plan, and those dependencies form no cycle; work
   outside the Plan is named by its Spec or Task ID.
6. Tasks record observed implementation, documentation, review, and
   verification evidence. Checks are proportional to the changed behavior and
   risk; TDD evidence is required for behavior changes, not for prose-only or
   mechanically verifiable edits.
7. Stage 05 records only procedures or incident evidence triggered by the
   implemented scope.
8. Completion promotes durable facts to their current Stage 00, 01, 02, or 05
   owner as the [Documentation Protocol](documentation-protocol.md) states,
   repairs current links, and derives package completion from Task execution,
   acceptance evidence, review and the selected contract's sole Promotion receipt. The Plan's Promotion Map
   plans each durable meaning and its owner; the integration Task's Handoff > Promotion Receipt records the
   actual promotion. Under the
   authority-only contract, approved Spec and Plan retain authority status while
   the shared read-only view reports execution and completion.
   The Stage 03 README is navigation without manual progress columns. Validated
   cancellations leave no unfulfilled mandatory acceptance.
9. Any later removal of a completed Spec Package requires separate explicit
   authorization and follows the [Documentation Protocol](documentation-protocol.md).

Governance maintenance may enter Stage 03 directly when the user approves the
exact policy/runtime scope and no product requirement or architecture choice
is being inferred. The Spec owns scope and acceptance; its Plan owns work
ordering and its Tasks own execution, risk observations and evidence.

The Scope Gate, Authorization Gate, and Integration Gate are defined in
[SDLC Gates](sdlc-gates.md). Approval is checked only at a protected
action or transition boundary; a phase, handoff, check, or fixture does not
create another approval requirement.

Executable verification uses checks and validation profiles. Those terms
describe read-only evidence production and composition; they do not establish,
complete, or rename a lifecycle transition.

###### Responsibility Layers

Each common rule has one meaning owner among seven responsibility layers. A
layer is a responsibility, not a folder; the same meaning is not edited
independently in two layers.

| Layer | Meaning it owns | Current owner |
| --- | --- | --- |
| W, workspace | Purpose, responsibilities, approval scope, change, documentation, quality and done criteria shared by people and agents | The W policies in the table below |
| P, product | Durable requirements, structure, quality scenarios and operating procedures | Stage 01 and 02, and Stage 05 procedures |
| R, request | A change's scope, normal and failure behavior, acceptance, work and evidence | Stage 03 |
| C, event | The facts of deployments, incidents, retrospectives and observations | Stage 05 incident and postmortem records, and Git and deployment history |
| A, agent execution | Role selection, delegation, the approval-source check before a tool call, context, stopping and provider differences | The A policies below, roles, Skills, routers and provider instruction files |
| I, enforcement | Checks, hooks, CI, tests and permission enforcement | `scripts/`, `tests/`, `.github/workflows/`, provider permission and hook settings, and the I policy below |
| T, form | Common sections, tables, types, statuses and path bindings | Stage 99 |

[Documentation Protocol section 2](documentation-protocol.md#2-stage-boundaries)
states what each Stage owns; this table names only the layer.

Approval meaning, what needs whose approval and the Git delegation, belongs to
W in [Approval Boundaries](../04.quality/approval-boundaries.md). A and I keep only how an
agent or a guard checks the approval source and withdrawal, and point to it.
Machine inputs such as hook rules and provider permissions stay in their
native files. The W policies live in `docs/00.workspace/` and the A and I
policies in `.agents/governance/` (ADR-0028); moving a policy between them is a
structural change that needs the user's decision. Each Stage 00 policy below
is W, A or I.

| Policy | Layer |
| --- | --- |
| `approval-boundaries.md` | W |
| `ci-cd-workflow.md` | W |
| `data-handling.md` | W |
| `design-system.md` | W |
| `documentation-protocol.md` | W |
| `environment-readiness.md` | W |
| `git-workflow.md` | W |
| `github-repository-governance.md` | W |
| `postflight.md` | W |
| `project-initialization-intake.md` | W |
| `quality-standards.md` | W |
| `sdlc.md` | W |
| `sdlc-gates.md` | W |
| `standards.md` | W |
| `template-document-lifecycle.md` | W |
| `versioning.md` | W |
| `bootstrap.md` | A |
| `budget-and-context.md` | A |
| `harness-library.md` | A |
| `memory-and-context.md` | A |
| `model-policy.md` | A |
| `preflight.md` | A |
| `provider-support.md` | A |
| `role-activation.md` | A |
| `role-routing.md` | A |
| `formatting-and-linting.md` | I |

###### Proportional Records

The change type sets the records a change needs.
[Quality Standards](../04.quality/quality-standards.md) section 1 sets its evidence and
checks. Protected actions still follow
[Approval Boundaries](../04.quality/approval-boundaries.md) in every row, and no sprint,
ceremony or role is created for a method the workspace has not adopted.

| Change | Records it needs | Not required |
| --- | --- | --- |
| A typo or an unambiguous link fix in a current document | The owning document's revision; without an owning Task the standing Git delegation does not apply, so its Git actions need the user's per-action approval and the PR body carries the record, as Approval Boundaries R2, R7 and R20 state | no new Spec Package, Requirement or ADR |
| Executable behavior or a significant policy | A Spec with observable criteria, a Plan with work and dependencies, and a Task with evidence | A Requirement or ADR the change does not touch |
| A change that meets an ADR trigger of Documentation Protocol R28 | The ADR that trigger requires, and the Spec Package that carries the change | A document set made only for form |
| A real operation or publication | The approved target and procedure, and the observation recorded in the Task or Stage 05 | A static pass reported as operating success |

###### Forecasts

A Task may forecast its completion time under Inputs and Authority, in a
`#### Forecast` table with the columns Revision, Scope, Task Type, Time Basis,
Unit, Start, End, P30, P50, P80, Reference Class, Sample Size, Confidence,
Assumptions, Input and Forecasted At. It records each result under Work
Performed in a `#### Forecast Outcome` table with the columns Revision,
Started At, Finished At, Outcome, Actual, User Wait, Runner Wait and Tokens
and Cost; an unknown wait, token count or cost is `unknown`.

P30, P50 and P80 are quantiles of the stated time: the time by which the work
is forecast to be done with probability 0.3, 0.5 and 0.8. They are not 30, 50
and 80 percent progress. P30 to P80 is not a central 80% interval. The forecast is committed no later than the start the
row defines, and a changed scope adds a revision instead of editing a
committed row. A completed outcome records its actual seconds; a cancelled,
failed or incomplete one records `none` and counts apart, never as zero or a
typical value. Active time excludes the waits elapsed time includes.

A forecast is `uncalibrated` until at least its stated sample size of
earlier completed outcomes of the same task type, time basis and unit exist;
even then it is `empirically-evaluated`, never calibrated or guaranteed. It is
an uncertainty reference for planning: it is not an approval, a deadline or a
timeout, and work that runs past it keeps every required check. Parallel work
is forecast as a whole, with its dependencies, resource limits and
integration (the critical path of its dependency graph), because the sum of
per-task P80 values is not the P80 of the whole. Only outcomes completed
before a forecast count as its comparable samples. A forecast error is never
a commit or merge gate; under- and over-estimation per comparison class feeds
later observability analysis instead.
`python3 scripts/lib/task_forecast.py score` reports coverage and pinball
loss with N per task type, time basis and unit.

###### SDLC Stages

An SDLC stage is a guarantee about the work, not a folder. The last column
points to the document Stage that records it.

| ID | Guarantee | Owner and state writer | Is not | Recorded in |
| --- | --- | --- | --- | --- |
| SDLC-REQUIREMENT | Goals, constraints, stable IDs and judgeable functional and quality criteria | Product Manager; the Requirement's `status` | Approval of a requirement is not its delivery | Stage 01 |
| SDLC-ARCHITECTURE | Current structure, alternatives, design constraints, decision effect and the requirement each answers | System Architect; the Architecture Description's or ADR's `status` | An accepted ADR is not an implemented one | Stage 02 |
| SDLC-SPEC | Normal, failure and edge behavior, non-goals and one acceptance contract | The Spec owner; the Spec's authority `status` | A request to rebuild what is already complete; execution progress | Stage 03 `spec.md` |
| SDLC-PLAN | Work breakdown, dependencies, file writers, verification placement, promotion map and rollback | The Plan owner; the Plan's authority `status` | A copy of Task progress | Stage 03 `plan.md` |
| SDLC-IMPLEMENTATION | Normal, violating and regression behavior under the contract, the actual diff, and regression of the checks themselves | The Task's owning role; the Task's execution state | Done while a RED reason lacks its GREEN input | Stage 03 Task Execution Log |
| SDLC-VERIFICATION | Actual results, required checks met, the review its Review risk requires, unrun and resolved evidence, and each criterion's decision | The Task's evidence writer and accepting owner; Verification Evidence and Criterion Decisions | A passing check is not acceptance | Stage 03 Task |
| SDLC-PROMOTION | The Plan's promotion mapping reflected in the current owner, verified and receipted | The current owner of the meaning; the Task's Promotion Receipt | A Git merge or a deployment | The Stage 00, 01, 02 or 05 owner, and the Task receipt |
| SDLC-RETIREMENT | Acceptance, promotion, consumers, holds, authority, recovery, retained references and updated links before a document leaves | The owner under Documentation Protocol sections 3 and 5 | The manual safety review is not the staged-shape check, and neither replaces the other | The Stage 98 catalog and Git history |
| SDLC-OPERATIONS | Behavior in a real environment, permitted observation, product measurement and regression, with current documents updated | The operations owner; Stage 05 records | Operations work not carried out is NOT_RUN, never a pass | Stage 05 |

###### Status Axes

Each axis has one writer and one place. No axis implies another: merged does
not mean accepted, a passing check does not mean accepted, an accepted ADR does
not mean implemented, and completed does not mean released or operated. No new
lifecycle key is added for an axis that an existing record already carries.

| Axis | Meaning | Single writer and location | Never inferred from |
| --- | --- | --- | --- |
| Document effect | Whether a document is current authority | The document's front matter `status`, under its Registry profile lifecycle | Task completion; a merge |
| Approval | Authority granted for a named change or execution | The authenticated user instruction, recorded where [Approval Boundaries](../04.quality/approval-boundaries.md) requires, such as the owning Task's Lifecycle Authorizations | A passing check; an agent verdict; a merge |
| Execution | A Task's work state | The Task's `status`, or its registered Execution Items | A Plan, README, Project board, Issue or memory |
| Verification | An executed check and its result | The Task's Verification Evidence rows | A test's existence; a planned command |
| Acceptance | An owner's decision on one criterion | The Task's Criterion Decisions row | A PASS; a merge; a tag or release; an Issue or board state, as [GitHub Repository Governance](github-repository-governance.md#2-ownership-and-metadata) states |
| Completion | Required execution, checks and acceptance met | Derived from the Task, and for a package from its Tasks and Promotion receipt, by the shared package view | A word in prose; a merge |
| Promotion | Durable meaning held by its current owner | Planned in the Plan's Promotion Map, written in the current owner, receipted in the Task | A merge; a deployment |
| Integration | A change reached a branch | Git: the merge on `dev` or `main`; never written into a document as state | Acceptance; completion |
| Operations | Behavior observed in a real environment | Stage 05 records and Task evidence; NOT_RUN until observed | A release tag; a local check |
| Disposition | The end of a document's currency: supersession, retirement or removal | The successor's supersession link, the Stage 98 catalog and Git history, under Documentation Protocol | Package completion |

A version value is none of these axes; [Versioning](versioning.md) owns it.

###### Transition Events

A transition is an event with an actor, a precondition and evidence; editing a
field without them is not a transition. Every status edge of the Stage 99
Registry belongs to exactly one event below, and the Registry lists which
edges each profile allows.

| Event | Registry edges | Actor | Precondition | Changed fields | Evidence | Cancel or resume |
| --- | --- | --- | --- | --- | --- | --- |
| Create | none; a new document starts at its profile's initial status | The owning role | An approved parent or user scope, and an issued ID | A new document | The owning Task's Work Performed | Removed before approval; nothing to resume |
| Review | `draft→in-review`; `active→in-review` and `approved→in-review` (re-review) | The owner, with independent review when risk requires | Every required section authored, or a change that needs re-review | `status` to `in-review` | The review disposition in the owning Task | Returned to `draft` |
| Return | `in-review→draft` | The reviewer or owner | A review finding that needs rework | `status` to `draft` | The finding in the owning Task | Reviewed again |
| Approve | `in-review→approved` (Requirement, Spec, Plan), `in-review→active`, `in-review→published` (postmortem and evidence packs), `proposed→accepted` (ADR); `draft→approved`, which Spec and Plan allow beside their review path and which is the only approving edge of API contracts, data models and evaluation records | The owner, applying the authenticated user instruction | Review done and scope bounded; on `draft→approved` the review is recorded in the owning Task | `status` to the approved state | A new Lifecycle Authorizations row quoting current user approval for a Spec or Plan, or for an artifact that starts at a non-default initial status. For other approvals, the owning Task's Execution Log quotes the instruction | Re-review returns to `in-review` and stops dependent execution and completion |
| Reject | `proposed→rejected` | The decision owner | A review that declines the decision | `status` to `rejected` | The rejection reason in the decision and its Task | A new proposal is a new decision |
| Activate | `approved→active` | The profile's owner | An approved document whose consumers can start using it | `status` to `active` | The owning Task's evidence that a consumer reads it | Deprecated or superseded later |
| Ready | `draft→ready` | The Task's owning role | Approved Spec and Plan and a Work Breakdown row naming the Task | Task `status` to `ready` | The Task's Lifecycle Authorizations | Cancelled |
| Execute | `ready→in-progress` | The Task's owning role | Both parents approved | Task `status` to `in-progress`, or its items | Work Performed | Blocked |
| Block | `ready→blocked`, `in-progress→blocked` | The Task's owning role | A blocker with a cause | Task `status` to `blocked` | The cause and resume condition in Blockers and Decisions | Resumed |
| Resume | `blocked→ready`, `blocked→in-progress` | The Task owner | The resume condition met and both parents approved | Task `status` back to `ready` or `in-progress` | A fresh `Resume:` note in Blockers and Decisions, with each affected Execution Item ID on the same line when the Task uses items | Blocked again with a new cause |
| Complete | `in-progress→completed`, `active→completed` | The profile's owner | For a Task, every required criterion accepted or validly cancelled, final-input evidence and the review its Review risk requires ([Quality Standards](../04.quality/quality-standards.md) section 4); for another profile, the completion condition its owner states | `status` to `completed` | For a Task, Criterion Decisions and the Promotion receipt; otherwise the owning Task's evidence | Not reopened; new work gets a new document or Task |
| Accept | none; a criterion's Acceptance cell, not a status edge | The accountable owner named in Criterion Decisions | Every required evidence row of the criterion passed or resolved, and the review its Review risk requires | The Acceptance cell | The evidence IDs and the decision basis | A later failure of the same guarantee is new work in a new Task, never a rewrite |
| Incident progress | `open→investigating→mitigated→resolved→closed`, and `resolved→investigating` to reopen | The incident owner | The observed state of the incident | `status` | The incident Timeline | Reopened to `investigating` with its recurrence reason |
| Deprecate | `active→deprecated`, `accepted→deprecated` | The owner | A successor planned or the use being withdrawn | `status` to `deprecated` | The owning Task | Superseded or retired |
| Supersede | every edge into `superseded` | The successor's owner | An approved successor naming the scope it takes over | The earlier document's `status` and the successor's supersession link, in one change | The successor and its Task | Not undone by an edit; a further successor is needed |
| Retire | every edge into `retired` | The owner, under Documentation Protocol | Acceptance, promotion, consumer handoff, holds and recovery confirmed | `status` to `retired`, or removal under the retention mode | The retention record in the Task | Blocked by a hold or failed recovery |
| Cancel | every edge into `cancelled` | The owner with the approver of the scope | Every remaining mandatory criterion reassigned, or removed by the user | `status` to `cancelled`, with a cancellation receipt for a Task | The receipt naming each affected criterion and its new owner | Not resumed; new work gets a new Task |

The Registry's edge lists, the frozen-acceptance and Resolves checks and the
package view realize this table. For the Spec, Plan, Task, ADR and operation
guide profiles the Registry also carries each edge's actor, precondition,
changed fields and evidence in `transition_events`; the Registry loader
rejects an event whose precondition names another event than the row above
that holds its edge, and a profile whose events name more than one actor,
since each row's actor is the profile's owner. For other profiles the
owning Task and the review its Review risk requires
confirm those columns.

##### Exceptions

This workflow records no exception of its own. Failure Behavior under
Enforcement states what happens when a required input is missing, and it
permits no placeholder approval, compatibility document or weakened
validator.

###### Approval and Review

Because this workflow records no exception, it names no exception approver
and no review or withdrawal step.

#### Enforcement

##### Mechanisms

###### Failure Behavior

Stop the affected transition when required upstream authority, protected-action
approval, ownership, rollback, or verification evidence is missing. Record the
blocker in the current Spec Task. Do not manufacture a placeholder approval,
create a compatibility document, or weaken a validator to make progress look
complete.

When a Spec, Plan, Task or the implementation shows that a current Requirement
or Architecture is incomplete, contradicted or wrong, stop the affected Task
and record the divergence as its blocker, naming both sources. While the
blocker is open, the higher tier governs use under the
[Documentation Protocol](documentation-protocol.md) context precedence, but
neither side may be amended to fit the other: do not rewrite the upstream
document to match the code, change behavior to match the document, or narrow
or relax a requirement or acceptance criterion until the Stage 01 or Stage 02
owner records a disposition. The disposition amends the Requirement, the
Architecture Description or an ADR, or directs a corrected Spec; the changed
parent then returns to re-review.

The current authenticated instruction may already authorize that bounded owner
disposition and correction. An implementation mismatch is corrected to the
current requirement within that scope; it is not a reason to fit the requirement
to the code or request the same approval again. An actual conflict with an earlier
user decision or unclear authority keeps only its affected mutation stopped;
independent approved work continues. Draft writing, research and review do not
silently activate the unapproved meaning they examine.

A recorded open question that could change an acceptance criterion and is
still unanswered by its deciding owner leaves the
[Authorization Gate](sdlc-gates.md) bounded-scope entry criterion unmet. A
Plan that would change a cited component boundary, interface ownership,
dependency direction or accepted quality target leaves the current upstream
authority entry criterion unmet until the System Architect records the ADR or
Architecture Description amendment that Documentation Protocol requires.

###### Verification

Confirm the enforcement and failure boundaries this document sets against the
current target and actual inputs, and record the observations and the
unconfirmed extent in the owning Task.
`tests/template_contract/documents/test_responsibility_layers.py` checks that
every Stage 00 policy has exactly one of the layers W, A or I (R25).
The package Work Unit findings of `scripts/validation/spec_evidence.py`
report an uncovered criterion, a Task named by no Work Unit, a dependency on
an unknown Work Unit, and a dependency cycle (R27). `scripts/lib/task_forecast.py`
reports a Task forecast that is malformed or inverted, a committed forecast or
outcome row that changed since the last commit, and, when a row is first
recorded, a forecast committed after its start or labelled without enough
earlier samples (R28).

##### Limits

Checks and validation profiles describe read-only evidence production and
composition; they do not establish, complete, or rename a lifecycle
transition (Contract). A passing check does not mean accepted, and a passing
check is not acceptance (Status Axes; SDLC Stages). Approval is never
inferred from a passing check (Status Axes). Operations work not carried out
is NOT_RUN, never a pass (SDLC Stages). For profiles other than Spec, Plan,
Task, ADR and operation guide, the Registry carries no `transition_events`;
the owning Task and the review its Review risk requires confirm those
columns (Transition Events). The layer test does not detect a rule restated
in a second layer, and the Proportional Records have no automated mechanism;
review confirms both (R25, R26). The Work Unit dependency check reads only
unqualified `WU<number>` tokens and does not resolve work outside the Plan
(R27). The forecast timing and label proofs run when a row is first recorded,
at the commit the hook checks, and use Git author dates as recorded: an amend
or fixup that adds a row to an earlier commit keeps that commit's date, and a
forecast squash-merged before its outcome is recorded takes the merge date. A
later squash, rebase or amend is not re-judged. The scorer reads only the Tasks in
the current tree, so samples leave with removed packages and long-term
calibration has not accumulated, and a Sample Size is the author's stated
minimum (R28).

#### Ownership

##### Owner

The Governance Architect writes this workflow, as its front matter records.
One primary canonical role owns each work unit, as the Contract states.
This workflow names no separate reviewer or approver for itself beyond the
amendment basis under Authority.

##### Review Triggers

A change to this workflow is governance maintenance, which the Contract
admits to Stage 03 when the user approves the exact policy/runtime scope.
The front matter `version` and `updated` fields identify the current revision.

###### Related Documents

- [Bootstrap](../../../.agents/governance/bootstrap.md)
- [Approval Boundaries](../04.quality/approval-boundaries.md)
- [SDLC Gates](sdlc-gates.md)
- [Role Activation](../../../.agents/governance/role-activation.md)
- [Documentation Protocol](documentation-protocol.md)
- Spec Packages (`docs/03.specs/README.md`)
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
