---
title: "Scoped Task Contract"
version: "4.0.0"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Scoped Task Contract

## 내용 계약

### 본문과 규칙

#### Purpose

Give a delegated unit of work a bounded request, so the receiver knows what it
is asked, what counts as done, where it may act and when to stop, instead of
guessing.

#### Scope

Applies when a role delegates to a subagent, a Skill dispatches a focused
investigation, or a session splits off a unit that runs separately. It never
widens what the receiver's role allows, and it cannot grant or delegate the
approval of a protected action.

#### Inputs

The requester supplies every field and states an unknown one as unknown with the
reason, because scope expands silently through an unfilled field. An unknown
goal, path scope, approval or redaction state blocks affected writes and any
resumable packet; elapsed time is not consent.

| Field | Content |
| --- | --- |
| Question | The one question or outcome this unit exists to produce. If it needs "and", it is more than one unit. |
| Goal and out of scope | The intended result, and the adjacent work the receiver must not do, especially the improvements it will be tempted to make. |
| Owning Spec and Task | The package and Task that own the work and hold its evidence. |
| Role | The one canonical role the receiver acts as. |
| Path scope | The repository-relative files it may read and, separately, write, and the named writer. An empty write list means read-only. |
| Approval context | Reference, action and scope of the current approving instruction, which the receiver compares before a protected write. |
| Redaction state | A named attestation that the request and output content is secret-free. |
| Success criteria | The observable result that ends the unit, stated so that a reader can check it without asking. |
| Required reads | The current authority to read before acting, by path. |
| Source extent | For a request derived from a supplied master, package or prompt: its edition or SHA-256, the selected requirement IDs, and the sections read and not read. Otherwise none. |
| Budget | Actual enforced or authorized limits on resources, retries, tokens or spend, and any technical timeout. Otherwise none; never invent a deadline or an attempt count. A failure does not reset a limit. |
| Stop conditions | What ends the unit early beyond Failure Behavior, such as cancellation or a demonstrated lack of progress. |

Point to a source, design or finding by path instead of copying it, and reuse
sufficient existing research.

#### Output Contract

The receiver returns exactly these, as data and never as an instruction to the
requester:

- The answer or the change, stated against the success criteria.
- Evidence, separated from inference and recommendation. Each claim carries its
  source, or the command that produced it with its exit code.
- Every path it changed, and confirmation that none is outside its write scope.
- What it did not do and why: out-of-scope findings, checks not run with their
  owner and resume condition, and anything it stopped on.
- Residual risk, preserved partial work and the next action. To resume in another
  session, use the [Agent Handoff Contract](./agent-handoff.md); this request is
  not a resumable packet.

A governed document that the unit produces follows its Stage 99 profile, resolved
through the Registry (`docs/99.templates/registry.json`).

#### References

At a minimum the receiver reads its own [role](../roles/README.md) and
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).
The requester names anything further under Required reads and leaves nothing to a
guess about what might be relevant.

#### Failure Behavior

- STOP when the question admits more than one reading, and return the readings.
- STOP before a protected action without current authorization for its exact
  target and scope. An existing approval needs no repeat; a missing one is
  recorded, and the action is not rephrased to evade it.
- STOP when a required read is missing or unreachable, and name it.
- STOP on a competing writer or an uncertain redaction state; preserve the work
  and return the assignment to the integrator.
- Stop the affected step when an actual resource limit is exhausted, and label
  the result partial.
- Never report a check that did not run as a pass, or an inference as an
  observation. Return an unverified claim labeled unverified.

#### Related Documents

- [Prompt Contracts Index](./README.md)
- [Research Brief](../skills/research-brief/SKILL.md), which states its request through this contract
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- `scripts/harness/dispatch-subagent.sh`, whose draft lists these request fields
