---
title: "Agent Handoff Contract"
version: "7.1.3"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Agent Handoff Contract

## 문서 개요

### 목적과 독자

Document: Agent Handoff Contract. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope), [Inputs](#inputs).

### 본문과 규칙

#### Purpose

Let a receiver resume one bounded assignment from current Task evidence and
public working state. A handoff transfers context, never human authorization
or another provider's private session state.

#### Scope

Applies across runtimes, sessions and worktree owners. The receiving action
remains subject to its canonical role and current approval. A packet bound to
another repository or worktree is re-derived there after reconciliation; it is
not accepted by ignoring an identity mismatch.

#### Inputs

The Task's Scope > Inputs and Authority section owns one fenced JSON object with a
`handoff_assignment` member. The external assignment file supplied to the
checker contains that member's value and must equal the current Task record.
The Task retains its existing Baseline Git revision evidence row; do not add a
second baseline ledger. Registry owns Task document shape.

| Assignment field | Required meaning |
| --- | --- |
| `goal`, `non_goals`, `success_criteria` | One concrete outcome, explicit exclusions and an observable completion condition. |
| `role`, `writer` | Canonical responsibility and the one named writer for this assignment. |
| `read_paths`, `write_paths`, `changed_paths` | Explicit repository-relative files; writes stay inside approval and changed files stay inside the write list. An empty write list is read-only. |
| `approval` | Current receipt with `reference`, ISO `date`, `action` and exact `scope`. A Task with execution items also requires the authorized in-progress `item_id`. The receipt does not authenticate the human instruction. |
| `verification` | Each observed `command`, integer `exit_code` and `revision` selector `BASE` or `HEAD`. A `HEAD` entry also requires `attested_current: true` from the sender. |
| `redaction` | `attested: true` and a named `attestor`, after checking the selected content is secret-free. Unknown classification blocks persistence. |
| `budget` | Optional historical compatibility metadata only. Remaining iterations and retry counts never gate currently authorized execution; no work deadline, reserve or attempt-budget reapproval is required. |
| `blockers`, `not_run` | Explicit lists, including empty ones. Each not-run check names `check`, `owner` and `resume_condition`. |
| `partial_result`, `next_action` | Work to preserve and the next authorized step, including what must not be replayed. |
| `local_assignments` | Supplied writer/path assignments used to detect a local overlapping writer; this is not a global lock. |
| `selected_facts` | Explicit list of admitted common-knowledge files, or an empty list making no fact claim. Their review and freshness follow Memory and Context. |

The checker derives repository/common-Git identity, worktree, branch, owning
Spec/Task IDs, baseline/current commits and hashes of the Task, its Spec and
Plan, the Registry, selected read paths, changed paths and selected facts.
The baseline must remain an ancestor of current HEAD. The packet binds each
verification selector to its actual baseline or HEAD hash.
`BASE` describes historical baseline evidence; `HEAD` is reserved for evidence
actually observed on the current state. Sender attestation is required because
resolving a selector cannot prove that a historical command ran on those bytes.
Do not change an old result to `HEAD` to make an otherwise stale packet pass.

#### Output Contract

##### Native Request Intake

The private output root is `.workspace/repo-support/dispatch/native-brief/`.
Each hashed provider/workspace/session binding owns only its current request
and empty lock file; existing release projection excludes these transient files.

Follow [SDLC intake](../../docs/00.workspace/03.process/0006-sdlc.md#contract)
for request understanding and authority. A supported `UserPromptSubmit` hook
calls `scripts/harness/native-request-brief.py hook --provider <provider>`.
It binds the delivered prompt digest and provider/workspace/session/turn into
the existing four-field private current-request file and returns its reference
to this turn. It stores no raw prompt and does not read a transcript or memory
to infer the current request. Session capture remains a separate silent hook.

Use the returned current-request path for the existing commands below. First
compare the actual user request with current Task, source and material inputs;
then send a separate user-visible assistant message with the concise
understanding and current request_ref before invoking a write/edit tool or a
shell command that changes files. Internal reasoning, tool arguments and a
final response after writing do not supply that preceding message.
When the caller already supplied verified current Task/source facts, an initial
brief may cite that provenance and list the receiver's pending checks. Do not
claim those files were independently read; compare the actual inputs before
mutation and update the understanding if a material discrepancy appears.
Use the execution surface's supported message channel: assistant text on the
CLI text path, or `SendUserMessage` on Claude CLI when `--brief` is enabled
and the message tool is actually available.
A message-tool invocation alone is not delivery; its successful result and
the actual message content supply that surface's display evidence.
Do not equate an injected context or `discovered`/`ready` result with display.
Record actual native event/message/mutation ordering only in the owning Task's
representative capability evidence, not a screenshot gate on ordinary work.

Same-text new turns have distinct identities. Repeated delivery with the same
native key and content is idempotent; a reused key with changed content is an
identity conflict. When a provider supplies no usable turn key, each delivery
gets a fresh nonce and duplicate detection is unavailable. Opaque keys do not
authenticate out-of-order replay; the caller must compare the actual current
event/request independently. No history database is created to infer approval.

An unavailable or failed native intake directs the caller to the explicit
current-request contract below; never reuse an old file merely because it
exists. Unsupported execution surfaces use that fallback and remain separately
unobserved. Partial ambiguity stays in its affected Task assignment; an
independent assignment can use its own valid brief without changing the strict
validator. After an evidence-only change, assess impact, re-project the affected
hash/baseline through the same commands and briefly confirm retained scope;
do not fabricate current verification or repeat unaffected research.

##### Explicit Task Binding

Use `scripts/harness/validate-handoff.py` from the current worktree. After
read-only discovery, use one brief for the confirmed request, Task, paths and
checks. Keep source facts and assumptions distinct. Ask only about an unresolved
choice that affects execution. An independent scope can continue on its own
brief while the affected scope waits.

Provide a repository-confined private JSON request record with exactly
`request_ref`, `request_revision`, `request_digest` and `state`. The digest is
the lowercase SHA-256 of the current request supplied through the authorized
channel. The state is `active` or `withdrawn`. Keep the raw request out of the
file. The receiving caller obtains current identity and withdrawal state
independently from the sender's description and from memory.

```bash
python3 scripts/harness/validate-handoff.py prepare-brief --task <task-path> --assignment <assignment-json> --request <current-request-json> --risk <risk> --output .workspace/repo-support/dispatch/<brief>.json
```

The command projects a `discovered` BriefRecord from the Task with no approval
claim beyond its reference. Brief risk must meet or exceed the current Task's
Review risk. Preparation and admission reject a lower classification. Review
facts, assumptions, constraints and questions.
Set the record to `ready` only once the actual request is understood and the
affected scope has no unresolved question. Keep the private record ignored.
The sender creates a new packet with the reviewed brief and current request:

```bash
python3 scripts/harness/validate-handoff.py create --task <task-path> --assignment <assignment-json> --brief <brief-json> --request <current-request-json> --output .workspace/repo-support/dispatch/<packet>.json
```

Use the same inputs in `bash scripts/ws.sh dispatch <type> <slug> --task <task-path>
--assignment <assignment-json> --brief <brief-json> --request <current-request-json>`.
A generated packet remains an input to handoff. For acceptance, first compare
the human instruction, including its current scope, revision and withdrawal.

```bash
python3 scripts/harness/validate-handoff.py accept --task <task-path> --assignment <assignment-json> --brief <brief-json> --request <current-request-json> --packet <packet-path> --confirm-authorization <current-approval-reference>
```

Before the affected write, pass its real action and paths to the same checker.
Repeat `--write-path` for several paths under one authorized action.

```bash
python3 scripts/harness/validate-handoff.py check-brief --task <task-path> --assignment <assignment-json> --brief <brief-json> --request <current-request-json> --action <approved-action> --write-path <path> --confirm-authorization <current-approval-reference>
```

Format 3 binds the brief and current repository state. Re-derive earlier packets
using the current request before resuming. The explicit checker does not launch
a model, intercept a native tool or acquire human authority. Native chooser
trust and the underlying permission or sandbox still apply.

Exit `0` reports the checked structure plus the caller's attestations; it does
not grant approval or prove secret freedom. Exit `2` is incomplete and stops
resume. Before writing, the receiver records its role, next-action approval
classification, identity/hash comparison and any stale or unresolved field in
the owning Task. A read-only receiver returns this record to the Task owner.

Resume requires current Spec and Plan authorization, safe typed direct-parent
identity/path resolution, and actual in-progress work from the shared Task and
package execution consumers under the Registry contract. Both parents must be approved; re-review preserves Task facts while stopping active execution and completion. A blocked item stops its affected handoff and overall completion; another authorized in-progress item may continue. Invalid execution
or evidence input is unavailable; an item's state grants no additional
permission. A read-only execution view does not create a saved parent summary
or refresh evidence merely because the packet is new.

Completed Tasks stop automatic resume. Reconcile their actual recorded evidence
and reachable commit history with the integrator; never reopen or replay work
because a packet still names it. A live-state mismatch requires a new projection
from the reconciled Task, not an edit to the old packet's hashes.

Packets are ignored convenience projections, not a second progress store.
`dispatch-subagent.sh` draft/dry-run output remains non-resumable until this
check has succeeded. `collect-context.sh` produces diagnostics only; it does
not establish Task assignment, baseline or permission to resume.

#### References

Read the current Task and its authority paths, the receiving role,
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md),
[Memory and Context](../governance/memory-and-context.md) and
[Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md). Treat the sender's summary and
attestations as claims to verify. No provider memory or private conversation
store supplies missing fields.

#### Failure Behavior

- Stop affected writes when identity, HEAD, Task assignment, approval scope or
  a selected input, changed-file or fact hash is stale. Preserve partial
  work and return the conflict to the integrator without overwriting another
  writer.
- Missing mandatory fields, failed verification and not-run checks remain
  explicit. A packet cannot turn incomplete acceptance into a pass.
- Refuse overlapping named local writers. The checker sees only assignments
  supplied to it; unlisted workers and remote machines require coordination.
- Refuse persistence or transfer without a sender redaction attestation. Never
  carry credentials, private provider stores, authentication state or sensitive
  logs; scanners and hashes do not establish absence of all secrets.
- A missing tool, unreadable source or technical IO failure preserves the
  failure and partial result. Retry only after the cause changes inside the
  current approved scope and actual resource/cancellation conditions; do not silently regenerate state.
- Refuse a selected fact that is expired, unreviewed, source-changed,
  invalidated or erased. External invalidation, claim truth and sensitivity
  still require owner review beyond the local record check.

#### Related Documents

- [Prompt Contracts Index](./README.md)
- [Memory and Context](../governance/memory-and-context.md)
- [Spec-Driven SDLC](../skills/spec-driven-sdlc/SKILL.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Provider Support Matrix](../governance/provider-support.md)
- [Scoped Task Contract](./scoped-task.md)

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
