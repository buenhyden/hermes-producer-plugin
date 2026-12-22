---
title: "Scoped Task Contract"
version: "3.0.3"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Scoped Task Contract

## 문서 개요

### 목적과 독자

Document: Scoped Task Contract. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope), [Inputs](#inputs).

### 본문과 규칙

#### Purpose

Give a delegated unit of work a bounded request, so the receiver knows what it
is being asked, what would count as done, where it may act, and when to stop
instead of guessing.

#### Scope

Applies when a role delegates work to a subagent, when a Skill dispatches a
focused investigation, and when a session breaks a Task into a unit it will run
separately. Does not apply to the approval of a protected action, which is a
human decision under its own rule and cannot be delegated through a request.

#### Inputs

The requester supplies every field. A field that cannot be filled is stated as
unknown with the reason, because an unfilled field is where scope silently
expands. An unknown goal, read/write boundary, approval or redaction state
blocks affected writes and any resumable packet; elapsed time is not consent.

| Field | Content |
| --- | --- |
| Question | The one question or outcome this unit exists to produce. If it needs "and", it is more than one unit. |
| Goal and non-goals | The intended result and explicit exclusions that prevent scope expansion during resume. |
| Owning Spec and Task | The Spec Package and Task that own the work and will hold its evidence. |
| Role | The single canonical role the receiver acts as, and therefore its allowed and prohibited changes. |
| Path scope | Concrete repository-relative files the receiver may read and, separately, write, plus the named writer. An empty write list means read-only; overlapping assignments return to the integrator. |
| Approval context | The current approving instruction reference, action and scope, compared by the receiver before protected writes. A request cannot grant that approval. |
| Redaction state | Named sender attestation that the selected request/output content is secret-free; unknown state blocks persistence or transfer. |
| Success criteria | The observable result that ends the unit, stated so that a reader can check it without asking the receiver. |
| Required reads | The current authority the receiver must read before acting, named by path. |
| Source extent | When the request derives from a supplied master, package or prompt: its edition or SHA-256, the selected requirement IDs, and which sections were read and which were not. Otherwise state none. |
| Out of scope | The adjacent work the receiver must not do, especially the improvements it will be tempted to make. |
| Budget | Actual externally enforced or explicitly authorized resource, API retry, token or spend ceilings; technical timeout/cancellation purpose when present. State none applicable when appropriate. No default work-attempt allowance, deadline or reserve approval. Failure does not reset an actual resource limit. |
| Stop conditions | What ends the unit early: an unauthorized protected action, a missing input, an ambiguous question, cancellation, demonstrated lack of progress, or an exhausted actual resource limit. |

A source-derived request connects reviewed external or supplied source evidence
to the adopted design, its concrete Work Unit or action, and meaningful success
and failure checks through the existing Source extent, Required reads and
Success criteria fields. The owning Spec/Plan/Task retains those references;
the request does not duplicate their content. Sufficient bundled research is
reused. No extra research stage, document count, repeated study or new approval
is implied; an inapplicable source or design is identified with its reason.

#### Output Contract

The receiver returns exactly these, and nothing that reads as an instruction to
the requester:

- The answer or the change, stated against the success criteria it was given.
- Evidence, separated from inference and from recommendation. Each claim carries
  its source or the command that produced it, with the exit code where one
  exists.
- Every path it changed, and confirmation that it changed no path outside its
  change scope.
- What it did not do, and why: out-of-scope findings, checks not run with their
  reason, and anything it stopped on.
- Residual risk, preserved partial work and the next action, so the requester
  can decide without re-deriving the state. Cross-session resume uses the
  [Agent Handoff Contract](./agent-handoff.md) and rechecks the live Task/Git
  state instead of treating this request as a resumable packet.

A governed document produced by the unit is shaped by its Stage 99 profile, which
this contract names rather than describes. The receiver resolves the profile
through the Registry.

#### References

The requester lists the current authority in the required-reads field. At a
minimum the receiver reads its own role and the approval boundaries; anything
further is named explicitly rather than left to the receiver's judgement about
what might be relevant.

#### Failure Behavior

- STOP when the question admits more than one reading, and return the readings
  rather than picking one.
- STOP before a protected action lacking current authorization for its exact
  target and scope. Compare existing approval under Approval Boundaries;
  delegation creates neither approval nor a repeat approval requirement.
  Record missing authorization, and do not rephrase the action to evade it.
- STOP when a required read is missing or unreachable, naming what was missing.
- Stop the affected invocation when an actual resource limit is exhausted,
  returning partial results labeled partial. Do not turn a correction counter
  into renewed approval for independently authorized work.
- STOP on a competing writer or uncertain redaction state; preserve the existing
  work and return the unresolved assignment to its integrator.
- Report a check that did not run as not run, with its owner and resume
  condition. A skipped check is never reported as a pass.
- Return an unverified claim labeled unverified rather than omitting it, and
  never present inference as observation.

#### Related Documents

- [Prompt Contracts Index](./README.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Governance Roles](../roles/README.md)
- [Research Brief](../skills/research-brief/SKILL.md), which states its request through this contract
- `scripts/harness/dispatch-subagent.sh`, whose draft instantiates these request fields without authorizing resume
- [Agent Handoff Contract](./agent-handoff.md)
- Stage 99 Registry (`docs/99.templates/registry.json`)

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [References](#references), [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
