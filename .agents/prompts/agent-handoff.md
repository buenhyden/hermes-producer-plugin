---
title: "Agent Handoff Contract"
version: "8.0.0"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Agent Handoff Contract

## 내용 계약

### 본문과 규칙

#### Purpose

Let a receiver resume one bounded assignment from current Task evidence and
public working state. A handoff transfers context, never human authorization
or another provider's private session state.

#### Scope

Applies across runtimes, sessions and worktree owners.
[Native Request Intake](#native-request-intake) applies to every request that
leads to a write. The receiver stays bound by its canonical role and current approval. A packet bound to
another repository or worktree is re-derived there, never accepted by ignoring
the identity mismatch.

#### Inputs

The Task's Scope > Inputs and Authority section owns one fenced JSON object with
a `handoff_assignment` member. The assignment file given to the checker holds
that member's value and must equal the Task record. The checker rejects a
missing or unknown field. The Task keeps its existing Baseline Git revision
evidence row; add no second baseline ledger.

| Assignment field | Required meaning |
| --- | --- |
| `goal`, `non_goals`, `success_criteria` | One outcome, a nonempty list of exclusions and an observable completion condition. |
| `role`, `writer` | The canonical role ID and the one named writer. |
| `read_paths`, `write_paths`, `changed_paths` | Repository-relative files. Writes stay inside the approval scope, and changed files equal the dirty files of the write list. An empty write list is read-only. |
| `approval` | `reference`, ISO `date`, `action` and `scope` list; a Task with execution items also needs the in-progress `item_id`. It does not authenticate the human instruction. |
| `verification` | For each run `command`, integer `exit_code` and `revision`: `BASE` for baseline evidence, `HEAD` for a run on the current state, which also needs `attested_current: true`. Never relabel an old result as `HEAD`. |
| `redaction` | `attested: true` and a named `attestor` who checked that the content is secret-free. |
| `blockers`, `not_run` | Lists, empty when none. A blocker names `issue`, `owner` and `resume_condition`; a not-run check names `check`, `owner` and `resume_condition`. |
| `partial_result`, `next_action` | Work to preserve, and the next authorized step with what must not be replayed. |
| `local_assignments` | Known `writer` and `paths` pairs, used to detect a local overlap; not a global lock. |
| `selected_facts` | Admitted common-knowledge files, or an empty list. [Memory and Context](../governance/memory-and-context.md) owns their review and freshness. |

An older record may still hold `budget`; it gates nothing and needs no
reapproval. Do not add it to a new one. The checker itself derives the repository, worktree, branch, commits and file hashes.

#### Output Contract

##### Native Request Intake

[SDLC intake](../../docs/00.workspace/03.process/0006-sdlc.md#contract) owns what
the brief covers and the authority behind it.

1. **Get the current request.** The `UserPromptSubmit` hook
   `scripts/harness/native-request-brief.py` returns its `request_ref` and a
   private request file under `.workspace/repo-support/dispatch/native-brief/`,
   which holds a digest, not the prompt. When it returns nothing, as on native
   Windows or a surface without the hook, or reports intake unavailable, use the
   request record under [Explicit Task Binding](#explicit-task-binding). Never
   reuse an old file.
2. **Compare** the user's actual request with the Task, sources and inputs. Facts
   that the caller verified may be cited as such; do not claim to have read them,
   and check them before the write.
3. **Show the brief** as a separate user-visible message with the current
   `request_ref`, before the first tool call that changes a file. Reasoning, tool
   arguments, hook context, a `ready` record and a final answer after the write
   do not count. Claude CLI with `--brief` uses `SendUserMessage`, and only its
   successful result counts; other surfaces use assistant text.
4. **Continue** each scope that has no open question; only the ambiguous scope
   waits. After an evidence-only change, rerun the commands for the affected
   hashes and confirm the scope briefly.

The same text in a new turn is a new request. The keys detect a repeated
delivery but not a late replay, so compare the actual request yourself.

##### Explicit Task Binding

Run `scripts/harness/validate-handoff.py` from the current worktree. Its private
files stay under `.workspace/repo-support/dispatch/`, which Git ignores.

The request record is JSON with exactly `request_ref`, `request_revision`,
`request_digest` (lowercase SHA-256 of the current request) and `state`
(`active` or `withdrawn`). Take the identity and state from the authorized
channel, not from the sender or memory, and leave the raw request out.

Every command takes `--task <task-path> --assignment <json> --request <json>`;
all but `prepare-brief` also take `--brief <json>`.

| Step | Command and further options | Use |
| --- | --- | --- |
| 1 | `prepare-brief --risk <risk> --output <brief>` | Project a `discovered` brief. Its risk may not be lower than the Task's Review risk. Review it, and set `ready` only when no question is open for the affected scope. |
| 2 | `create --output <packet>` | The sender binds the brief to the current state. `bash scripts/ws.sh dispatch <type> <slug> --task <task-path> --assignment <json> --brief <json> --request <json>`, in this order, does the same. |
| 3 | `accept --packet <packet> --confirm-authorization <approval-reference>` | The receiver first compares the human instruction, its scope and any withdrawal. |
| 4 | `check-brief --action <action> --write-path <path> --confirm-authorization <approval-reference>` | Run before the affected write; repeat `--write-path` for each path. |

Exit `0` confirms structure and the caller's attestations; it grants no approval
and proves no secret freedom. Exit `2` stops the resume. The checker starts no
model and replaces no native permission or sandbox.

Before writing, the receiver records in the owning Task its role, approval
classification, identity and hash comparison, and any stale field. A read-only
receiver returns this record to the Task owner.

Resume needs an approved Spec and Plan and in-progress work in the Task. A
blocked item stops its own handoff and overall completion, not another
authorized item. A completed Task is never reopened because a packet names it.
When live state differs, create a new packet from the reconciled Task; never
edit the hashes of the old one.

Packets are projections, not a progress store. Output of `dispatch-subagent.sh`
without the four files, and of `collect-context.sh`, cannot be resumed.

#### References

Read the current Task and its authority paths, the receiving role,
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md),
[Memory and Context](../governance/memory-and-context.md) and
[Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md). Treat the
sender's summary and attestations as claims to verify.

#### Failure Behavior

- Stop the affected writes when identity, HEAD, assignment, approval scope or a
  hash is stale. Preserve partial work and return the conflict to the integrator.
- Keep missing fields, failed checks and not-run checks explicit. A packet never
  turns incomplete acceptance into a pass.
- Refuse overlapping named writers. Unlisted workers and other machines need
  coordination, because the checker sees only what it is given.
- Refuse to store or transfer content without a redaction attestation. Never
  carry credentials, private provider stores, authentication state or sensitive
  logs.
- On a missing tool, unreadable source or IO failure, keep the failure and the
  partial result. Retry only after the cause changes, inside the approved scope.
- Refuse a selected fact that is expired, unreviewed, source-changed, invalidated
  or erased. Its truth and sensitivity still need owner review.

#### Related Documents

- [Prompt Contracts Index](./README.md)
- [Scoped Task Contract](./scoped-task.md)
- [Spec-Driven SDLC](../skills/spec-driven-sdlc/SKILL.md)
- [Memory and Context](../governance/memory-and-context.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Provider Support Matrix](../governance/provider-support.md)
