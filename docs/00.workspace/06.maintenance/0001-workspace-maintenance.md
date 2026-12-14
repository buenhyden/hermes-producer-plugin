---
title: "Workspace Maintenance"
version: "2.4.1"
type: "governance/workspace-maintenance"
status: "active"
owner: "Ops Manager"
updated: "2026-12-14"
artifact_id: "WS-MNT-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Maintenance

## 문서 개요

### 목적과 독자

Document: Workspace Maintenance. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Ops Manager. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Prerequisites](#prerequisites).

### 본문과 규칙

#### Overview

This procedure operates the workspace governance toolset: its validation
environment and temporary runs, shared memory, session capture and scheduled
analysis. In the Template maintenance workspace these support template
development. A derived workspace uses its own declared toolset and adopted
runtime bindings. The [workspace control-plane view](../02.architecture/01.descriptions/0001-workspace-control-plane.md)
owns the structural relationships; the [product architecture hub](../../02.architecture/README.md)
routes to delivered interfaces and decisions available in that workspace.

Ops Manager owns this operating procedure. Environment preparation, data
handling and common memory behavior remain at the policy owners linked below;
this document describes their current application without becoming another
policy source. A maintenance observation belongs in the affected Task, including
its actual target, result and remaining conditions.

#### Prerequisites

- Work from the intended Git worktree and identify its owning Task and common
  directory before a mutating operation. Linked worktrees share the main
  worktree's state; an independent clone does not acquire that state.
- Use the existing approval scope under [Approval Boundaries](../04.quality/0001-approval-boundaries.md).
  A command preview or passing diagnostic supplies no new authorization.
- Classify required tools with [Environment Readiness](../05.environment/0001-environment-readiness.md).
  An absent optional application stack does not authorize installing one.
- Access memory/capture metadata only within the approved data scope in
  [Data Handling](../04.quality/0002-data-handling.md). Keep source text and private
  runtime files out of the maintenance receipt. Preserve active work, valid
  memory and input packages still required by later prompts.

#### Procedure

##### Assets and Retention

Managed runtime assets live under `.workspace-env/` (pinned validation toolset),
main-worktree `.workspace-memory/` (`identity.json`, `memory.sqlite3`,
`capture.sqlite3`, and `analysis.sqlite3` under
`.agents/governance/shared-memory-contract.json` `2.0.0`), and transient
`.workspace/**` outputs. Retention caps stay owned by
[Memory and Context](../../../.agents/governance/memory-and-context.md)
(selected event text <= 16 KiB, content <= 30 days, metadata <= 90 days,
body store <= 256 MiB, redacted summary <= 4 KiB, candidates <= 90 days after
creation or <= 30 days after decision). Never delete `.workspace-memory/` or
`.worktrees/` via wildcard cleanup (`scripts/lib/cutover_readiness.py`).

##### Inspection and Analysis Procedure

1. Inspect local readiness with `bash scripts/ws.sh setup` and, when the owned
   validation environment is relevant, `bash scripts/ws.sh env doctor`.
   Setup reports prerequisites and hook activation without installing tools;
   doctor reports the toolset, isolation probe and owned run states. Resolve a
   missing selected prerequisite through Platform Engineer. Report an isolation
   failure as unavailable isolation rather than a successful validation run.

2. Prepare only the declared validation toolset when its installation is in
   scope. Inspect `bash scripts/ws.sh env install` before the approved
   `bash scripts/ws.sh env install --apply`; use `env update` and its explicit
   apply form for a requested lock update. Expect an owned toolset matching the
   committed hash lock. A failed installation retains or recovers the previous
   owned environment. Stop on `ENV_FOREIGN` or `ENV_BUSY`; Platform Engineer
   resolves ownership or the active holder rather than deleting an environment
   by hand. These operations do not install tools on every commit or change
   shell profiles.

3. Inspect orphan validation runs with `bash scripts/ws.sh env cleanup`.
   Confirm the listed runs are this workspace's finished temporary copies and
   that needed evidence is already in the Task. Apply the approved removal with
   `bash scripts/ws.sh env cleanup --apply`. Expect only owner-marked runs with
   free locks to disappear; running, unmarked and foreign directories remain.
   A retained run that is still needed is not cleanup input. An unexpected
   marker or lock result returns to Platform Engineer without a broad delete.

4. Inspect the already authorized state through
   `python3 scripts/harness/memory-store.py usage`,
   `python3 scripts/harness/session-capture.py status` and
   `python3 scripts/harness/session-analysis.py status` as applicable.
   Record aggregate usage, completeness/gaps and run state rather than source
   text. Capture and analysis status can initialize database metadata or
   normalize directory permissions; they are not promised to be pure reads.
   They initiate no model analysis. Missing state is unavailable, not evidence
   of successful capture. Platform Engineer investigates collector/schema
   errors; provider delivery or trust gaps require the actual provider owner.

5. Check scheduled analysis through the analysis status and
   `python3 scripts/harness/session-analysis.py notice`. A blank notice is not
   proof that a timer or database exists. The `timer` field is a recorded
   binding, not proof that the user unit is active: Infra DevOps checks that
   exact root-bound user unit and its run history when installation is in doubt.
   Verify the observed run's `trigger`, timestamps, state and source scope.
   A manual call is not evidence of a scheduled execution. Failed, stopped,
   abandoned or overdue runs return to Platform Engineer and Infra DevOps with
   the actual error and target; a local fixture cannot resolve that observation.

   `python3 scripts/harness/session-analysis.py status --effects` reads the
   same store without writing it or calling a model. It reports runs by state,
   the duration distribution of runs that made a model call, the
   CLI-reported cost (not billing) with unknown-cost runs counted by state,
   and each candidate's chain: source events, hypothesis, the user's `decide`
   review, the Task, that Task's state and its effect. Every effect is
   `unobserved` with its reason, for example awaiting review, not a Task, the
   Task not completed or unavailable, or recurrence not measurable from
   existing records once the Task completes. It is never counted as a success
   or a failure. From a linked worktree the Task is read from the main
   checkout, whose branch decides its state. A candidate is a
   hypothesis: its review chooses memory, a Task or rejection, and the Task,
   not the analysis, owns any change, its checks and any effect observation.
   Decided candidates expire at most 30 days after their decision.

   The copied implementation currently defaults to a daily 03:00 Asia/Seoul
   slot, a unit name derived from the workspace root, a 64 KiB input bound and
   at most three attempts per run through the existing headless Claude path.
   Each attempt requests a USD 0.50 CLI budget; this is not a billing guarantee.
   These describe the source defaults, not an installed timer, successful run
   or every derived project's adopted configuration. The source owners are
   `scripts/harness/session-analysis.py` and `scripts/lib/session_analysis_support.py`.
   This procedure adds no timer or model call. A timer installation preview
   uses `python3 scripts/harness/session-analysis.py install-timer`; applying or
   removing that exact binding requires its existing scoped authorization.
   Confirm the preview's root-bound unit and selected `ExecStart` script path.

##### Recovery and Rollback

6. For an approved shared-memory schema cutover, first keep the compatible
   selected source available at its previewed `ExecStart` path throughout the
   timer handoff. Infra DevOps records the selected unit's enabled and active
   state, stops that timer and its service, and verifies both are inactive;
   stop if another consumer can still write either store. From the selected
   worktree, preview `python3 scripts/harness/memory-store.py migrate --to-schema 3`
   and `python3 scripts/harness/session-analysis.py migrate`. The memory preview
   takes a cooperative lock and opens the store for writing, so it is a dry run
   of the transition, not a pure read. Confirm the reported source schemas,
   available backup space and recovery path before applying either migration.

   Apply `python3 scripts/harness/memory-store.py migrate --to-schema 3 --apply`
   and `python3 scripts/harness/session-analysis.py migrate --apply` only to that
   quiesced binding. Expect the memory command to report schema 3 and a verified
   fixed backup, and the analysis command to report schema 2 and its verified
   schema 1 backup. Check both live databases and backups for integrity,
   the memory workspace identity, the analysis binding and equivalent retained
   record counts/content without
   printing bodies into the Task. A failed or incomplete check leaves the timer
   stopped for the store owner and Infra DevOps to recover from the verified
   pre-migration copies. Do not resume the older executable against upgraded
   stores or use those copies to resurrect content after a later erase.

   Preview `python3 scripts/harness/session-analysis.py install-timer` again,
   confirm the same unit identity, schedule and limits with `ExecStart` at the
   compatible selected source, then use its approved `--apply` form. That form
   enables and starts the timer, so Infra DevOps first checks whether a missed
   persistent slot would immediately invoke the model; if so, defer `--apply`
   rather than cause an unplanned paid run. Verify the installed unit and
   reconcile its prior active/enabled state only after both migrations and the
   executable path pass. An installation or state check does not prove a
   scheduled run. Keep a failed cutover stopped and record its recovery owner
   and trigger in the owning Task.

7. Review the exact data target before an approved corrective operation.
   `python3 scripts/harness/memory-store.py backup` refreshes the fixed verified
   backup and retains its predecessor on failure. Use it only when that backup
   write is in scope; an error does not authorize an invented restore command.
   Session withdrawal is the existing provider/session-specific `withdraw`
   command in `session-capture.py`. Its preview can collect pending spool data;
   only its explicit `--apply` removes the selected stored text and records
   refusal of later capture for that session. It does not establish removal
   from native transcripts, Git history, memory copies or backups. Candidate
   listing can purge candidates whose sources were withdrawn; promotion still
   requires the user's reviewed `decide` action under the common owner. An
   approved memory erase fences the owned fixed memory and analysis backups;
   after erasure those copies are not pre-erase rollback sources.

8. Remove only this task's finished diagnostic copies and temporary outputs:
   probes, one-off scripts and tests, dumps, traces, scratch clones and
   previews, merged local branches whose tip equals the merged pull-request
   head, and empty run state. First move any durable conclusion to its owner.
   Preserve active work, valid memory and persistent regression assets, fixed
   recovery copies a store keeps by design, and another task's or package's
   material, which its own owner disposes of. Never delete through a symlink
   or mount, outside the owned path, or by host-wide prune. Material kept to
   recover a failure names its owner, resume point and deletion condition in
   the owning Task; no indefinite archive is the default. In the
   Template maintenance package, retain required inputs through their final
   P17 use; another workspace follows its own recorded input lifetime. The
   capture and analysis code enforce the retention that
   [Memory and Context](../../../.agents/governance/memory-and-context.md)
   states: at most 16 KiB of selected text per event, content kept 30 days and
   metadata 90 days, a 256 MiB body store, a 4 KiB redacted summary, and
   candidates expired 90 days after creation or 30 days after their decision.
   Expiry runs inside collection and analysis; this step deletes nothing by
   hand. Scoped memory erasure stays with its approved owner; locate the
   actual records through the [Spec Packages hub](../../03.specs/README.md),
   rather than treating an old execution record as operating policy.
   Rebaselining or hiding a record from default reads is not physical erasure.
   A broader cleanup remains with its named owner and approved exact targets.

##### Stop Conditions

Stop immediately and escalate to Platform Engineer or Infra DevOps without
manual deletion or forced retry when any of the following occur:

- `ENV_FOREIGN` or `ENV_BUSY` during toolset installation, update, or cleanup.
- Active writer or unquiesced timer/service detected before a schema cutover or
  memory backup/erasure (`STATE_DISALLOWED` or `WRITE_FENCED`).
- Integrity verification fails on a live store or fixed pre-migration backup.
- A missed persistent timer slot would trigger an unplanned paid model run.
- Any cleanup target resolves through a symlink, outside the owned path, or
  into `.workspace-memory/` or `.worktrees/`.

#### Validation

Check this document against its registered form with
`python3 scripts/validation/documents.py contracts --mode paths --path docs/00.workspace/06.maintenance/0001-workspace-maintenance.md`.
Check its links and the affected owner/index consumers through the current
changed route. No new validation wrapper is needed.

For an actual maintenance execution, record the command, affected workspace,
expected and observed result, failure owner and recovery condition in the
owning Task. Before/after evidence must show that running or foreign state was
preserved. A drafted command is not an executed operation; configured hooks
and timer files are not native/runtime success or user acceptance.

Document review checks the commands and side effects against their current
implementation. It is separate from installation, cleanup, backup, withdrawal,
scheduled analysis and paid/native execution. SRE Ops receives any reliability
or incident concern; Ops Manager keeps this procedure aligned after its owner
changes implemented behavior.

#### References

- [Environment Readiness](../05.environment/0001-environment-readiness.md): toolset,
  isolation and preparation authority.
- [Memory and Context](../../../.agents/governance/memory-and-context.md): shared
  memory, capture, analysis and approval meaning.
- [Data Handling](../04.quality/0002-data-handling.md): protected-data boundary.
- [Script inventory](../../../scripts/README.md): current command owners.
- [Validation environment](../../../scripts/setup/validation-env.py),
  [capture](../../../scripts/harness/session-capture.py),
  [analysis](../../../scripts/harness/session-analysis.py),
  [analysis support](../../../scripts/lib/session_analysis_support.py),
  [provider observability](../../../scripts/lib/provider_observability.py) and
  [cutover readiness](../../../scripts/lib/cutover_readiness.py): actual
  operational consumers.
- [Product Architecture hub](../../02.architecture/README.md): available
  architecture and ownership decisions.
- [Spec Packages hub](../../03.specs/README.md): navigation to the affected
  workspace's actual execution, checks and acceptance records.
- [Registry hub](../../99.templates/README.md): current document-form owner.

## 적용과 확인

### 적용 방법

Application: [Procedure](#procedure).

### 확인 기준

Verification and decisions: [Validation](#validation).

## 관계와 출처

### 관련 문서

Related documents: [References](#references).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
