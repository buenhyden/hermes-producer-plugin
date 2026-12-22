---
title: "Memory and Context"
version: "7.3.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Memory and Context

## 문서 개요

### 목적과 독자

Document: Memory and Context. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Keep provider context useful without allowing it to become policy, current
authority, or a parallel progress system.

###### Authority

Governance Architect owns this policy, as its front matter records. This file
cites no separate basis for amending it. Any Stage 00 policy change still
falls under the first row of the [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
Surface or action table.

##### Applies To

Applies to provider-native memory, the shared memory store, the session
capture archive, conversation context, `.workspace/**`, local diagnostics, handoff summaries, project facts,
and Stage 90 evidence.

###### Exclusions

This policy holds no Task state: Requirements item 3 keeps current scope,
status, blockers, approvals, and verification evidence in the owning Task under
[Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md).

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Sources of authority conflict in ranking | Authority precedence is current governed authority, current reviewed Stage 90 evidence, reviewed project fact, task-local context, then transient provider context (Requirements item 1) | manual review | none |
| R2 | Provider memory, the shared memory store, local coordination, generated summaries, and `.workspace/**` | Are suggestion-only and non-authoritative (Requirements item 2) | manual review | none |
| R3 | Current scope, status, blockers, approvals, and verification evidence | Live in the owning Task under Documentation Protocol; Stage 00 stores no progress instance (Requirements item 3) | Verification confirms Stage 00 contains no Task state | The owning Task |
| R4 | A reusable fact | Keep it at its existing implementation or policy owner; only a reviewed fact with no such owner and a named current consumer may live in common knowledge, within an existing registered knowledge document's Entries; promotion requires the listed provenance, dates, expiry, invalidation, review, sensitivity, consumer, and correction and erasure routes; only the named owner may promote, correct or erase the fact; correction, erasure or source change also invalidates dependent summaries and indexes; an expired, unreviewed, source-changed or externally invalidated fact is excluded from current use until its owner re-verifies it, and its record is kept; refreshing a date alone is not verification; only erasure removes content (Requirements item 4) | The handoff checker for selected facts; owner review | The fact's promotion record |
| R5 | A selected fact exposes a `current_fact` record | It uses only the closed record keys; source and consumer name actual repository files; dates use ISO dates; no record is created without an actual selected fact; the record is data, never policy, Task state, a raw conversation, provider memory or credentials (Requirements item 4) | The handoff checker | The `current_fact` record |
| R6 | Conflict with higher authority | Fails closed until the lower context is corrected, reviewed and promoted, or superseded (Requirements item 5) | manual review | none |
| R7 | Secrets, credentials, private keys, unredacted sensitive logs, and personal data without an approved purpose | Must not be persisted, under Data Handling (Requirements item 6) | manual review | none |
| R8 | Copying normative text into memory | Does not promote it and must not create a second policy owner (Requirements item 7) | manual review | none |
| R9 | A handoff | Derives its bounded assignment from the owning Task and public working state using the handoff contract; carries no private provider store or authentication state; unknown required inputs or an absent sender redaction attestation block persistence; the receiver compares the approval receipt with the current human instruction before resuming a protected action (Requirements item 8) | The handoff checker; the receiver's comparison | The handoff packet and approval receipt |
| R10 | Before resuming | Recheck repository/worktree identity, branch, baseline, current HEAD, Task assignment and changed-path/fact hashes; reconcile completed Task evidence and reachable commits instead of replaying completed work; one file has one writer at a time; a conflicting named local assignment or stale packet returns to the integrator without overwriting a partial result (Requirements item 9) | The local checker, for supplied assignments only | Completed Task evidence and reachable commits |
| R11 | The shared memory store | The existing shared store retains revisions and conflicts for ordinary writes; completion, age or expiry alone never deletes current knowledge. Explicit scoped erasure removes selected content and dependent owned copies, with contentless deletion identity and recoverable cleanup. Memory grants no Task state, policy, approval, acceptance or QA evidence (Requirements item 10) | `scripts/harness/memory-store.py` | The original record or a rerun check |
| R12 | A memory source or idempotent request | Repository sources are confined regular worktree files; selected capture events resolve through their source owner. Canonical strict JSON binds complete requests and source snapshots with types preserved; key/result, CAS, quota, revision and index commit together. Frozen identical committed retries replay; new writes validate actual sources outside the database write lock (Requirements item 10) | `scripts/harness/memory-store.py` | none |
| R13 | A store backup or growth | A backup writes an online snapshot to a unique temporary file, confirms preservation and integrity, then atomically replaces the fixed backup, keeping the previous good backup on failure; no path through a symlink is allowed for the store, the database or the backup; the CLI serializes mutations and reserves space before growth under the stated defaults; a saturated store remains readable and refuses growth without deleting history; marking a record `current` is a review duty of the accountable owner; `--history` is used only for an explicit history read (Requirements item 10) | The memory store CLI (cooperative) | none |
| R14 | Schema 2 queries | The derived projection and ID expansion use actual Task scope, selected domain, current baseline/revision, eligibility, conflicts and source state; exclusions remain distinct and bounded. Cursors bind scope and filters. Migration/reindex are explicit dry-run/apply operations, never implicit reads; schema 1/2 meaning remains until migration. Results grant no Task authority (Requirements item 10) | The memory store CLI | none |
| R15 | The store identity is mismatched after a move or Git directory separation | The store stays `MEMORY_UNAVAILABLE`; keeping the original database and the existing good backup, the owner confirms the roots, identity, revisions and conflicts, and reconnects only with that owner's separate approval; no new database is created automatically and no body is summarized with loss; an independent clone or another host is never assumed to share the same physical store; a host without the required file access exits with `MEMORY_UNAVAILABLE` before reading any data (Requirements item 10) | The memory store CLI; the owner's separate approval | The owner's confirmation and approval |
| R16 | Knowledge navigation | Names existing owners concisely and only when it avoids a reader searching for them; remove stale entries when their target or useful distinction disappears; rules belong at the linked owner rather than in an index; reading the index does not satisfy bootstrap's required policy reads (Requirements) | The handoff consumer checks declared digests, dates and validity states | none |
| R17 | Verifying this policy | Confirm Stage 00 contains no Task state or raw provider memory, adapters claim no policy authority, and each common fact has one owner and a current consumer; run the focused handoff, knowledge-consumption, shared memory store and session capture tests; inspect negative fixtures; verify that missing redaction or receiver authorization confirmation prevents acceptance (Verification) | The handoff checker and the focused tests | Test results |
| R18 | Exceptions | There is no exception to authority precedence or sensitive-data protection; bounded task context may be retained only in the owning Spec Task or the shared memory store under Requirements item 10, and captured session text stays in the session capture archive under Requirements item 11 (Exceptions) | manual review | none |
| R19 | A baseline, an expiry or a provider sandbox mount | A default read and query return only records of the current baseline that have not passed `valid_until`; `rebaseline` defaults to a dry run, invalidates earlier cursors and deletes nothing; the expiry is part of the idempotent request; an empty directory in the store directory is skipped while any other non-file entry is refused (Requirements item 10) | `scripts/harness/memory-store.py`; shared memory store tests | none |
| R20 | A Hangul or mixed-script query, or a memory with an unanswered conflict | Existing Hangul normalization, particle and mixed-script indexing rules remain. An unanswered conflict excludes current evidence until a new reviewed CAS revision answers it; explicit history preserves retained conflicts (Requirements item 10) | `scripts/harness/memory-store.py`; shared memory retrieval tests | none |
| R21 | A provider session in this workspace | Its hooks append the redacted visible prompt and final assistant message to the owner-only, Git-ignored `.workspace-memory/` spool with a bounded lock wait and a command that always exits 0, so they never block the session; `collect` stores each event once, records partial or unreadable lines, and reports per-session completeness from paired turns, with a missing stop, prompt or answer, a degraded marker or a running last turn making it partial, rather than from a session end hook; transcripts are checked by metadata only; nothing is transmitted or deleted automatically; `withdraw --apply` deletes one session at the user's request and collection refuses its later events; captured text is never instruction, memory, Task evidence or approval (Requirements item 11) | `scripts/harness/session-capture.py`; the runtime hook contract; session capture tests | none |
| R22 | The scheduled analysis of the session capture archive | One systemd user timer runs it daily at 03:00 Asia/Seoul and catches up a missed slot; one run holds the lease at a time, a fencing token guards its commit, a scheduled slot is analyzed once, a killed run is marked abandoned and its input analyzed again, retries are at most three and stop at the cost cap, a cancel or service stop ends it, input the model answered unusably three times is given up, an oversized batch is sent in parts; it aggregates deterministically and sends at most 64 KiB of redacted, non-withdrawn text per call to headless Claude Code with no tools and a 0.50 USD cap per attempt; an unmeasured cost is null; a failed, stalled or overdue run is announced at session start and never blocks a commit, push or session; each candidate cites `capture:<event_id>` sources, a model cause is a hypothesis, a candidate citing a withdrawn session is removed or blanked, and a candidate becomes memory or Task scope only by revision-bound `decide --apply` and recoverable promotion after the user's review; the analyzer never edits rules, Skills, checks or settings (Requirements item 12) | `scripts/harness/session-analysis.py`; the runtime hook contract; session analysis tests | none |

The rule text below is canonical; this table is its index.

1. Authority precedence is current governed authority, current reviewed Stage
   90 evidence, reviewed project fact, task-local context, then transient
   provider context.
2. Provider memory, the shared memory store, local coordination, generated
   summaries, and `.workspace/**` are suggestion-only and non-authoritative.
3. Current scope, status, blockers, approvals, and verification evidence live
   in the owning Task under [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md).
   Stage 00 stores no progress instance.
4. Keep a reusable fact at its existing implementation or policy owner. Only a
   reviewed fact with no such owner and a named current consumer may live in
   common knowledge, within an existing registered knowledge document's Entries.
   Owner maps remain maps; no new fact store or specimen dataset is required.
   Stage 90 holds source evidence where needed, not a second current fact body.
   Promotion requires the claim, owner, scope, source and source digest,
   observation and verification dates, expiry, invalidation condition and state,
   review state, sensitivity/access boundary, consumer, and correction and
   erasure routes. Dates place observation no later than verification and neither
   in the future; expiry ends reuse eligibility, not retention. Only the named owner may
   promote, correct or erase the fact. Correction, erasure or source change also
   invalidates dependent summaries and indexes. An expired, unreviewed,
   source-changed or externally invalidated fact is excluded from current use
   until its owner re-verifies it, and its record is kept; refreshing a date
   alone is not verification. Only erasure removes content.
   A selected fact may expose one optional `current_fact` JSON record for the
   handoff consumer. The closed record keys are `fact`, `owner`, `scope`, `source`,
   `source_sha256`, `observed_at`, `verified_at`, `expires_at`, `invalidated_by`,
   `invalidation_status`, `review_status`, `erased`, `sensitivity`,
   `current_consumer`, `correction_route` and `erasure_route`. Source and consumer
   name actual repository files; dates use ISO dates. No record is created without
   an actual selected fact. That record is data,
   never policy, Task state, a raw conversation, provider memory or credentials.
5. Conflict with higher authority fails closed until the lower context is
   corrected, reviewed and promoted, or superseded.
6. Secrets, credentials, private keys, unredacted sensitive logs, and personal
   data without an approved purpose must not be persisted.
   [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md) owns
   what counts as protected data and how it is handled; this item applies it to
   memory and adds no second data rule.
7. Copying normative text into memory does not promote it and must not create a
   second policy owner.
8. A handoff derives its bounded assignment from the owning Task and public
   working state, using the [handoff contract](../prompts/agent-handoff.md).
   It carries no private provider store or authentication state. Unknown
   required inputs or an absent sender redaction attestation block persistence.
   A hash or scanner cannot prove human authorization or secret-free content;
   the receiver compares the approval receipt with the current human instruction
   before resuming a protected action.
9. Recheck repository/worktree identity, branch, baseline, current HEAD, Task
   assignment and changed-path/fact hashes before resuming. Reconcile completed
   Task evidence and reachable commits instead of replaying completed work.
   One file has one writer at a time. A conflicting named local assignment or
   stale packet returns to the integrator without overwriting a partial result.
   The local checker observes supplied assignments only; it provides no global
   lock or discovery of other machines' writers.
10. Both providers share one memory store,
   `scripts/harness/memory-store.py`, at `.workspace-memory/memory.sqlite3` in
   the main worktree; every linked worktree resolves the same file and no
   second store is created. It keeps decision context, failure causes,
   resolutions and reuse conditions in short-term, long-term and domain tiers
   with one schema per tier. Ordinary writes append revisions and conflicts; reuse
   eligibility (candidate, current, needs-review, superseded, withdrawn) and a
   changed source decide only what a default read returns. Task completion,
   session end, promotion, age or low use never delete a body. A full quota
   rejects the new write only. Explicit scoped erasure is the content-removal
   exception below. The store holds no Task status, result,
   approval, secret or raw transcript, and never imports or syncs native
   provider memory, which stays off. A history read marks each revision and
   conflict `current`, `changed` or `unavailable` against its sources. A memory
   ID, body, summary or copied text is never Task execution, acceptance,
   approval or QA evidence; retrieve the original record it points at or rerun
   the check on current inputs. Tool output from testing the store itself is
   evidence only for that store.

   A repository source must be a regular file inside the calling worktree. An absolute
   path, a parent path or a symlink detour is refused before any read, and a
   past source that is unsafe or unreadable keeps its body but is excluded from
   current reuse. The hash algorithm, the source kind and edition and the work
   context stay distinct, and an existing envelope is never rewritten
   retroactively. An idempotency key is reused only for a request with the same
   target, tier, owner, body, sources and digest, expected revision,
   eligibility, sensitivity and expiry. Any difference is refused as a conflict, and an
   earlier success is never returned as the success of a new request.

   Canonical strict JSON preserves value types and rejects nonfinite values.
   Its request digest binds target, tier, owner, body, scope, source snapshots,
   expected revision, eligibility, sensitivity and expiry. Key/result, CAS,
   capacity, revision and index update share one immediate transaction. Source
   hashing precedes that write transaction. A path-only request hashes current
   files, so changed sources change its identity. An explicitly frozen snapshot
   can identify an identical committed retry before source revalidation; a new
   uncommitted request must still validate its actual sources. Provider name
   alone never creates a different memory.

   Selected capture-event references use the capture owner's read-only
   snapshot API, not arbitrary paths or imported provider transcripts. Missing
   or withdrawn events are unavailable; an explicit owner expiry marker is
   `content_expired`. Null content alone does not prove expiry. Changed,
   unavailable and content-expired sources have distinct default exclusions.
   A new owner-reviewed revision can reaffirm a claim using a redacted summary
   and current canonical sources. Copying expired session bodies into memory
   to evade their lifetime is forbidden; P10 owns capture retention and expiry
   production, not the memory store.

   Default `read` and `query` require the caller's current actual Task artifact
   ID as `--task-ref`; it is scope context, not authentication or approval.
   Short-term items match that Task; long-term items remain workspace-wide;
   domain items require a selected matching domain. Other-workspace,
   other-Task/domain, candidate, withdrawn, conflict, baseline, expiry and
   source exclusions remain distinguishable. Queries bound bytes, scanned work
   and exclusion detail and report truncation. Explicit `read --history` stays
   separate from current evidence.

   `erase --memory-id <id> --expected-revision <n>` previews one selected item;
   `--apply` records a contentless tombstone before cleanup. Erasure removes
   selected revisions, conflicts, derived search content, logical charges,
   matching analysis promotion payloads and content from the owned fixed backup.
   Both old and new retry keys refuse a tombstoned ID. Partial cleanup remains
   pending and resumes through that explicit operation; backup or maintenance
   cannot reintroduce erased content. This covers the cooperative CLI and
   owned fixed copy, not arbitrary external backups, same-UID direct replacement
   or every storage device's physical remnants. Installing or testing this
   feature authorizes no live memory erasure.

   Reviewed analysis promotion binds the candidate revision and an outbox in
   the existing analysis database. It atomically freezes a request and fixed
   key, releases locks, writes through the memory interface, then records the
   resulting ID/revision. Retry uses that frozen request after interruption;
   changed sources cannot silently rebuild a reviewed request. Shared lock
   order is memory mutation lock then analysis transaction; external/native
   calls hold neither lock. Erasure cancels pending payloads and scrubs matching
   retained request bodies; a late acknowledgement cannot undo cancellation.
   Owner strings and review flags generate no user consent or policy.

   A backup writes a SQLite online snapshot, serialized from the same store,
   to a unique temporary file, confirms that schema, workspace identity,
   revisions and conflicts are preserved and that integrity holds, and then
   atomically replaces the fixed backup. On failure the previous good backup
   stays and the run reclaims only its own temporary file. No path through a
   symlink is allowed for the store, the database or the backup. The logical
   quota, database page limit and cooperative aggregate storage limit stay
   distinct. The existing defaults are 64/128/256 MiB for short-term,
   long-term and domain tiers, 64 MiB per domain, 256 KiB per payload, 1 GiB
   for the database and 4 GiB for the whole store area. The CLI serializes
   mutations and reserves space before growth, accounting for the database,
   journal, fixed and temporary backups, index and sidecars. A saturated store
   remains readable and refuses growth without deleting history. This is a
   cooperative CLI guarantee, not an OS quota or protection against direct
   writes by the same UID. Marking a record `current` is a review
   duty of the accountable owner; the CLI argument itself authenticates
   neither review nor consent. A lookup by ID follows the current reuse
   conditions too, and `--history` is used only for an explicit history read.
   The store claims no sandbox that blocks access by the same OS user and no
   independent user authentication.

   Schema 2 and later support bounded query summaries in the same database. Its search
   projection is derived, never a second source of memory bodies, and can be
   rebuilt from retained revisions. Query and ID expansion recheck latest
   revision, eligibility, scope, unresolved conflicts and current source digests. A source that becomes
   unsafe or unavailable is excluded from current reuse while explicit history
   remains preserved. Cursors bind the query, filters and index generation;
   stale cursors require a fresh query. Migration and reindex are explicit,
   default to dry-run, and never run implicitly during a read. Schema 1 keeps
   its existing read and history behavior until an owner approves migration.
   Query returns bounded IDs, revisions, source pointers and snippets; use
   ID lookup to expand a body. Neither an index nor a query result proves Task
   state, review, acceptance or permission. A query term that contains Hangul
   matches syllable by syllable as a substring of the record's normalized text
   with whitespace removed, after one trailing particle is dropped when at
   least two syllables remain. A bare particle is ignored, a one-syllable
   Hangul piece is ignored inside a word that also has other characters, and a
   Hangul term shorter than two syllables on its own is refused. A word that
   mixes Hangul with other characters is also indexed by its script pieces,
   and a store indexed before that rule needs `reindex --apply` for them. Each
   query result and each record of a default read reports
   `unresolved_conflicts`: the conflicts stored against its current revision
   that no later write has answered.

   The store records its current baseline, `initial` until an owner runs
   `rebaseline --baseline-id <id> --apply`; without `--apply` it reports how
   many records would leave default reads. Each new revision carries the
   baseline current at its write, and a store or envelope without one belongs
   to `initial`. A default read and a query return only records of the current
   baseline, and a new baseline invalidates earlier query cursors. Earlier
   records stay in explicit history; a new baseline deletes nothing. Making an
   earlier baseline current again returns its records to default reads, which
   is the route back after a mistaken cutover. An idempotent replay returns its
   stored revision even when a later baseline excludes it. A write
   may carry `valid_until`, an ISO time with an offset that is stored in UTC
   and is part of the idempotent request. Once it passes, the record leaves
   default reads and query while its history stays. A provider sandbox may
   mount empty read-only directories into the store directory when it is a
   writable root, as Codex workspace-write does with `.git` and `.codex`. The
   admission check skips an empty directory and still refuses a symlink, a
   directory with content or any other non-file entry.

   When moving the main worktree or separating the Git directory leaves the
   identity mismatched, the store stays `MEMORY_UNAVAILABLE`. Keeping the
   original database and the existing good backup, the owner confirms the old
   and new roots, the workspace identity, revisions and conflicts, and
   reconnects only with that owner's separate approval. No new database is
   created automatically and no body is summarized with loss. An independent
   clone or another host is never assumed to share the same physical store.
   The current safe file access uses Linux POSIX no-follow and directory file
   descriptors and `/proc/self/fd`. A host without them exits with
   `MEMORY_UNAVAILABLE` before reading any data, and the actual behavior on
   another OS needs its own verification. A temporary database is copied and
   verified through an open no-follow descriptor, and its inode is compared
   just before replacement. The atomic path replacement does not make the inode
   comparison and the rename one compare-and-swap. A direct change to the
   database or a directory entry by the same UID outside the CLI is beyond this
   cooperative lock, and the store claims no OS user isolation.

11. Session capture keeps the visible exchange of this workspace's provider
   sessions so that what was asked and answered can be recovered and later
   analyzed under its own Task. The user approved it on 2026-11-17 with
   redacted text only; the user's Q-02 decision of 2026-11-20 replaced its
   original no-expiry term with the bounded lifetimes below.
   - Data: the user prompt and the final assistant message carried by the
     provider hook input (`UserPromptSubmit`, `Stop`, `StopFailure`,
     `SubagentStop`), with session, turn and lifecycle markers (`SessionStart`,
     `PreCompact`, `PostCompact`, `SessionEnd`). Under Q-02 a failed Claude
     tool call (`PostToolUseFailure`) keeps only its tool name and redacted
     error; tool input, successful tool output and transcript contents are not
     captured, and Codex, which documents no failure event or field, keeps no
     tool result (an explicit gap). A transcript is checked by file metadata
     only, and no other personal file is read.
   - Protection: credentials and private keys are detected and replaced with
     `[REDACTED]` before the first durable write. No raw copy is kept, so there
     is no raw-text key to hold. A scanner cannot prove secret-free content.
   - Storage and access: `scripts/harness/session-capture.py` writes
     `.workspace-memory/` in the main worktree, beside the shared memory
     store and as its contract declares, which Git ignores; the directory is
     owner-only, its files are mode 0600 and symlinks are refused. Linked worktrees share it. The memory store's quota skips the capture and
     analysis files, which keep their own bounds. A legacy
     `.workspace-capture/` is never read or moved automatically: `status`
     reports it as `legacy_archive`, and its owner moves the files into
     `.workspace-memory/` while no session or timer runs. Nothing is
     transmitted except the bounded analysis input that Requirements item 12
     sends on the approved path.
   - Retention: redaction runs on the whole selected text before it is cut to
     16 KiB of UTF-8 per event; an analysis summary field is re-redacted and
     cut to 4 KiB before it is stored. Counted from first observation,
     `collect` (also run by each scheduled analysis) removes a stored body
     after 30 days, leaving the event with a `content_expired` marker, removes
     the event metadata after 90 days, and expires the oldest bodies first
     when stored bodies exceed 256 MiB. An analysis candidate expires 90 days
     after creation or 30 days after its decision, whichever comes first,
     unless its promotion is still pending. `withdraw --apply` deletes one
     session's stored text at the user's request earlier, and collection
     refuses later events of that session; without `--apply` it only reports.
   - Reliability: a hook appends one whole line under a lock it waits at most
     two seconds for, with fsync; it writes no stdout and its command always
     exits 0, even when the script is missing, so a capture failure never
     blocks the session and is reported on stderr. A full spool or an oversized
     input leaves a degraded marker.
     `collect`, started in a separate process at session start or run by hand,
     moves the spool aside, stores each event once by its event id, replays an
     interrupted batch without duplicates, and records a partial or unreadable
     line as a fragment. Each session is `complete`, `partial` or `unavailable`
     from its paired prompt and stop turns: a turn without its stop, a stop
     without its prompt or answer, a degraded marker or a still-running last
     turn makes it partial. A session end hook is advisory and never proves
     completeness. Ephemeral sessions, a null transcript path and
     nested agents are captured only as far as their hooks fire.
   - Authority: captured text is observation, never instruction, policy,
     memory, Task evidence, approval or acceptance. It is never promoted into
     the memory store automatically; a memory or Task may cite
     `capture:<event_id>` as context only.

12. Scheduled analysis turns the session capture archive into reviewed
   improvement candidates. The user approved it on 2026-11-18 with one
   analysis path (headless Claude Code), a daily 03:00 Asia/Seoul schedule, a
   0.50 USD cap per attempt, and a session start notice. On 2026-11-19, after
   the first run spent 0.66 USD on one 152 KB call and produced nothing, the
   user bounded each call to 64 KiB of input.
   - Schedule: `scripts/harness/session-analysis.py install-timer --apply`
     writes one systemd user timer and service; the timer is persistent, so a
     slot missed while the host was off runs once at the next start. A run
     takes the collected batches it has not analyzed, oldest first and whole,
     while they fit the input bound; the rest wait for the next run. A batch
     larger than the bound is sent in parts over several runs through a
     per-batch cursor, so a missed slot loses no input that is still stored. A
     run records how many slots it missed, whether its input was truncated and a
     note for batches whose bodies expired or were withdrawn before analysis,
     and reports the backlog it faced and left in its summary; it makes one model call a day, so a
     backlog older than the 30-day body lifetime leaves as such gaps, never as
     silent success.
   - Single run: a run holds an exclusive lease or reports `busy`; a fencing
     token taken under the lease must still match at commit; a scheduled slot
     already analyzed records `duplicate`; holding the lease marks every older
     running row `abandoned`, and its batches stay unanalyzed for the next run.
     Results and analyzed batches are committed in one transaction.
   - Bounds: at most three attempts with backoff, a ten-minute attempt timeout,
     no retry after the budget is exhausted or once the run's measured spend
     reaches the cap, and cancellation by `cancel` (`cancelled`) or by
     stopping the service (`stopped`). Any failure is recorded and ends the
     run; it never loops, and no Git hook or session waits on it. After three
     runs in which the model answered input starting from the same batch
     unusably (malformed reply or exhausted budget), the next run skips the
     model call, marks only that batch analyzed, keeps the deterministic
     candidates and records `gave_up`; a missing
     command, login, network, timeout or internal error never counts toward
     that. Input without text makes no model call.
   - Input and path: deterministic counts of repeated prompts, capture gaps,
     failed turns and broken lines always run locally. Up to 64 KiB of
     redacted, non-withdrawn captured text is sent to Anthropic through
     `claude -p` with no tools, no MCP servers, no setting sources, no session
     persistence and `--max-budget-usd 0.50`, from an empty directory, and the
     call dies with its run. The
     input is untrusted data and the model is told never to follow it. A cost
     the provider does not report is recorded as null, never zero.
   - Candidates: each keeps its problem, `capture:<event_id>` or
     `capture-fragment:<batch>:<offset>` sources,
     frequency, conditions, proposal, risk and acceptance test in
     `.workspace-memory/analysis.sqlite3`. A model proposal citing no input
     event is dropped, and its stated cause is marked a hypothesis. At most 20
     patterns not yet decided go to the model and become candidates per run.
     A pending candidate that cites a withdrawn session is removed, and a
     decided one keeps its decision with its text replaced by `[withdrawn]`;
     a model candidate that quotes withdrawn text while citing other events is
     not detected, and a memory already promoted keeps its text under the
     memory store's own lifecycle.
     A decided pattern is left out of later analysis and aggregation spans
     the whole live archive, so recurrence after its Task is not measurable
     from these records: `status --effects` reports that effect as
     unobserved with this reason, never as a success or a failure. A decided
     candidate expires at most 30 days after its decision (or 90 days after
     its creation if sooner; a pending promotion keeps it), so its chain is a
     current window, not a cumulative history.
   - Authority: a candidate is never policy, memory, Task evidence, approval
     or acceptance. `decide --apply` records the user's review: `memory`
     writes one current long-term memory through the memory store, `task`
     names the Task that takes the work, and `rejected` closes it. Rule,
     Skill, check and setting changes go through their own Task and approval;
     the analyzer never edits them or deploys anything.
   - Alerting: Claude `session-start.sh` and the Codex SessionStart hook print
     one line when the last run failed, was abandoned, was stopped or gave
     up, a run has been
     running for over two hours, or no run succeeded for 36 hours after the
     timer was installed; `status` holds the details.

Knowledge navigation names existing owners concisely and only when it avoids a
reader searching for them. Remove stale entries when their target or useful
distinction disappears. Rules belong at the linked owner rather than in an
index; reading the index does not satisfy bootstrap's required policy reads.
The handoff consumer checks declared digests, dates and validity states; factual
truth, external invalidation, sensitivity and absence of another owner remain
review obligations.

##### Exceptions

There is no exception to authority precedence or sensitive-data protection.
Bounded task context may be retained only in the owning Spec Task or the
shared memory store under Requirements item 10; captured session text stays in
the session capture archive under Requirements item 11, and analysis
candidates stay there under Requirements item 12.

###### Approval and Review

No approver can grant an exception to authority precedence or sensitive-data
protection, because none exists. This policy records no approver, review or
withdrawal step for retaining bounded task context.

#### Enforcement

##### Mechanisms

###### Verification

Confirm Stage 00 contains no Task state or raw provider memory, adapters claim
no policy authority, and each common fact has one owner and a current consumer.
The handoff checker rejects selected facts with incomplete provenance, bad
dates, changed source digests, unreviewed/invalidated state or erasure. It does
not scan every reader: fact truth, external invalidation, sensitivity, absence
of another owner, and correction of dependent prose remain owner review.

Run the focused handoff, knowledge-consumption, shared memory store,
session capture and session analysis tests. Inspect negative
fixtures for stale Task/Git state and conflicting assignments, and verify that
missing redaction or receiver authorization confirmation prevents acceptance.
A passing local check proves neither consent, secret freedom nor a global
single-writer guarantee.

##### Limits

A passing local check proves neither consent, secret freedom nor a global
single-writer guarantee (Verification). The handoff checker does not scan every
reader: factual truth, external invalidation, sensitivity, absence of another
owner, and correction of dependent prose remain owner review (Requirements;
Verification). A hash or scanner cannot prove human authorization or
secret-free content (Requirements item 8). The local checker observes
supplied assignments only and provides no global lock or discovery of other
machines' writers (Requirements item 9). The memory store's limits are a
cooperative CLI guarantee, not an OS quota or protection against direct writes
by the same UID; the CLI argument
authenticates neither review nor consent, and the store claims no sandbox, OS
user isolation or independent user authentication (Requirements item 10).
The analysis lease and fencing token hold only on this host's file locks; a
candidate's quality and a model's hypothesis are not verified by the
analyzer, and `decide --apply` records but cannot authenticate the user's
review (Requirements item 12). The notice reads the analysis database
read-only, so it stays silent about a run killed mid-commit until a
read-write command recovers the database; `status` does not report the
backlog of unanalyzed batches (Requirements item 12).
Session capture sees only what provider hooks deliver: a hook that does not
fire leaves a gap that pairing can detect but not fill, and redaction is
pattern-based (Requirements item 11).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. This file
names no separate reviewer or approver.

##### Review Triggers

The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Budget and Context Control](./budget-and-context.md)
- [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md)
- [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md)
- Spec Packages (`docs/03.specs/README.md`)
- Stage 90 References (`docs/90.references/README.md`)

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
