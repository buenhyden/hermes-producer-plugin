---
title: "Agent Quality and Safety Standards"
version: "8.3.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-19"
artifact_id: "WS-QUA-0005"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Agent Quality and Safety Standards

## 문서 개요

### 목적과 독자

Document: Agent Quality and Safety Standards. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define proportional correctness, safety, review, testing, and evidence
expectations for human- and agent-produced work.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
is a Stage 00 policy change under
[Approval Boundaries](0001-approval-boundaries.md), which this policy cites.

##### Applies To

Applies to source, tests, documents, governance, runtime adapters, automation,
operations, and the evidence used for Spec, pull-request, release, or handoff
decisions.

###### Exclusions

This policy does not redefine the human authorization points that
[SDLC Gates](../03.process/0007-sdlc-gates.md) owns, does not decide when checks run, which the
[Git Workflow](../03.process/0003-git-workflow.md) stage allocation owns, and does not own the
exact tables, values and states that Stage 99 owns; section 5 and the current
role-document evidence rule record these boundaries.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Every change | Must have evidence for the behavior or contract it affects; do not manufacture coverage, TDD, deployment, security, or hosted-enforcement claims for a surface that does not exist (section 1). | manual review | Minimum evidence for the change type (section 1) |
| R2 | Every current Task | Records one `Change kind` row (`behavior`, `documentation` or `mechanical`) in its Scope > Inputs and Authority Ownership table, classified by the whole Task's strongest effect, where any executable behavior change makes it `behavior`; the row names this document or another current authority as its source; execution items inherit the whole Task's strongest change kind, and splitting a Task cannot lower its evidence obligation (section 1). | manual review | `Change kind` row (section 1) |
| R3 | Each change type | Supplies the minimum evidence the change-type table names for it (section 1). | the checks the change-type table names | Change-type table (section 1) |
| R4 | Check applicability | Follows the declared project purpose and changed contract; Kubernetes, Docker, blog and Vault checks apply only when the corresponding surface is active in the derived project and the changed inputs affect it; do not install or demand absent application tools solely to make an unrelated stage look complete; an unavailable tool for an applicable check is incomplete evidence, not a reason to relabel that check as not applicable (section 1). | none | none |
| R5 | Before work starts | Record scope, prerequisites, expected commands, actual resource constraints and cancellation/failure handling in the owning Task; mandatory attempt budgets or exhausted historical counters do not gate a currently authorized handoff; do not require a work deadline, session time budget or final-verification reserve approval; a changed classification or prerequisite invalidates the affected plan (section 1). | none | Owning Task record (section 1) |
| R6 | Ordinary Markdown-only changes and document checks | Select common diff/style/commit checks at their existing local stages and document-content checks only, and an ordinary document PR does not select application tests or coverage; the document-link leaf rejects outside paths, unsafe links and unsupported file kinds before reading and fetches no network destinations; Actions presence is not an applicability exemption; PR document checks retain profile/shape, relationships, links and lifecycle; a document serving as executable configuration, authority or generated distribution input is classified by that role, and a Markdown suffix alone cannot exclude its affected contract checks (section 1). | changed route; repository-confined document-link leaf; profile registry | none |
| R7 | Application test and coverage obligations | The base template has none before a derived project declares an implementation stack; once a stack is active, changed core behavior requires appropriate unit and integration tests; the project quality owner declares the measured scope, risk, baseline, measurement environment and line coverage threshold in its current policy or Task; no universal percentage or stricter-only exception applies; missing applicable configuration is incomplete evidence; a passing percentage does not replace behavior-boundary proof (section 2). | delivery adapter consumes `COVERAGE_THRESHOLD` | Coverage evidence (section 2) |
| R8 | Coverage evidence | Must contain nonempty measured line counts in XML (`lines-valid`, `lines-covered`) or LCOV (complete `LF` and `LH` records); counts must be nonnegative, covered lines cannot exceed measured lines, and the total measured count must be positive; any declared rate and the configured threshold must be finite and within their percentage bounds; compare measured counts before rounding; rate-only XML and text percentage summaries do not establish coverage evidence (section 2). | direct report consumer checks counts and threshold | XML or LCOV report (section 2) |
| R9 | A coverage report | Counts only when a producer wrote it during the current preparation run; preparation records preexisting candidate identity and file state before execution; an unchanged old candidate cannot establish production even if its timestamp is in the future; delivery must bind the report consumer to successful preparation (section 2). | preparation; delivery binding | Preexisting candidate identity and file state (section 2) |
| R10 | Implementation and documentation Tasks | Implementation Tasks record RED, GREEN, and REFACTOR evidence; an exemption must state the reason, owner, alternate evidence, and human approval; pure documentation work records the applicable contract checks instead of fake TDD or coverage evidence (section 2). | manual review | RED, GREEN, REFACTOR evidence or exemption record (section 2) |
| R11 | Permanent tests, production scanners and new or changed checks | Regressions bind the current contract, preferring isolated positive and negative cases at a meaningful behavior boundary; each permanent test or production scanner needs a current requirement or consumer, applicable inputs, and distinct assurance; a new or changed check cites the current rule it enforces in its docstring, description or owning Task; a test is never the only statement of a rule and never creates one, and an expectation no current contract states is unconfirmed until that rule's owner adds it, or the expectation is removed; retain a check for its actual failure detection, not its historical presence, and evaluate its inputs and execution boundary before a keep, change or delete disposition (section 2). | manual review | Cited rule (section 2) |
| R12 | Retiring redundant tests | Retire discarded-name absence assertions, completed-package live-state pins, fixed inventory counts and live-corpus smoke tests when the selected canonical leaf already checks their invariant; record the retained owner and equivalent assurance before removal; a test's age or name alone does not establish redundancy; preserve unique proof, tamper, recovery, lifecycle and boundary checks and retained-provenance readers; original observations and historical evidence remain unchanged (section 2). | manual review | Retained owner and equivalent assurance (section 2) |
| R13 | A requirement discontinued under current authorization | Record that disposition and remove its dedicated checker, callers and fixtures without inventing a replacement obligation; retired-name word bans, fixed Skill counts and regex guesses about Archive instructions do not establish policy meaning; current Registry, runtime and path execution checks retain their actual contracts and do not police arbitrary prose (section 2). | semantic review its Review risk requires | Recorded disposition (section 2) |
| R14 | Validator changes | Measure the changed executable validator source against the owning Task's approved coverage scope and threshold; that measurement does not establish application coverage or reduce an applicable project threshold (section 2). | manual review | Validator coverage measurement (section 2) |
| R15 | Safety baseline for all work | Never store credentials, tokens, private keys, auth databases, shell history, unredacted sensitive logs, or private personal data in tracked or generated workspace files; do not execute destructive, external, paid, publishing, deployment, or protected-branch actions without the applicable approval; keep tracked references portable and do not expose machine-specific paths; record material assumptions, residual risk, rollback, and unavailable checks explicitly; a skipped, unavailable, not-applicable, neutral or unknown check is not a pass (section 3). | manual review; `validate-security.sh` for security-sensitive work (Verification) | Recorded assumptions, residual risk, rollback and unavailable checks (section 3) |
| R16 | Actionable review findings | State severity, affected file and location, impact, and a concrete remediation or blocking question; reviewers must distinguish observed defects from unexecuted hypotheses, reconcile duplicate findings, and return one evidence-backed disposition (section 4). | Change Review procedure | Recorded findings and disposition (section 4) |
| R17 | Every current Task's Review risk | Records one `Review risk` row, `low`, `medium` or `high`, in the same Ownership table as its `Change kind`; a Task without the row is `high`; classify the whole Task by its most sensitive surface and never lower the class to save time; each class receives the review the Review risk table requires (section 4). | completion check: `low` needs a review PASS, `medium` separate-reviewer evidence, `high` independent review evidence, or the solo owner route; explicit native boundary contradictions fail closed | Review row (section 4) |
| R18 | The review's scope | Covers meaning that checks do not decide, including scope and acceptance alignment, authority conflicts, reference meaning, claim support and residual risk; a green check alone never supplies it; independent assignment follows Role Activation; a Task declared below its surface is a blocking finding of the review (section 4). | Change Review procedure | Review verdict (section 4) |
| R19 | A one-person project's `medium` or `high` review | The accountable owner may review the current diff, criteria and counterexamples, independently deciding the findings and acceptance; tools and AI may assist but cannot substitute for the owner's judgment. Record one review, not multiple approvals (section 4). | manual review | One recorded owner review (section 4) |
| R20 | After the required review is recorded | Do not require a person to repeat the same semantic verification; the accountable owner owns corrections and any fact promotion, modification or erasure; a separate agent reviewer returns findings and edits nothing under review (section 4). | none | none |
| R21 | Recording review and adding review layers | Record the actual review findings and disposition in that Task; do not add a parallel mandatory QA, readiness or review layer that repeats the same semantic obligation; a distinct required concern must name its current owner, affected inputs and additional assurance (section 4). | manual review | Findings and disposition in the Task (section 4) |
| R22 | Retaining review evidence | Retain the reviewed subject and paths, writer and reviewer identity, applicable authority and acceptance criteria, actual check results, semantic findings, verdict, limitations and residual risk in the owning Task; bind evidence to the reviewed inputs, where a revision alone is insufficient when uncommitted changes exist; a source, authority or relevant input change invalidates the affected evidence and requires the affected checks and semantic review again; an unchanged result need not be repeated merely at another phase or handoff (section 4). | manual review | Owning Task's verification and review sections (section 4) |
| R23 | Missing evidence and scope decisions in review | Missing, failed, unavailable or inconclusive required evidence and unresolved blocking findings leave the affected review incomplete; a not-applicable check needs its applicability reason and is never reported as a pass; review does not settle an unspecified requirement or grant a new scope decision, which returns to its authorized owner (section 4). | manual review | Applicability reason (section 4) |
| R24 | Review verdicts and protected actions | A review verdict, including `approve`, grants no human approval for Requirements, Spec authorization, Git merge, deployment or any other action reserved by Approval Boundaries; existing user authorization remains valid for its actual scope; this review process creates no additional approval request; hosted enforcement still requires its own evidence (section 4). | none | Hosted evidence for hosted enforcement (section 4) |
| R25 | Checks, profiles and authorization points | A check never reaches an authorization point itself; adding a check adds no authorization point; a passing profile authorizes no lifecycle transition; every other document routes to these definitions, and to SDLC Gates for the authorization points, rather than restating any of the three (section 5). | none | none |
| R26 | Verification credit for a check | A check earns credit only once a deliberate break has shown it reports; a new or changed check is proved by a seeded break against an isolated copy of the applicable input, preserving the user working tree; the seed asserts the specific finding, and a quantified check also asserts that its input was not empty; a seed the replaced code already reported proves a restatement, not new coverage (section 5). | seeded break | Seeded-break result (section 5) |
| R27 | A check that cannot be triggered | Recorded as unreachable with the reason (section 5). | none | Unreachable record with reason (section 5) |
| R28 | Claims about GitHub settings, hosted execution, human approval, or deployment | Capture each claim from its actual evidence source (section 5). | none | Actual evidence source (section 5) |
| R29 | A claim whose required evidence was not obtained | Is unverified, reported with its owner and the evidence still needed, never written as PASS, NOT_APPLICABLE, a confirmed gap or completion, and blocks a criterion that requires that evidence until resolved (section 5). | none | Owner and evidence still needed (section 5) |
| R30 | A KEEP disposition | Chosen only when a document's or implementation's fitness to the current common target and to its real consumers is confirmed with evidence; outstanding acceptance is recorded separately and is not a reason to rebuild; a prior approval, adoption or merge never exempts a document from reform, and a file's existence alone never settles KEEP (section 5). | manual review | Fitness evidence (section 5) |
| R31 | Validation composition | Leaf-owned: each leaf declares its execution form, required and optional binaries, and applicability condition in the canonical profile registry; prerequisite checks derive only from the selected profile; an optional, unavailable, or not-applicable leaf remains distinct from a pass; within one aggregate run a normalized leaf identity executes at most once; orchestration must not define a second set of checks (section 5). | canonical profile registry | none |
| R32 | Check ownership across modes and trust boundaries | The uniqueness rule applies within the invocation; explicit format writers are followed by restaging and only affected rechecks; distinct modes and trust boundaries do not discharge one another, and within each boundary the same purpose and inputs have one check owner (section 5). | none | none |
| R33 | Shared preparation in one invocation | May share read-only preparation and parsed input only while its repository, Git context, contract and input bytes remain the same; such sharing is not a cached verdict and must not cross invocations or isolated fixture inputs; unavailable preparation retains its diagnostics (section 5). | none | Retained diagnostics (section 5) |
| R34 | The changed-input route | Selects canonical leaves by declared stage, current Registry, dependency classification and project applicability; the executable plan and consuming checks bind the same input; unknown or authority-changing inputs expand to the complete applicable stage scope or stop with an actionable blocker; a stage must not silently omit checks or expand ordinary prose into an unrelated implementation suite; its plan explains selection, fallback and prerequisites without executing checks; the Git Workflow stage allocation remains the single owner of when checks run (section 5). | changed-input route plan | none |
| R35 | Local invocations and retained evidence | Run the selected canonical checks directly and consume no persistent PASS cache; final-input review may retain actual completed leaf evidence whose relevant inputs remain unchanged; the owning Task records the observed input relationship and the required review; compare dependencies with the actual final inputs and refresh affected checks after a dependency changes; missing or unavailable proof requires fresh execution; uncertain impact selects the broader applicable stage scope or leaves an actionable blocker; this assessment neither creates a result cache nor discharges required execution at a different stage, input or trust boundary (section 5). | manual review | Owning Task input relationship (section 5) |
| R36 | A wider test result covering a narrower request | Only when actual completed, successful case IDs include every requested case and the toolchain is bound; discovery alone proves no execution; a narrower-first run does not discharge a wider suite; `test` and `test:coverage` are distinct commands; this does not enable validators to skip execution using a prior result (section 5). | none | Completed case IDs (section 5) |
| R37 | Validators, full validation and final handoff | Canonical validators remain read-only; `bash scripts/ws.sh validate` remains the direct complete applicable `full` profile; final handoff requires applicable final-input evidence and the required review, not a newly executed aggregate solely because of handoff or a changed receipt; retain valid leaf evidence, refresh affected checks, and use the complete applicable scope when impact cannot be bounded; prerequisites derive from selected leaves; generated release trees, committed publication candidates and hosted observations retain their distinct required verification, for which source evidence cannot substitute (section 5). | `bash scripts/ws.sh validate`; `regression` profile | Final-input evidence (section 5) |
| R38 | Check latency targets | Hosted required checks are held to DORA's few-minutes feedback with an upper limit of about 10 minutes; local targets are a direction, not an enforced threshold: the commit path should stay in seconds, the work-unit path in tens of seconds, and the handoff path may take minutes (section 6). | none | none |
| R39 | A measured latency regression | Recorded in the owning Spec Task with the command, the input, and the environment (section 6). | none | Owning Spec Task record (section 6) |
| R40 | Speed versus correctness | Correctness is never traded for speed; a check is not narrowed, skipped, or moved to a later stage to meet a latency figure, and is narrowed only when the narrower input still answers the same question (section 6). | none | none |
| R41 | Completing a work unit | Complete only when the final diff remains within approved scope and current authority; required focused checks pass and their results are recorded; no broken link, unresolved contradiction, deprecated compatibility surface, tracked secret, or temporary artifact remains; durable conclusions are incorporated into their owning current documents; the owning Spec Task, risks, rollback, and handoff state reflect the result; and the applicable postflight control passes (section 7). | postflight control | Recorded check results; owning Spec Task (section 7) |
| R42 | Acceptance decisions and blocking observations | The Task's Criterion Decisions table owns the single decision for each AC; evidence stays apart from the decision, approval and deployment; contributions from several Tasks link as qualified evidence and create no competing decision; a required FAIL, ERROR, NOT_RUN or CANCELLED observation, or a material review finding, blocks completion until resolved; NOT_APPLICABLE and not-required rest on an actual applicability or scope decision (Current role-document evidence). | manual review | Criterion Decisions table (Current role-document evidence) |
| R43 | A later PASS and Task meaning changes | A later PASS names the earlier observation in Resolves, and the required review confirms it observed the same criterion, work unit and guarantee again, with actual input/dependency identity and any command difference explained, without a universal separate SHA/corpus pin for common-envelope observations; every earlier cell, its order and the actual inputs and results are preserved; a full suite whose raw result is FAIL is never written as PASS on a baseline comparison or partial refresh; when a current Task's meaning changes, the related verification and review run again (Current role-document evidence). | the review its Review risk requires | Resolves reference (Current role-document evidence) |
| R44 | Each criterion's acceptance decision | Has one decision: pending, accepted, rejected or not-required; accepted requires successful mapped checks and the required review, which a checkbox or authored word does not supply; not-required needs an approved withdrawal or cancellation disposition (Evidence invariants). | the review its Review risk requires | Mapped check results and review (Evidence invariants) |
| R45 | RED, negative-test and resolving observations | An expected RED observation is FAIL with its reproduction context, not PASS; a negative test that observes its expected rejection records PASS and names that rejection in Evidence; a later PASS resolves an earlier observation only through `Resolves` with the required review; earlier rows stay unchanged (Evidence invariants). | the review its Review risk requires | Evidence rows (Evidence invariants) |
| R46 | Changed scope, completed Tasks and obsolete content | Changing relevant scope, acceptance or input invalidates affected completion evidence; preserve completed Task history and open a new Task for new work, never reopening a completed Task to make old evidence appear current; completion has no time-based grace window; obsolete active content is merged or removed when its current replacement is ready (Evidence invariants). | manual review | Completed Task history (Evidence invariants) |
| R47 | Running checks for a change | Run the narrowest affected tests first, then the profile the Git Workflow phase table names; for security-sensitive work also run `bash scripts/qa/validate-security.sh`; inspect the final diff and record actual pass, fail, skipped, and unavailable outcomes in the owning Spec Task (Verification). | Git Workflow phase profiles; `validate-security.sh` | Recorded outcomes in the owning Spec Task (Verification) |
| R48 | A tool-specific substitute check | Allowed when it checks the same changed behavior and failure class and the owning Spec records why the normal check is unavailable; a substitute cannot erase a failure, silently lower coverage, waive human authorization, or claim evidence it did not produce (Exceptions). | manual review | Owning Spec record (Exceptions) |
| R49 | One run serving verification and validation | Allowed when the run observes both guarantees on the same input; the Task cites the one Evidence row for each purpose and states once why it covers each; the same check is not rerun only to give the second purpose its own row (section 5). | manual review | The criterion decision in the owning Task (section 5) |

The rule text below is canonical; this table is its index.

###### 1. Evidence follows risk and change type

Every change must have evidence for the behavior or contract it affects. Do not
manufacture coverage, TDD, deployment, security, or hosted-enforcement claims
for a surface that does not exist.

Every current Task records one `Change kind` row in its Scope > Inputs and
Authority Ownership table. Use `behavior` when the Task changes executable behavior,
`documentation` when it changes only authored meaning or guidance, and
`mechanical` for a deterministic representation change that preserves meaning
and behavior. Classify the whole Task by its strongest effect; any executable
behavior change makes it `behavior`. The row names this document or another
current authority as its source. Execution items inherit the whole Task's
strongest change kind; splitting a Task into items cannot lower its evidence
obligation.

| Change type | Minimum evidence |
| --- | --- |
| Documentation or governance only | Relevant document, Registry, link, runtime, or workspace checks; review of authority conflicts |
| Implementation behavior | Reproducing or RED evidence, GREEN test result, REFACTOR review, and stack checks |
| CI or GitHub metadata | Workflow and metadata validators, local workspace check, and hosted evidence for hosted claims |
| Runtime, hook, or harness | Runtime contracts, deterministic replay where applicable, and workspace check |
| Security-sensitive | Scoped security checks, secret checks, threat/risk review, and workspace check |
| Operations | Procedure-specific verification, rollback route, and current incident or release evidence |

Applicability follows the declared project purpose and changed contract. The
base Project-Template validates its governance and delivery implementation.
Kubernetes, Docker, blog and Vault checks apply only when the corresponding
surface is active in the derived project and the changed inputs affect it.
Do not install or demand absent application tools solely to make an unrelated
stage look complete. An unavailable tool for an applicable check is incomplete
evidence, not a reason to relabel that check as not applicable.

Before work starts, record scope, prerequisites, expected commands, actual
resource constraints and cancellation/failure handling in the owning Task.
Mandatory attempt budgets or exhausted historical counters do not gate a
currently authorized handoff; explicit user cancellation and actual resource
constraints remain facts.
Do not require a work deadline, session time budget or final-verification
reserve approval. Elapsed time is an observation, not execution authority. The
non-executing profile plan exposes the selected leaves and required tools.
A changed classification or prerequisite invalidates the affected plan.

Ordinary Markdown-only changes select common diff/style/commit checks at their
existing local stages and document-content checks only. The changed route uses
this classification on any branch when current profiles are unambiguous; an
ordinary document PR does not select application tests or coverage. Local
authoring includes read-only diff whitespace checks. Local document content
checks cover four concerns: Registry profile and
shape, document relationships, links, and lifecycle/status consistency. The repository-confined document-link leaf applies in local CLI, hooks and
isolated Actions checkouts. Its source and target enumeration rejects outside
paths, unsafe links and unsupported file kinds before reading; it fetches no
network destinations. Actions presence is not an applicability exemption.
PR document checks retain profile/shape, relationships, links and lifecycle. Relationship
checks cover identity, parent and package relationships, acceptance references
and other declared document dependencies. Exact leaves belong to the profile
registry. A document serving as executable configuration, authority or generated
distribution input is classified by that role; a Markdown suffix alone cannot
exclude its affected contract checks. Common style checks include read-only
formatting and linting for the selected document inputs; they do not activate
application tests or coverage. Staged formatting/lint and delivery security
retain their separately assigned scope in
[Git Workflow](../03.process/0003-git-workflow.md).

###### 2. Testing and coverage

The base template has no application coverage obligation before a derived
project declares an implementation stack. In this derived `hermes-producer-plugin`
repository, the active Windows Producer delivery modules (`build_review_bundle.py`,
`verify_review_bundle.py`, `verify_installed_producer.py`, `install_producer_windows.py`,
`windows_producer_filesystem.py`, `producer_transaction_journal.py`,
`producer_transaction_recovery.py`) measure line coverage in a single test pass
within `ci-global.yml` (`windows-producer`) via `scripts/qa/run-producer-tests.py`
using pinned `coverage==7.13.4` into Cobertura XML (`coverage/producer-coverage.xml`),
enforced by `.github/checks/check-coverage.sh` against `COVERAGE_THRESHOLD`
(default `75%`, observed local baseline `78.96%`, hosted `windows-2022` privileged
SACL run `83.73%`; configurable via repository variable `vars.COVERAGE_THRESHOLD`).
Tiered local/push execution (`--tier unit|ntfs|sacl|all|bundle`) shares the same
runner definition so test lists and coverage scopes never drift. Once a stack is active, changed core
behavior requires appropriate unit and integration tests. The project quality
owner declares the measured scope, risk, baseline, measurement environment and
line coverage threshold in its current policy or Task. No universal percentage
or stricter-only exception applies. The delivery adapter consumes the explicit
`COVERAGE_THRESHOLD` percentage; missing applicable configuration is incomplete
evidence. A passing percentage does not replace behavior-boundary proof.

Coverage evidence must contain nonempty measured line counts in XML or LCOV.
XML uses `lines-valid` and `lines-covered`; LCOV uses complete `LF` and `LH`
records. Counts must be nonnegative, covered lines cannot exceed measured
lines, and the total measured count must be positive. Any declared rate and
the configured threshold must be finite and within their percentage bounds.
Compare measured counts before rounding for display. Rate-only XML and text
percentage summaries do not establish coverage evidence.
A report counts only when a producer wrote it during the current preparation
run, including one already at the configured `COVERAGE_FILE` path. Preparation
records preexisting candidate identity and file state before execution; an
unchanged old candidate cannot establish production even if its timestamp is
in the future. The direct report consumer checks counts and threshold, not
producer identity; delivery must bind that consumer to successful preparation.

Implementation Tasks record RED, GREEN, and REFACTOR evidence. An exemption
must state the reason, owner, alternate evidence, and human approval. Pure
documentation work records the applicable contract checks instead of fake TDD
or coverage evidence.

Regressions, including unit tests, bind the current contract. Prefer isolated
positive and negative cases that exercise a meaningful behavior boundary.
Every permanent test or production scanner needs a current requirement or
consumer, applicable inputs, and distinct assurance. A new or changed check cites
the current rule it enforces (a Stage 00 policy, Registry contract, Spec
criterion or ADR) in its docstring, description or owning Task. A test is never
the only statement of a rule and never creates one: an expectation that no
current contract states is unconfirmed until that rule's owner adds it, or the
expectation is removed. Retain a check for its
actual failure detection, not its historical presence. Evaluate these inputs
and its execution boundary before a keep, change or delete disposition.
Retire discarded-name absence assertions, completed-package live-state pins,
fixed inventory counts and live-corpus smoke tests when the selected canonical
leaf already checks their invariant. Record the retained owner and equivalent
assurance before removal; a test's age or name alone does not establish
redundancy. Preserve unique proof, tamper, recovery, lifecycle and boundary
checks and retained-provenance readers. Original
observations and historical evidence remain unchanged.

When the requirement itself is discontinued under current authorization,
record that disposition and remove its dedicated checker, callers and fixtures
without inventing a replacement obligation. Retired-name word bans, fixed Skill
counts and regex guesses about Archive instructions do not establish policy
meaning. Current Registry, runtime and path execution checks retain
their actual structural or behavioral contracts; they do not police arbitrary
prose. The semantic review its Review risk requires owns the remaining meaning
assessment.

For validator changes, measure the changed executable validator source against
the owning Task's approved coverage scope and threshold. That measurement does
not establish application coverage or reduce an applicable project threshold.

###### 3. Safety baseline

- Never store credentials, tokens, private keys, auth databases, shell history,
  unredacted sensitive logs, or private personal data in tracked or generated
  workspace files.
- Do not execute destructive, external, paid, publishing, deployment, or
  protected-branch actions without the applicable approval.
- Keep tracked references portable and do not expose machine-specific paths.
- Record material assumptions, residual risk, rollback, and unavailable checks
  explicitly.
- A skipped, unavailable, not-applicable, neutral or unknown check is not a pass.

###### 4. Review quality

An actionable finding states severity, affected file and location, impact, and
a concrete remediation or blocking question. Reviewers must distinguish
observed defects from unexecuted hypotheses, reconcile duplicate findings, and
return one evidence-backed disposition.

Review follows risk. Every current Task records one `Review risk` row, `low`,
`medium` or `high`, in the same Ownership table as its `Change kind`; a Task
without the row is `high`. Classify the whole Task by its most sensitive
surface, and never lower the class to save time:

| Review risk | Applies when the Task changes | Review required beside the applicable automated checks |
| --- | --- | --- |
| `low` | Authored meaning or a deterministic representation only, touching no surface named for `medium` or `high` | The writer's own check of the diff against its criteria, recorded as a review row |
| `medium` | Executable behavior, a validator or a check, without touching a `high` surface | One review by a reviewer other than the writer, matched to the affected surface |
| `high` | Permissions, secrets or credentials, data loss or destruction, CI trust or the delivery guard, the public or distribution boundary, the final cutover, or a review, acceptance or completion procedure | An independent read-only review, separate from writing in context and authority |

The review covers meaning that checks do not decide, including scope and
acceptance alignment, authority conflicts, reference meaning, claim support and
residual risk; a green check alone never supplies it. Independent assignment
follows [Role Activation](../../../.agents/governance/role-activation.md); the existing
[Change Review](../../../.agents/skills/change-review/SKILL.md) procedure supplies the verdict.
The completion check enforces that the declared class has its review row:
`low` needs a review PASS, `medium` a separate review, and `high` independent review evidence. For a one-person project, a required PASS review row may instead include `solo_owner_review=performed` for `medium` or `high`.
Whether the declared class is right is not machine-enforced; a Task declared
below its surface is a blocking finding of the review.

A recorded review row is not an authenticated permission attestation. For an
actual native observation, the existing Tool and Config cell may carry the
D06 logical markers `read_only_status`, `source_write` and `execution_surface`,
using `key=value` or `key: value` values separated by semicolons. If any marker
is supplied, all three must occur exactly once: `read_only_status=enforced`,
`source_write=denied` and a concrete non-null surface are necessary for the row
to establish a successful native boundary. Failed, unobserved, unsupported,
missing, duplicate or contradictory markers do not count as successful review
proof even when Result says PASS. Existing unannotated historical review rows
keep their minimal presence reading; they acquire no native enforcement claim.
The checker cannot authenticate a writer's assertion or infer OS protection from
these strings. The required actual permission and reviewed-input evidence must
still be obtained and examined at the owning Task's execution boundary.

Independence requires a separate judgment context as well as appropriate actual
authority. A role name, a second provider, a worktree or repeated passing tests
alone supplies neither. Use one suitable review route for each logical change;
observe supported provider capabilities once under their finite existing
account limits, and reuse equivalent evidence. Provider boundary outcomes and
actual source-write denials remain separate from the semantic verdict and human
acceptance. Source/authority changes require only their affected review closure;
adding unchanged results or links alone does not require another model call.

For a one-person project, the accountable owner may perform the `medium` or
`high` review of the current diff, criteria and counterexamples. The owner may
use tools or AI assistance but must personally evaluate the evidence and decide
the verdict. Record it once with `solo_owner_review=performed`; do not claim a
second reviewer or independent human approval. The marker and automated checks
cannot authenticate the owner or substitute for that person's actual review.

Do not require a person to repeat the same semantic verification after the review its
class requires is recorded. The accountable owner still owns corrections and any fact
promotion, modification or erasure. A separate agent reviewer returns findings
and edits nothing under review; a solo owner records their own review in the Task.

Record the actual review findings and disposition in that Task. Do not
add a parallel mandatory QA, readiness or review layer that repeats the same
semantic obligation; a distinct required concern must name its current owner,
affected inputs and additional assurance.

Retain the reviewed subject and paths, writer and reviewer identity (the owner
for a solo owner review),
applicable authority and acceptance criteria, actual check results, semantic
findings, verdict, limitations and residual risk in the owning Task's existing
verification and review sections. Bind evidence to the reviewed inputs: a
revision alone is insufficient when uncommitted changes exist. A source,
authority or relevant input change invalidates the affected evidence and
requires the affected checks and semantic review again. An unchanged result
need not be repeated merely at another phase or handoff.

Missing, failed, unavailable or inconclusive required evidence and unresolved
blocking findings leave the affected review incomplete. A not-applicable check
needs its applicability reason and is never reported as a pass. Review does
not settle an unspecified requirement or grant a new scope decision; return
that decision to its authorized owner.

Semantic verification and protected-action authorization are distinct. A
review verdict, including `approve`, grants no human approval for Requirements,
Spec authorization, Git merge, deployment or any other action reserved by
[Approval Boundaries](0001-approval-boundaries.md). Existing user authorization
remains valid for its actual scope; this review process creates no additional
approval request. Hosted enforcement still requires its own evidence.

###### 5. Verification and validation

Three words are used for three different things. A **check** is an observation
that reports a result and changes no state. A **profile** is a named set of
checks run together. The third term names the human authorization points
`SCOPE_GATE`, `AUTHORIZATION_GATE`, and `INTEGRATION_GATE`, which
[SDLC Gates](../03.process/0007-sdlc-gates.md) owns and this document does not redefine.

A check produces evidence for verification and, where required, an authorized
person's decision at one of those authorization points; it never reaches one
itself. Adding a check therefore adds no authorization
point, and a passing profile authorizes no lifecycle transition. Every other
document routes to these two definitions, and to
[SDLC Gates](../03.process/0007-sdlc-gates.md) for the authorization points, rather than
restating any of the three.

Verification checks conformance to a specified rule or contract. Validation
confirms that the result meets its intended stakeholder use. Commands such as
`bash scripts/ws.sh validate` provide verification despite the command name;
acceptance criteria in the owning Requirement or Spec provide the intended-use
validation basis.
One actual run may provide both verification and validation when it observes
both guarantees on the same input. The Task then cites that one Evidence row
for each purpose and states once, in the criterion decision, why it covers
each; the same check is not run again only to give the second purpose its own
row.

A check earns verification credit only once a deliberate break has shown it
reports. A check that has never failed is an untested claim about the tree
rather than evidence about it, and passing is the state it would hold either
way. A new or changed check is proved by a seeded break against an isolated copy
of the applicable input; preserve the user working tree. The seed asserts the
specific finding rather than that some finding appeared, and a quantified check
also asserts that its input was not empty. A seed the replaced code already
reported proves a restatement, not new coverage.

A check that cannot be triggered is recorded as unreachable with the reason,
not left to look proven. Recording it keeps the untriggerable case
distinguishable from the untested one, which is the same distinction the
skipped-check rule draws for a check that did not run.

Local command output does not prove GitHub settings, hosted workflow execution,
human approval, or deployment results. Capture each claim from its actual
evidence source.

A claim whose required evidence was not obtained is unverified. It is reported
with its owner and the evidence still needed, and is never written as PASS,
NOT_APPLICABLE, a confirmed gap or completion. It blocks a criterion that
requires that evidence until resolved.

KEEP is chosen only when a document's or implementation's fitness to the
current common target and to its real consumers is confirmed with evidence.
Acceptance still outstanding is recorded separately and is not a reason to
rebuild. A prior approval, adoption or merge never exempts a document from
reform, and a file's existence alone never settles KEEP.

Validation composition is leaf-owned. Each leaf declares its execution form,
required and optional binaries, and applicability condition in the canonical
profile registry. Prerequisite checks derive only from the selected profile;
an optional, unavailable, or not-applicable leaf remains distinct from a pass.
Within one aggregate run, a normalized leaf identity executes at most once.
Identity follows the resolved executable and arguments or named adapter, not
only a job or profile label. The profile registry owns membership; orchestration
must not define a second set of checks.

This uniqueness rule applies within the invocation. Command or setup text
normalized across workflows does not prove duplication across jobs, events,
trust boundaries, action inputs or environment. Phase ownership and actual
input relationships determine retirement; index, PR and generated-release
observations retain their distinct purposes and required checks. Local final-index formatting/lint provides read-only feedback on staged bytes
and staged configuration. Explicit format writers are followed by restaging
and only affected rechecks. Server
PR, build and deployment checks validate the selected candidate read-only as a
final defense at their execution boundary. These distinct modes and trust
boundaries do not discharge one another; within each boundary the same purpose
and inputs have one check owner.

One invocation may share read-only preparation and parsed input only while
its repository, Git context, contract and input bytes remain the same. Such
sharing is not a cached verification verdict and must not cross invocations
or isolated fixture inputs. Unavailable preparation retains its diagnostics.

The changed-input route selects canonical leaves by declared stage, current
Registry, dependency classification and project applicability. Author input is
the worktree against an explicit Git base; commit input is the final staged
index and its configuration, and PR input is the validated candidate checkout.
The executable plan and consuming checks bind the same input. A temporary
canonical checkout may materialize staged input without mutating source/index. Unknown or
authority-changing inputs expand to the complete applicable stage scope or
stop with an actionable blocker. A stage must not silently omit checks or
expand ordinary prose into an unrelated implementation suite. Its plan explains
selection, fallback and prerequisites without executing checks. The Git
Workflow stage allocation remains the single owner of when checks run.

Local invocations run the selected canonical checks directly and consume no
persistent PASS cache. Final-input review may retain actual completed leaf
evidence whose relevant inputs remain unchanged. The owning Task records the
observed input relationship and the review its Review risk requires: source and candidate bytes,
validator modules, toolchain and configuration, and the Git index, history and
refs wherever that check consumes them. Compare these dependencies with the
actual final inputs; unchanged source files alone do not establish unchanged
Git-dependent evidence. Refresh affected checks after a dependency changes.
Missing or unavailable proof requires fresh execution; uncertain impact selects
the broader applicable stage scope or leaves an actionable blocker. A Task
receipt or handoff alone does not invalidate unrelated observations. This
evidence assessment neither creates a result cache nor discharges required
execution at a different stage, input or trust boundary.

A wider test result covers a narrower request only when actual completed,
successful case IDs include every requested case and the toolchain is bound.
Discovery alone proves no execution; a narrower-first run does not discharge a
wider suite, and `test` and `test:coverage` are distinct commands. This inclusion
rule does not enable validators to skip execution using a prior result.

Canonical validators remain read-only. `bash scripts/ws.sh validate` remains
the direct complete applicable current-surface `full` profile when that scope
is needed. Final handoff requires applicable final-input evidence and
the review its Review risk requires, not a newly executed aggregate solely because work is being
handed off or a Task receipt changed. Retain valid leaf evidence, refresh the
affected checks, and use the complete applicable scope when impact cannot be
bounded. The explicit `regression` profile owns implementation regression
separately; [Git Workflow](../03.process/0003-git-workflow.md) owns its authoring obligation and
conservative fallback. Prerequisites derive from selected leaves, so a document
check does not require the whole regression toolchain. Generated release trees,
committed publication candidates and hosted observations retain their distinct
required verification; source evidence cannot substitute for them.

###### 6. Check latency

Feedback speed is a property of where a check runs, not a target every check
must meet. Two of the numbers below are sourced and one set is this
repository's own decision; they are kept apart on purpose.

- Sourced: DORA's continuous-integration guidance states that a commit's
  automated tests should give feedback "in a few minutes", with "an upper
  limit of about 10 minutes", and that longer acceptance and performance work
  belongs in later pipeline stages rather than the commit path. The hosted
  required checks are held to that.
- Not sourced: pre-commit publishes no hook-latency figure. Any second-level
  local target here is therefore a repository decision, and is written as a
  direction rather than an enforced threshold: the commit path should stay in
  seconds, the work-unit path in tens of seconds, and the handoff path may
  take minutes.

Latency is not a check and has no threshold that fails a run. A measured
regression is recorded in the owning Spec Task with the command, the input,
and the environment, because a number taken on a different tree or a
contended host is not comparable to one that is not.

Correctness is never traded for speed. A check is not narrowed, skipped, or
moved to a later stage to meet a latency figure; it is narrowed only when the
narrower input still answers the same question.

###### 7. Completion

A work unit is complete only when:

- the final diff remains within approved scope and current authority;
- required focused checks pass and their results are recorded;
- no broken link, unresolved contradiction, deprecated compatibility surface,
  tracked secret, or temporary artifact remains;
- durable conclusions are incorporated into their owning current documents;
- the owning Spec Task, risks, rollback, and handoff state reflect the result;
- the applicable postflight control passes.

###### Current role-document evidence

The Task's Criterion Decisions table owns the single decision for each AC of the full Spec.
Evidence keeps its actual observation, requiredness, inputs and guarantee
apart from the decision, approval and deployment. Contributions from several
Tasks link as qualified evidence and create no competing decision. A required
FAIL, ERROR, NOT_RUN or CANCELLED observation, or a material review finding,
blocks completion until resolved. NOT_APPLICABLE and not-required rest on an
actual applicability or scope decision. A later PASS names the earlier
observation in Resolves, and the review its Review risk requires confirms that it observed the
same criterion, work unit and guarantee again. The command may differ, but
the meaning of that difference must be explained. Every earlier cell, its
order and the actual inputs and results are preserved. A full suite whose raw
result is FAIL is never written as PASS on the strength of a baseline
comparison or a partial refresh. Stage 99 owns the exact tables, values and
states, and a checker authenticates neither the truth of evidence nor consent.
For common-envelope Tasks, a concrete input/dependency description plus the
actual method, tool/configuration, result and location identifies the observation;
there is no universal separate full-commit or whole-corpus pin requirement.
An explicitly supplied Git identity still needs valid provenance. Unchanged
relevant inputs can retain valid evidence; a different HEAD alone does not prove
that those inputs changed. Frozen earlier records retain their original rules.
When the meaning of a current Task changes, the related verification and
review run again.

###### Evidence invariants

Each criterion has one acceptance decision: pending, accepted, rejected or not-required. Accepted requires successful mapped checks and the review its Review risk requires; a checkbox or authored word supplies neither. A not-required criterion needs an approved withdrawal or cancellation disposition.

An expected RED observation is FAIL with its reproduction context, not PASS. A negative test that observes its expected rejection records PASS and names that rejection in Evidence. A later PASS resolves an earlier observation only through `Resolves` with the review its Review risk requires; earlier rows stay unchanged.

Changing relevant scope, acceptance or input invalidates affected completion evidence. Preserve completed Task history and open a new Task for new work; do not reopen a completed Task to make old evidence appear current. Completion has no time-based grace window. Obsolete active content is merged or removed when its current replacement is ready; Git history supplies recovery. Structural checks cannot authenticate command execution, evidence truth or human consent; the review a Task's Review risk requires evaluates these claims within its stated limits.

##### Exceptions

A tool-specific substitute is allowed when it checks the same changed behavior
and failure class and the owning Spec records why the normal check is
unavailable. A substitute cannot erase a failure, silently lower coverage,
waive human authorization, or claim evidence it did not produce.

###### Approval and Review

The owning Spec records a substitute, as Exceptions states, and a
testing exemption under section 2 states its reason, owner, alternate evidence, and
human approval. This policy names no specific approver and records no separate
withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Run the narrowest affected tests first, then the profile the Git Workflow
phase table names for the point being reached.
For security-sensitive work also run `bash scripts/qa/validate-security.sh`.
Inspect the final diff and record actual pass, fail, skipped, and unavailable
outcomes in the owning Spec Task.

##### Limits

Whether a Task's declared Review risk class is right is not machine-enforced;
the review treats a class declared below its surface as a blocking finding
(section 4). A passing profile authorizes no lifecycle transition, and local
command output does not prove GitHub settings, hosted workflow execution, human
approval, or deployment results (section 5). Latency is not a check and has no
threshold that fails a run; the local latency targets are directions, not
enforced thresholds (section 6). A checker authenticates neither the truth of
evidence nor consent (Current role-document evidence), and structural checks
cannot authenticate command execution, evidence truth or human consent
(Evidence invariants). Whether one run covers both verification and validation
is not machine-enforced; review confirms the stated reason (section 5, R49).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. Routine
review follows section 4 of this policy, and under
[Approval Boundaries](0001-approval-boundaries.md) a protected Stage 00 policy
change needs human authorization before mutation. This policy names no other
reviewer or approver.

##### Review Triggers

A change to this policy follows the amendment basis under Authority.
The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Preflight](../../../.agents/governance/preflight.md)
- [Postflight](0004-postflight.md)
- [Approval Boundaries](0001-approval-boundaries.md)
- [CI/CD Workflow](../03.process/0001-ci-cd-workflow.md)
- [Formatting and Linting Ownership](../../../.agents/governance/formatting-and-linting.md)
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
