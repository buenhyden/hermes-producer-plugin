---
title: "Harness Governance"
version: "6.1.3"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Harness Governance

## 문서 개요

### 목적과 독자

Document: Harness Governance. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Keep runtime adapters, Skills, hooks, fixtures, and validation thin,
provider-aware, and subordinate to current Stage 00 authority.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), which this policy cites.

##### Applies To

Applies to `.claude/**`, `.codex/**`, governed Skills, `scripts/harness/**`,
runtime validation, provider hooks, runtime fixtures, and derived-project
activation.

###### Exclusions

This policy does not own native event wiring, which Requirements item 1 keeps
at its provider, and it grants no plugin installation or native change, as the
Skill source rule states.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Placing common policy, role semantics and provider-native material | Provider-neutral agent execution and enforcement policy and role semantics live in the real repository-owned `.agents/` directory; workspace policy shared by people and agents remains at `docs/00.workspace/`; provider-owned sources hold native metadata, permissions and model eligibility; generated role adapters carry one route to their canonical authority; native event wiring stays at its provider; common selection intent and native expression are separate owners, not duplicate model catalogs [Requirements] | `scripts/validation/runtime.py` (owner of adapter conformance) | inspection of the final tracked and untracked tree confirms the single common root |
| R2 | Deriving the adapter inventory | Canonical role filenames derive the adapter inventory; do not maintain a separate role TSV, frozen hash list, count-only fixture, or copied role body [Requirements] | `scripts/validation/runtime.py` (owner of adapter conformance) | none |
| R3 | Contents of `.agents/` | Its governance, roles and Skills must be ordinary repository-owned files and directories; external links, duplicate common bodies and legacy consumers fail validation [Requirements] | validation (`scripts/validation/runtime.py`) | inspection of the final tracked and untracked tree confirms the single common root |
| R4 | Retired roots | The former physical governance hub and unrelated retired namespace roots must be absent from both Git and the filesystem, including empty directories and symlinks; `RETIRED_ROOTS` in `scripts/validation/runtime_scan.py` is the one list of retired roots [Requirements] | `RETIRED_ROOTS` in `scripts/validation/runtime_scan.py`; `scripts/validation/runtime.py` (owner of retired-surface conformance) | inspection of the final tracked and untracked tree confirms no retired namespace |
| R5 | A host-created read-only mount blocks retirement | It is a required blocker; never bypass it or report it as successful retirement [Requirements] | none | none |
| R6 | Assessing prose meaning | The semantic review that Quality Standards section 4 requires assesses prose meaning; retired-name word bans and fixed Skill counts do not supply that review; a check that another owner already supplies is not repeated here [Requirements] | manual review | none |
| R7 | Authoring a Skill | Skills are narrow reusable procedures; they may sequence work but cannot define a new lifecycle, approval boundary, role, status, or policy [Requirements] | `scripts/validation/runtime.py` (owner of Skill conformance) | Skill quality verification |
| R8 | Authoring a hook | Hooks are provider-native event handlers for advisory context or named checks; a hook cannot authorize an SDLC transition, must not duplicate validator logic, and is never replayed across providers [Requirements] | `scripts/validation/runtime.py` (owner of hook conformance) | verification of provider-native hooks |
| R9 | Authoring a fixture | Fixtures contain minimum scenario input only and do not own provider inventory, canonical paths, role counts, workflow topology, tool versions, or policy; validators derive those facts from current owners [Requirements] | validators | none |
| R10 | Runtime conformance | `scripts/validation/runtime.py` owns runtime, adapter, hook, retired-surface, and Skill conformance; aggregate validation invokes that owner [Requirements] | `scripts/validation/runtime.py`; aggregate validation | verification of affected runtime contracts |
| R11 | Unsupported native behavior | Provider capability parity is not required; unsupported native behavior is recorded as a gap and is never simulated by an unverified compatibility surface [Requirements] | none | the recorded gap |
| R12 | Runtime output, dispatch packets, logs, and generated intelligence | They remain under ignored `.workspace/**` paths and never become governed authority; the run that creates one removes it on success or cancel, and one kept to recover a failure names its owner, resume point and deletion condition in the owning Task [Requirements] | none | inspection of the final tree confirms no generated output became authority |
| R13 | Enabling a dependency, model, MCP server, hook, permission, or external integration | It follows Approval Boundaries; MCP is an explicit approved opt-in and the repository tracks no default server [Requirements] | manual review | none |
| R14 | Running a correction loop | A correction loop states its actual stopping conditions; no default work deadline or correction-count allowance limits authorized progress; one iteration is a single observe-change-observe cycle against a named check, and work that does not run the check again is not an iteration of this loop [Requirements] | `scripts/harness/correction-loop.py` (only for the observations it executes) | none |
| R15 | Each correction in a loop | Each correction needs a new hypothesis and an observable change; an explicit caller-requested cap must name its actual resource purpose and is not a repository-wide work allowance or a requirement to reauthorize independently approved work [Requirements] | `scripts/harness/correction-loop.py` (optional explicit cap) | none |
| R16 | Stopping a correction loop | Stop on the second occurrence of an identical failure identity, on stagnation, and on cancellation (a user interrupt, or an iteration that would cross an approval boundary); in the second case record the authorization the loop needed and stop, rather than rephrasing the action into something that avoids asking [Requirements] | `scripts/harness/correction-loop.py` (only for the observations it executes) | the recorded authorization the loop needed |
| R17 | Before each loop iteration | Classify the next state-changing action against Approval Boundaries before each iteration, not once at the start [Requirements] | none | none |
| R18 | Reaching a loop limit | It is a recorded outcome, never a lifecycle transition; record it in the owning Spec Task under Memory and Context, naming the last failure and the next action [Requirements] | none | the owning Spec Task record |
| R19 | Stopped loop observations | Existing stopped observations remain stopped until an explicit reset records its reason; resetting the projection grants no new authority and moves no lifecycle [Requirements] | `scripts/harness/correction-loop.py` | the recorded reset reason |
| R20 | Using another loop mechanism | Agents preserve the same failure, cancellation and authorization guards [Requirements] | none | none |
| R21 | Loop helpers and checks | The loop adds no scheduler, daemon, public workspace command, or tracked ledger; helper state is transient support and a projection of the owning Task, never the record; a helper must not weaken a check to make a loop finish; a change to a check's own definition during a loop ends that loop and routes the change to a separate contract-change Task [Requirements] | none | the separate contract-change Task |
| R22 | Using or changing a Skill | A Skill cannot expand its caller's role, tool allowlist or approval scope; reuse an existing procedure; changes stay within an approved Task and update its current catalog [Skill authority and source selection] | none | none |
| R23 | Selecting a Skill source | Read the intended `.agents/skills/<name>/SKILL.md` or its generated entrypoint rather than assuming a bare name selects that procedure; discovery, explicit invocation and enforcement require distinct runtime evidence; this policy grants no plugin installation or native change [Skill authority and source selection] | none | distinct runtime evidence for discovery, explicit invocation and enforcement |
| R24 | Skill bundle resources | A Skill owns only resources unique to its procedure; a second consumer moves a shared resource to its existing common owner; every bundled file is reachable from SKILL.md or a linked resource index; empty bundle directories are defects; forms and bundled documents continue to resolve through Registry [Skill authority and source selection] | `scripts/validation/runtime.py` (owner of Skill conformance) | none |
| R25 | A derived project activating stack- or provider-specific tooling | It may do so after intake, approval, and an executable rollback; it must preserve canonical authority routing and cannot restore retired namespaces or copy role and policy bodies into adapters [Exceptions] | manual review | intake, approval and the executable rollback |

The rule text below is canonical; this table is its index.

1. Provider-neutral agent execution and enforcement policy and role semantics
   live in the real repository-owned `.agents/` directory. Workspace policy
   shared by people and agents remains at
   [Workspace Policies](../../docs/00.workspace/README.md). Provider-owned sources hold native metadata, permissions and
   model eligibility; generated role adapters carry one route to their canonical
   authority. Native event wiring stays at its provider. Common selection intent
   and native expression are separate owners, not duplicate model catalogs.
2. Canonical role filenames derive the adapter inventory. Do not maintain a
   separate role TSV, frozen hash list, count-only fixture, or copied role body.
3. `.agents/` is the common authority, not a compatibility namespace. Its
   governance, roles and Skills must be ordinary repository-owned files and
   directories; external links, duplicate common bodies and legacy consumers
   fail validation. The former physical governance hub and unrelated retired
   namespace roots must be absent
   from both Git and the filesystem, including empty directories and symlinks.
   A host-created read-only mount is a required blocker; never bypass it or
   report it as successful retirement. `RETIRED_ROOTS` in
   `scripts/validation/runtime_scan.py` is the one list of retired roots.
   Runtime and router checks protect actual surfaces and authority routes;
   the semantic review that Quality Standards section 4 requires assesses prose meaning.
   Retired-name word bans and fixed Skill counts do not supply that review.
   A check that another owner already supplies is not repeated here.
4. Skills are narrow reusable procedures. They may sequence work but cannot
   define a new lifecycle, approval boundary, role, status, or policy.
5. Hooks are provider-native event handlers for advisory context or named checks.
   A hook cannot authorize
   an SDLC transition, must not duplicate validator logic, and is never replayed
   across providers.
6. Fixtures contain minimum scenario input only. They do not own provider
   inventory, canonical paths, role counts, workflow topology, tool versions,
   or policy; validators derive those facts from current owners.
7. `scripts/validation/runtime.py` owns runtime, adapter, hook, retired-surface,
   and Skill conformance. Aggregate validation invokes that owner.
8. Provider capability parity is not required. Unsupported native behavior is
   recorded as a gap and is never simulated by an unverified compatibility
   surface.
9. Runtime output, dispatch packets, logs, and generated intelligence remain
   under ignored `.workspace/**` paths and never become governed authority.
   The run that creates one removes it on success or cancel; one kept to
   recover a failure names its owner, resume point and deletion condition in
   the owning Task.
10. Enabling a dependency, model, MCP server, hook, permission, or external
    integration follows Approval Boundaries. MCP is an explicit approved
    opt-in; the repository tracks no default server.
11. A correction loop states its actual stopping conditions. No default work
    deadline or correction-count allowance limits authorized progress. One iteration is a single observe-change-observe cycle against a
    named check: read the failure, make one change addressing it, run that same
    check again. Work that does not run the check again is not an iteration of
    this loop.

    Each correction needs a new hypothesis and an observable change. The helper
    has no default correction cap. An explicit caller-requested cap must name
    its actual resource purpose; it is not a repository-wide work allowance or
    a requirement to reauthorize independently approved work. Stop on the second
    occurrence of an identical failure identity. Failure identity is the
    diagnostic code together with its path where the check emits one, and
    otherwise the normalized first error line.

    Stop on stagnation, meaning an iteration whose change set is empty or
    byte-identical to the previous iteration's. Stop on cancellation, meaning
    a user interrupt, or an iteration that would cross an approval boundary;
    in the second case record the authorization the loop needed and stop,
    rather than rephrasing the action into something that avoids asking.
    Classify the next state-changing action against
    [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) before each iteration, not
    once at the start.

    Reaching any of these limits is a recorded outcome, never a lifecycle
    transition. Record it in the owning Spec Task under
    [Memory and Context](./memory-and-context.md), naming the last failure and
    the next action. The Task is where a loop's state lives.

    `scripts/harness/correction-loop.py` applies these conditions only to the
    observations it executes. It runs a named check, derives failure identity,
    compares change sets and returns a continue-or-stop decision. Its optional
    explicit cap does not constrain unobserved agent work. Existing stopped
    observations remain stopped until an explicit reset records its reason;
    resetting the projection grants no new authority and moves no lifecycle.
    Agents preserve the same failure, cancellation and authorization guards
    when using another mechanism.

    The prohibition that survives is on a second authority, not on a mechanism.
    The loop adds no scheduler, no daemon, no public workspace command, and no
    tracked ledger; helper state is transient support and is a projection of the
    owning Task, never the record. A helper must not weaken a check to make a
    loop finish, and a change to a check's own definition during a loop ends
    that loop and routes the change to a separate contract-change Task.

###### Skill authority and source selection

A Skill cannot expand its caller's role, tool allowlist or approval scope. Reuse
an existing procedure; changes stay within an approved Task and update its
current catalog. Workspace Skills and identically named installed plugins are
distinct sources: read the intended `.agents/skills/<name>/SKILL.md` or its
generated entrypoint rather than assuming a bare name selects that procedure.
Codex discovers the common packages; Claude uses generated ordinary-file
entrypoints. Discovery, explicit invocation and enforcement require distinct
runtime evidence. This policy grants no plugin installation or native change.

A Skill owns only resources unique to its procedure: scripts for execution,
references reached by a step and assets filled by its output. A second consumer
moves a shared resource to its existing common owner. Every bundled file is
reachable from SKILL.md or a linked resource index; transitive links suffice.
Empty bundle directories are defects, not placeholders. Forms and bundled
documents continue to resolve through Registry.

##### Exceptions

A derived project may activate stack- or provider-specific tooling after
intake, approval, and an executable rollback. It must preserve canonical
authority routing and cannot restore retired namespaces or copy role and policy
bodies into adapters.

###### Approval and Review

Activation requires intake and approval, as Exceptions states, and
Requirements item 10 routes enabling a dependency, model, MCP server, hook,
permission, or external integration through [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).
This policy names no specific approver and records no separate review or
withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Verify affected runtime contracts, provider-native hooks, Skill quality and
retired-surface behavior. Final-input evidence and any broader profile selection
follow [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) and
[Git Workflow](../../docs/00.workspace/03.process/0003-git-workflow.md); handoff alone adds no aggregate invocation. Inspect the
final tracked and untracked tree to confirm the single common root and no retired namespace,
generated output, or provider-local credential became authority.

##### Limits

`scripts/harness/correction-loop.py` applies the loop's stopping conditions
only to the observations it executes, and its optional explicit cap does not
constrain unobserved agent work; agents keep the same guards themselves when
using another mechanism (Requirements item 11). Runtime and router checks
protect actual surfaces and authority routes, not prose meaning; retired-name
word bans and fixed Skill counts do not supply the semantic review that Quality
Standards section 4 requires (Requirements item 3). Skill discovery, explicit
invocation and enforcement each require their own runtime evidence (Skill
authority and source selection).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. Under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), routine review follows
[Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) and a protected Stage 00 policy
change needs human authorization before mutation. This policy names no other
reviewer or approver.

##### Review Triggers

A change to this policy follows the amendment basis under Authority.
The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Role Routing](./role-routing.md)
- [Memory and Context](./memory-and-context.md)
- [Provider Support](./provider-support.md)
- [Environment Readiness](../../docs/00.workspace/05.environment/0001-environment-readiness.md)
- [Scripts Inventory](../../scripts/README.md)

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
