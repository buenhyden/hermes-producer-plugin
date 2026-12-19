---
title: "Git Workflow Governance"
version: "8.2.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-19"
artifact_id: "WS-PRC-0003"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Git Workflow Governance

## 문서 개요

### 목적과 독자

Document: Git Workflow Governance. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define a reviewable, reversible Git and pull-request workflow without parallel
branch ledgers or copied commit provenance.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
follows the Stage 00 policy control in [Approval Boundaries](../04.quality/0001-approval-boundaries.md).

##### Applies To

Applies to contributors and agents that create branches, commits, tags, pull
requests, reviews, merges, worktrees, or release synchronization.

###### Exclusions

This policy records no exclusion: its scope statement names only where it
applies.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Branch roles and topic branches | `main` is the sole long-lived integration and release branch (GitHub Flow); development, release-prep, and hotfix topic branches start from `main` and their names describe their work without a separate prefix gate; no separate `dev` branch is maintained in this derived repository (section 1). | none | none |
| R2 | Changes to `main` | Change only through a merged pull request (section 1). | PreToolUse guard (plain forms), Claude deny rules and the `protected-branch-push` pre-push hook where linked refuse direct pushes (section 4) | none |
| R3 | Release preparation | A release-notes branch based on `main` receives reviewed `release.yml` (`prepare`) output for promotion; template-only skeleton workflows (`release-template-pr.yml`) are retired in this derived repository (section 1). | none | none |
| R4 | Each commit | Represents one logical change and leaves the repository in a reviewable state (section 2). | manual review | none |
| R5 | Commit message grammar | Use the Conventional Commit grammar in `.cz.toml`; that schema alone owns allowed types, optional scope and breaking-change markers and nonempty Unicode summary shape; no uppercase, character-count or trailing-period gate applies; consumers read that schema instead of maintaining another grammar or type list (section 2). | Commitizen `commit-msg` hook | none |
| R6 | Generated Merge/Revert messages, PR titles and the `release` type | Preserve the empty-abort path; the separate local exception guard reads the same schema-owned generated Merge/Revert shapes after Commitizen's normalization, a prefix alone is insufficient, and it delegates ordinary grammar validation to Commitizen; PR titles use the trusted base `.cz.toml` without commit-only exceptions; the `release` type is reserved for the Stage 05 release procedure (section 2). | local exception guard; Commitizen | none |
| R7 | Breaking-change markers and version decisions | Authored `!` and footer-block `BREAKING CHANGE`/`BREAKING-CHANGE` share release classification; body prose mentioning a marker does not become a footer; the release consumer records native Revert under Removed and omits generated merge entries; Commitizen bump metadata is disabled and the versioned-release prepare/publish path remains the sole version producer; a commit type is an input to the version decision, never the decision itself (section 2). | existing release consumer; versioned-release path | none |
| R8 | Validating commit messages and squash titles | Validate the actual local message and proposed squash title at their existing stages; do not rewrite historical messages or add a historical-range gate to an ordinary change solely to impose the new authored grammar (section 2). | none | none |
| R9 | Agent-authored commits | Include a short body explaining why the change exists and how it was verified (section 2). | manual review | Commit body (section 2) |
| R10 | Issue references and branch tracking | Reference an issue when known; do not create a separate branch/SHA tracking document (section 2). | manual review | none |
| R11 | Commit SHAs in governed documents | Copy a full commit SHA only when an operational release, incident, rollback, or external audit record needs that exact immutable identifier (the Documentation Protocol also permits one immutable baseline input observation in the owning Task); do not maintain branch-head snapshots, recovery-commit fields, or SHA inventories for ordinary Spec progress (section 2). | manual review (Verification) | none |
| R12 | Opening a pull request | Use `.github/PULL_REQUEST_TEMPLATE.md` as the PR body source and complete all sections before requesting review; target pull requests to `main`; record the owning Spec file, change summary, actual validation evidence, risks, and rollback (section 3). | manual review | PR body (section 3) |
| R13 | Semantic verification of a PR | Follows Quality Standards; its review, matched to the Task's Review risk, satisfies that review obligation with the applicable checks and is not the human authorization to merge (section 3). | manual review | none |
| R14 | Before merge | At least one authorized human integration authorization is required: a per-PR instruction or the standing delegation in Approval Boundaries while it is in force; record which one applied, separately from the semantic-review verdict; an agent's approving review is neither that authorization nor the independent verdict on work it authored; self-approval through any account is prohibited (section 3). | manual review | Record of which authorization applied (section 3) |
| R15 | Local checks, hosted observations and hosted-success exceptions | Remain distinct; an authenticated scoped exception may permit integration without hosted success; preserve actual failures and do not claim server-side enforcement or bypass protection (section 3). | none | none |
| R16 | Merge method | Use squash merge for ordinary feature, fix, refactor, and documentation PRs and for a release promotion PR targeting `main`; a PR whose commits carry a lifecycle-transition sequence or generation-9 Task evidence naming the branch's own commits merges with a merge commit; hotfix PRs target `main` directly under `main`-only GitHub Flow (section 4). | none for the choice of merge method; for a merge-commit PR, the merge-commit check replays the branch's non-merge commits through `transitions.py` | none |
| R17 | An agent merging a PR | Only after the Pull request row checks of section 6 pass for the candidate head and the disposition of the review its Review risk requires is recorded (section 4). | none | Review disposition in the owning Task or the PR body (section 4) |
| R18 | A forced merge (`gh pr merge --admin`) | Prohibited (section 4). | PreToolUse guard; Claude deny rules | none |
| R19 | Merging with a failed, pending, cancelled or unavailable section 6 Pull request row check for the candidate head, or an open merge conflict or changes-requested review | Prohibited as an agent conduct rule; integration without hosted success under the section 3 exception needs its own per-action approval (section 4). | none (no tool enforces it where server-side protection is absent) | Per-action approval (section 4) |
| R20 | Pushes to `main` | Do not push directly to `main` (section 4). | PreToolUse guard (plain forms); Claude deny rules (`:main` text forms); `protected-branch-push` pre-push hook where linked; `install-push-guard.sh --check` verifies the installer's supported routes | none |
| R21 | A custom hook chain | Verify it through its actual Git invocation and make any missing guard fail closed (section 4). | manual verification | none |
| R22 | Git history and hooks | Do not rewrite Git history, force-push, or delete remote history, and do not bypass hooks with `--no-verify`, `SKIP` or a `core.hooksPath` override (section 4). | none (agent conduct, not enforced by the guard) | none |
| R23 | Deleting a remote branch | Only after its tip is contained in `main`, with the deletion recorded with the branch, its tip SHA, the ancestry check and the restore command; a branch deleted by hand still follows this rule (section 4). | none | Deletion record in the owning Task or PR (section 4) |
| R24 | Synchronizing upstream template or product deltas | Synchronize reusable upstream deltas into `main` through reviewed topic PRs; no separate `dev` integration branch is maintained (section 4). | none | none |
| R25 | Worktree cleanup | Before cleanup inspect `git status`, the active branch, and whether the checkout is a normal repository or worktree; preserve host-managed, unknown, or concurrently owned worktrees; remove or discard work only with explicit approval that names the exact branch and path (section 5). | manual review | Explicit approval naming branch and path (section 5) |
| R26 | Incomplete but valuable work | Remains in its worktree and is recorded in the owning Spec Task or PR; do not create WIP commits or merge incomplete work unless the user explicitly requests that workflow (section 5). | none | Owning Spec Task or PR record (section 5) |
| R27 | Each point in the section 6 table | Run the required check that the table names for that point, from before execution through scheduled or manually invoked security (section 6). | the checks and profiles the table names | Owning Task record (section 6) |
| R28 | Authoring acceptance and repeated suites | The authoring acceptance result belongs to the implementation change; relevant executable or contract changes invalidate affected evidence and the affected checks run again; a whole suite is not repeated merely because a commit, push or handoff occurred (section 6). | none | none |
| R29 | A check that runs after an action has completed | Observes it, records evidence and can hold later delivery, but never claims to have blocked the completed action (section 6). | none | none |
| R30 | Authoring regression | The direct route is `python3 scripts/validation/cli.py --profile regression`, whose members the profile registry owns; known ordinary document changes select their applicable document and common checks, known implementation changes use affected regressions and unknown authoring impact retains broader acceptance; commit and PR fallback does not schedule that suite; no cross-invocation PASS cache is created (section 6). | `regression` profile; profile registry | none |
| R31 | Commit and PR stage selection | Select the affected static or contract checks for current inputs; unknown classification expands to the complete applicable stage scope or reports a blocker and must not silently omit an obligation; an ordinary-document-only PR selects document content checks and common observations, with application verification and coverage reported not applicable; mapped policy-document commits use their documented checks, while ambiguous, other authority or implementation changes retain conservative scope; an explicit generated release candidate retains strict release verification; the stage plan identifies its base, changed paths, selected checks and required tools before execution; local invocations consume no cross-invocation result cache; missing applicable link checks remain incomplete evidence, not an Actions-only N/A (section 6). | stage plan; repository-confined document-link validation | Stage plan (section 6) |
| R32 | Final-input evidence across handoffs | The integrator applies Quality Standards' final-input evidence rule; neither final handoff nor a Task receipt alone requires a new aggregate; actual index, history or ref changes invalidate checks that consume them even when source bytes are unchanged, and those checks are refreshed rather than relabeled; unknown impact retains the broader applicable scope; generated release bytes and the materialized release tree require their own verification (section 6). | integrator | none |
| R33 | A failed or unavailable required check | Remains incomplete unless the governing authority permits a scoped, prospectively recorded exception; preserve actual hosted outcomes; a local result supplies no hosted PASS or permission to bypass server protection; historical task-specific merge exceptions grant no standing exception to future work (section 6). | none | Prospectively recorded exception (section 6) |
| R34 | Admitting a main-based generated release through the normal transition hook | Only when explicit PROJECT_TEMPLATE_RELEASE_SOURCE identifies the current fetched origin/dev commit, HEAD matches current fetched origin/main, full history is readable and the entire candidate index exactly matches a regenerated strict release preview, including paths, bytes, modes and symlinks; the read-only check must not change original documents, index, refs or worktree registrations; without the explicit proof ordinary type/status rules apply; malformed, stale or altered proof fails closed; no historical authoring admission or hook skip is restored (Generated release transition proof). | normal transition hook | Operator and review under Quality Standards bind the exact source/main/candidate to approval and check evidence in the owning delivery Task (Generated release transition proof) |
| R35 | Verifying Git workflow compliance | Inspect `git status`, branch ancestry, staged diff, commit messages, PR body, human review, and check results; confirm ordinary progress depends on Git and the owning Spec rather than a separate SHA ledger; retain applicable final-input evidence and the review its Review risk requires; record actual executions without inventing a new run for retained evidence (Verification). | manual review | Recorded actual executions (Verification) |
| R36 | A deviation from this policy | Must name the exact branch or commit, approving user, reason, rollback, and reconciliation path before integration; urgency does not authorize an unreviewed protected-branch action or destructive worktree cleanup; the approving user grants it before integration (Exceptions; Approval and Review). | manual review | The named deviation record (Exceptions) |

The rule text below is canonical; this table is its index.

###### 1. Branch roles

- `main` is the sole long-lived integration and release branch (`main`-only GitHub Flow).
- Development, release-prep, and hotfix topic branches start from `main`;
  `feat/`, `fix/`, `refactor/`, `docs/`, `ci/`, `test/`, `build/`, `chore/`,
  `perf/`, `release/`, and provider `codex/` names describe their work without
  a separate prefix gate.
- `main` changes only through a merged pull request.
- No separate `dev` branch or template-only skeleton release workflow
  (`release-template-pr.yml`) is maintained in this derived repository.

###### 2. Commits

- One commit represents one logical change and leaves the repository in a
  reviewable state.
- Use the Conventional Commit grammar in `.cz.toml`. That schema alone owns
  allowed types, optional scope and breaking-change markers and nonempty Unicode
  summary shape. No uppercase, character-count or trailing-period gate applies.
  Commitizen enforces it in the `commit-msg` hook; consumers
  read that schema instead of maintaining another grammar or type list.
- Preserve the empty-abort path. The separate local exception guard reads the
  same schema-owned generated Merge/Revert shapes after Commitizen's message-file
  comment/scissor normalization; a prefix alone is insufficient. It delegates
  ordinary grammar validation to Commitizen. These shapes identify syntax,
  not authenticated Git authorship. Pull-request titles use the trusted base
  `.cz.toml` without commit-only exceptions. The `release` type is reserved for
  the Stage 05 release procedure.
- Authored `!` and footer-block `BREAKING CHANGE`/`BREAKING-CHANGE` share release
  classification; body prose mentioning a marker does not become a footer.
  The existing release consumer records native Revert under Removed and omits
  generated merge entries. Commitizen bump metadata is disabled; the existing
  versioned-release prepare/publish path remains the sole version producer.
  A commit type is an input to the version decision, never the decision itself;
  [Versioning](0009-versioning.md) judges the actual contract difference.
- Validate the actual local message and proposed squash title at their existing
  stages. Do not rewrite historical messages or add a historical-range gate to
  an ordinary change solely to impose the new authored grammar.
- Agent-authored commits include a short body explaining why the change exists
  and how it was verified.
- Reference an issue when known. The owning Spec Package supplies execution
  intent; do not create a separate branch/SHA tracking document.

Git already records branch ancestry and commit identity. Copy a full commit SHA
into a governed document only when an operational release, incident, rollback,
or external audit record needs that exact immutable identifier. The Documentation
Protocol also permits one immutable baseline input observation in the owning
Task. Do not maintain
branch-head snapshots, recovery-commit fields, or SHA inventories for ordinary
Spec progress.

###### 3. Pull requests and review

- Use `.github/PULL_REQUEST_TEMPLATE.md` as the PR body source and complete all
  sections before requesting review.
- Target pull requests to `main`.
- Record the owning Spec file, change summary, actual validation evidence,
  risks, and rollback.
- Semantic verification follows [Quality Standards](../04.quality/0005-quality-standards.md).
  Its review, matched to the Task's Review risk, satisfies that review obligation with
  the applicable checks; it is not the human authorization to merge.
- At least one authorized human integration authorization is required before
  merge. It is either a per-PR instruction or the standing delegation recorded
  in [Approval Boundaries](../04.quality/0001-approval-boundaries.md) while it is in force.
  Record which one applied, separately from the semantic-review verdict. An
  agent's approving review is neither that authorization nor the independent
  verdict on work it authored, and self-approval through any account is
  prohibited.
- Local checks and hosted observations remain distinct. CI/CD Workflow owns
  current local aggregate and retained remote jobs. An authenticated scoped
  exception may permit integration without hosted success; preserve actual
  failures and do not claim server-side enforcement or bypass protection.

###### 4. Merge and synchronization

- Use squash merge for ordinary feature, fix, refactor, and documentation PRs.
  A PR whose commits carry a lifecycle-transition sequence, such as a new
  governed document's `draft → in-review → active`, or carry generation-9
  Task evidence whose Candidate (generation 11: Input) cells name the branch's own commits, merges
  with a merge commit instead, so those commits stay reachable from `main`. Its check replays the branch's non-merge commits, each against its
  own parent, because `transitions.py` compares the working tree with HEAD
  only; the merge commit against its first parent, like a squash, shows the
  base-to-head jump as one undeclared start.
- Use squash merge for a release promotion PR as well. `main` is the sole
  integration and release branch, so the reviewed release-preparation output enters it as
  one commit rather than as the release branch's working history.
- Hotfix topic branches start from `main` and merge back into `main` through a
  reviewed pull request under `main`-only GitHub Flow (no `dev` backport PR).
- An agent merges a PR only after the Pull request row checks of section 6
  pass for the candidate head and the disposition of the review its Review risk requires is
  recorded in the owning Task or the PR body.
- A forced merge is a merge with `gh pr merge --admin`. It is prohibited,
  and the PreToolUse guard and the Claude deny rules refuse it. Merging while
  a section 6 Pull request row check for the candidate head is failed,
  pending, cancelled or unavailable, or while a merge conflict or a
  changes-requested review is open, is also prohibited as an agent conduct
  rule; no tool enforces it where server-side protection is absent.
  Integration without hosted success under the section 3 exception needs its
  own per-action approval.
- Do not push directly to `main`. The PreToolUse guard refuses the
  plain forms of such a push (a destination, a deletion, a glob that can
  match it, `--all`, `--branches`, `--mirror`, and a bare push whose
  branch, upstream, push remote or `push.default=matching` reaches `main`);
  [Provider Support](../../../.agents/governance/provider-support.md) lists the forms it does not read.
  The Claude deny rules repeat the `:main` text forms; and the
  `protected-branch-push` pre-push hook
  (`scripts/harness/protected-branch-push.py`) refuses every pushed ref whose
  remote ref is `main`, reading the pre-push stdin (an exported
  `PRE_COMMIT_REMOTE_BRANCH` only adds a ref), in a clone where
  the repository installer has linked its native guard or the operator has
  connected it with the original stdin in the effective hook chain.
  `bash scripts/harness/install-push-guard.sh --check` verifies the
  installer's supported routes. Verify a custom chain through its actual
  Git invocation and make any missing guard fail closed. The installer's
  legacy launcher refuses every push when the tracked guard is missing. The
  installer preserves a developer's own hook and honors `core.hooksPath`. A client
  that skips hooks, the GitHub web interface and the API stay outside these;
  where server-side protection is absent, they rely on review.
- Agent conduct, not enforced by the guard: do not rewrite Git history,
  force-push, or delete remote history (W04 package:
  `Git 이력 재작성, force-push, 원격 과거 기록 삭제 … 수행하지 않는다`), and do not bypass hooks
  with `--no-verify`, `SKIP` or a `core.hooksPath` override. The user excluded
  only the two actions [Approval Boundaries](../04.quality/0001-approval-boundaries.md) R10
  names from the delegation, and those are what the guard and settings
  enforce.
- A remote branch may be deleted only after its tip is contained in `main`,
  and the deletion is recorded in the owning Task or PR with the
  branch, its tip SHA, the ancestry check and the restore command
  (`gh api -X POST repos/<owner>/<repo>/git/refs -f ref=refs/heads/<b> -f
  sha=<sha>`). GitHub's `delete_branch_on_merge` repository setting is on, by the
  user's approval of 2026-11-15: GitHub deletes a PR's head branch when the PR
  merges, and the merged PR page can restore it. A branch deleted by hand
  still follows this rule.
- Synchronize reusable upstream template or product deltas into `main` through
  reviewed topic pull requests without maintaining a separate `dev` branch.

###### 5. Worktree and incomplete-work handling

Before cleanup, inspect `git status`, the active branch, and whether the
checkout is a normal repository or worktree. Preserve host-managed, unknown,
or concurrently owned worktrees. Remove or discard work only with explicit
approval that names the exact branch and path.

Incomplete but valuable work remains in its worktree and is recorded in the
owning Spec Task or PR. Do not create WIP commits or merge incomplete work
unless the user explicitly requests that workflow.

###### 6. Required checks

Verification has one owner at each stage. The table allocates different
questions to their necessary inputs and trust boundaries; it does not reuse an
unproven PASS from another run. [Quality Standards](../04.quality/0005-quality-standards.md)
owns applicability, current-input evidence and the document-only scope. The
canonical profile registry owns exact leaf membership.

| Point | Required check |
| --- | --- |
| Before execution | Record purpose, changed surfaces, prerequisite plan, actual resource constraints and cancellation/failure handling in the owning Task; no work deadline or verification-reserve approval |
| While authoring | Meaningful affected negative/boundary regressions for changed behavior; the explicit regression profile supplies broader acceptance only when that scope or unknown impact requires it |
| Local ordinary Markdown authoring | Common read-only diff hygiene plus profile/shape, document relationships, links and lifecycle checks; no implementation regressions solely because prose changed |
| Commit | Always-run changed-impact check with `bash scripts/ws.sh validate --profile changed --base HEAD --stage commit`; final-index lint/format/ruff-check is read-only on staged bytes/configuration without duplicating pre-commit markdown/yaml/shell hooks, and changes require explicit writer then restaging |
| Commit message | Existing Commitizen hook using `.cz.toml`, then the separate exact generated-exception guard on the actual message file |
| Push | Protected-branch guard (`main`), Python SAST (`bandit -c bandit.yaml -ll -ii`) on pushed changes, and conditional fast Producer unit tests (`producer-unit-tests` via `scripts/qa/run-producer-tests.py --tier unit` when Producer paths change); full NTFS/SACL/coverage and native bundle regression remain PR-owned |
| Pull request to `main` | Parallel `pr-scope` (3-tier scope + code-only LOC/Review Risk/Locked-File triage) + changed-impact verification (`pre-commit` including `ruff check`, read-only format/lint, and narrowed Producer-only scope) + conditional `windows-producer` (single-pass Producer/SACL/REUSE tests with coverage >= `COVERAGE_THRESHOLD` and native Producer regression) + conditional `windows-portability` (managed Windows toolset + portability & delivery contracts) + PR Gitleaks scan, plus semantic review and human integration authorization |
| Integrated `main` push | Operational metadata and authorized release/tag operations only; no repetition of authoring or PR QA |
| Final handoff | Integrator reviews applicable final-input evidence and the review its Review risk requires, retains valid unchanged-input leaf results, and refreshes affected checks; unresolved impact selects the complete applicable `full` scope through `bash scripts/ws.sh validate` |
| Release preparation and publication | Stage 05 procedure; strict generated-byte verification and the committed materialized candidate's `release` profile; publication runs the selected read-only `lint-format` profile on its exact candidate before publishing |
| Applicable server build or deployment | Read-only format/lint validation of the selected candidate before build or deployment; one consuming check owner for the same purpose, inputs and trust boundary |
| Scheduled or manually invoked security | Independent purpose-specific security observations with their own prerequisites |

The authoring acceptance result belongs to the implementation change, not each
commit containing its documentation. Relevant executable or contract changes
invalidate affected evidence; run the affected checks again. A whole suite is
not repeated merely because a commit, push or handoff occurred.

The before, during and after phases of a commit, push, PR or merge, the SDLC
stages and the numbered document Stages are separate axes; one never implies
another. A check that runs after an action has completed observes it. It
records evidence and can hold later delivery, but it never claims to have
blocked the completed action.

The direct authoring regression route is
`python3 scripts/validation/cli.py --profile regression`. The profile registry
owns its members. Known ordinary document changes select their applicable
document and common checks; known implementation changes use affected
regressions, while unknown authoring impact retains broader acceptance. Commit and PR fallback remains bounded to those
stages and does not schedule that suite. Current-surface final validation and
authoring regression answer separate questions; this allocation creates no
cross-invocation PASS cache.

Commit and PR stages select the affected static or contract checks for their
current inputs. Unknown classification expands to the complete applicable
stage scope or reports a blocker; it must not silently omit an obligation.
An ordinary-document-only PR selects document content checks and common
diff/style/commit observations at their existing stages; application verification
and coverage report not applicable for that impact. Common PR style checks
include code-style hygiene and Markdown linting; these do not select an
application suite. For a derived workspace commit containing only ordinary
documents and existing mapped policy documents (`git-workflow.md` or
`environment-readiness.md`), run document contracts, relations, links,
lifecycle, workspace paths, readiness, router governance, Markdown lint and
final index style. These are authority changes, not ordinary-document-only
changes; semantic review still applies. All other authority, ambiguous or
implementation changes retain conservative stage scope. An explicit
generated release candidate is a distinct input and retains strict release
verification. The stage plan identifies its base, changed paths, selected checks
and required tools before execution. Local invocations run selected checks directly and
consume no cross-invocation result cache. Repository-confined document-link
validation also applies to isolated Actions candidates; missing applicable
link checks remain incomplete evidence, not an Actions-only N/A.

The integrator applies Quality Standards' final-input evidence rule across
handoffs. Neither final handoff nor a Task receipt alone requires a new
aggregate. Actual index, history or ref changes invalidate checks that consume
those inputs even when source bytes are unchanged; refresh those checks rather
than relabeling their earlier result. Unknown impact retains the broader
applicable scope. Generated release bytes and the
materialized release tree are different inputs from the authoring tree and
require their own verification. [CI/CD Workflow](0001-ci-cd-workflow.md) owns
hosted trust boundaries and the single SemVer tag/Release producer.

A failed or unavailable required check remains incomplete unless the governing
authority permits a scoped, prospectively recorded exception. Preserve actual
hosted outcomes; a local result supplies no hosted PASS or permission to bypass
server protection. Historical task-specific merge exceptions stay in their
original Task and grant no standing exception to future work.

###### Generated release transition proof

A main-based generated release is admitted by the normal transition hook only when explicit PROJECT_TEMPLATE_RELEASE_SOURCE identifies the current fetched origin/dev commit, HEAD matches current fetched origin/main, full history is readable and the entire candidate index exactly matches a regenerated strict release preview, including paths, bytes, modes and symlinks. The read-only check may use disposable temporary files, but must not change original documents, index, refs or worktree registrations. Its provenance result authenticates neither human consent nor source QA. The operator and the review required by Quality Standards, including its one-person owner route, bind the exact source/main/candidate to actual approval and check evidence in the owning delivery Task. Without the explicit proof, ordinary type/status rules apply; malformed, stale or altered proof fails closed. No historical authoring admission or hook skip is restored. RUN-0002 owns producer invocation and the separate source, preview and committed-release validation phases.

##### Exceptions

A deviation must name the exact branch or commit, approving user, reason,
rollback, and reconciliation path before integration. Urgency does not
authorize an unreviewed protected-branch action or destructive worktree cleanup.

###### Approval and Review

The approving user named in the deviation grants it before integration. This
policy records no separate review or withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Inspect `git status`, branch ancestry, staged diff, commit messages, PR body,
human review, and check results. Confirm ordinary progress depends on Git and
the owning Spec rather than a separate SHA ledger, then retain applicable
final-input evidence and the review its Review risk requires. Record actual affected or
aggregate executions without inventing a new run for retained evidence.

##### Limits

The guard and settings enforce only the two exclusions
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) R10 names; history rewriting, force-push,
remote-history deletion and hook bypass are agent conduct, not enforced by the
guard (section 4). Merging over a failed, pending, cancelled or unavailable
Pull request row check, a merge conflict or a changes-requested review is an
agent conduct rule that no tool enforces where server-side protection is absent
(section 4). The push guard does not read every form, as Provider Support
lists; a client that skips hooks, the GitHub web interface and the API stay
outside these guards and, where server-side protection is absent, rely on
review (section 4). Commit message shapes identify syntax, not authenticated
Git authorship (section 2). A local result supplies no hosted PASS (section 6),
and the generated release provenance result authenticates neither human
consent nor source QA (Generated release transition proof).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records.
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) requires approval before a Stage 00
policy changes authority, lifecycle, form, runtime route, permission, hook, or
model selection. This policy records no separate reviewer.

##### Review Triggers

The front matter `version` and `updated` fields identify this
policy's current revision. An amendment updates its affected consumers under the same scope, as
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) requires.

###### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [CI/CD Workflow](0001-ci-cd-workflow.md)
- [Quality Standards](../04.quality/0005-quality-standards.md)
- Operations procedures (`docs/05.operations/README.md`)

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
