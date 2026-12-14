---
title: "AI Agent Standards"
version: "6.0.3"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
artifact_id: "WS-PRJ-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# AI Agent Standards

## 문서 개요

### 목적과 독자

Document: AI Agent Standards. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define the shared terminology, instruction precedence, runtime projection, and
portability rules used by every human and AI agent in this workspace.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md), which this policy cites.

##### Applies To

Applies to root routers, Stage 00 governance, provider adapters, canonical
roles and Skills, hooks, validators, and all governed SDLC artifacts.

###### Exclusions

This policy does not own document profiles and forms, which belong to Stage 99,
execution state, which belongs to the active Spec Package, or the approval
classification, which belongs to
[Approval Boundaries](../04.quality/0001-approval-boundaries.md); section 1 records these owners.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Any task | Use the narrowest current authority: direct user instructions and applicable repository instructions govern the task; Stage 00 owns reusable workspace policy; Stage 99 owns document profiles and forms; the active Spec Package owns execution state; provider adapters and transient context may project those authorities but may not redefine them (section 1) | manual review | none |
| R2 | Two current sources conflict | Use the current instruction's explicit corrective scope to amend the owning source and its affected consumers; if authority or corrective scope is unresolved, stop only the affected mutation; historical text, generated output, and provider memory never override current governed documents (section 1) | manual review | none |
| R3 | Before reusing an existing implementation | Judge its design fitness against the target design derived from current requirements and keep only the parts that fit; a past completion or a matching structure is not fitness, and the target is never lowered to match what exists (section 1) | manual review | none |
| R4 | Active authoring surfaces | Superseded names, prefixes, lifecycle states, redirects, and compatibility aliases must not be reintroduced (section 2) | `python3 scripts/validation/runtime.py contracts`, `python3 scripts/validation/runtime.py harness-contract` and `bash scripts/ws.sh validate` | Confirmation that no retired term remains in an active surface (Verification) |
| R5 | A folder `AGENTS.md` | Exists only where an assigned role authors or executes governed work under a folder-specific route, restating no policy; every other folder keeps `README.md` alone, a subfolder inherits its parent's `AGENTS.md`, and a folder that gains or loses an owning role adds or removes its `AGENTS.md` in the same change (section 3) | manual review | none |
| R6 | `.claude/**`, `.codex/**` and runtime role files | Link to the common owners instead of copying role or common policy bodies; common selection intent stays in Stage 00; runtime role files derive their identity and intent from `.agents/roles/*.md` (section 3) | `python3 scripts/validation/runtime.py contracts`, `python3 scripts/validation/runtime.py harness-contract` and `bash scripts/ws.sh validate` | Confirmation that runtime projections resolve to the canonical roles and Skills (Verification) |
| R7 | Adding a Skill | Add a Skill only when it owns a reusable procedure not already covered by a retained Skill or policy (section 3) | manual review | none |
| R8 | Hooks and executable integrations | Hooks stay provider-local while authorization and evidence boundaries remain common; MCP and other executable integrations are explicit approved opt-ins, and no tracked default server establishes common authority (section 3) | manual review | none |
| R9 | Loading context and recording progress | Load only the authority needed for the current role and task; durable progress, approvals, decisions, and verification evidence belong in the active Spec Package or applicable Stage 05 record; `.workspace/**` and provider memory are transient and non-authoritative (section 4) | manual review | The active Spec Package or applicable Stage 05 record |
| R10 | Hosted workflow, repository-setting, human-approval, and deployment claims | Require evidence from those respective systems; local checks prove only the checkout behavior they executed (section 4) | manual review | Evidence from the respective systems |
| R11 | Tracked content and reusable files | Use repository-relative links and lowercase kebab-case names for generated Markdown paths; do not place machine-specific absolute paths, credentials, private data, or local runtime state in reusable files; keep root and provider routers concise; new active paths must resolve through an existing registry or runtime contract, and Git history, not tracked compatibility copies, preserves retired bodies (section 5) | `python3 scripts/validation/runtime.py contracts`, `python3 scripts/validation/runtime.py harness-contract` and `bash scripts/ws.sh validate` | Confirmation that tracked links are portable (Verification) |
| R12 | Consuming a shared contract | Consume one approved edition from one canonical owner; do not independently publish different meanings under the same contract ID and version; compare the existing portable kit and Stage 00/99 owners before choosing that source (section 6) | manual review | none |
| R13 | Before claiming adoption of a shared contract | The consuming Registry or manifest records the listed fields, from `contract_id` through `consumer_version`; a proposal or missing approval stays pending in the owning Task rather than being installed as approved runtime policy; keep private execution records out of public delivery (section 6) | manual review | The consuming Registry or manifest record; the owning Task for pending items |
| R14 | No jointly approved edition is confirmed | Record the sources accessed and the extent checked and name exactly one candidate for the first edition; raise the candidate edition when its content changes; after the source commit exists, compute the digest of the declared shared inputs and link the actual approval decision to that edition, revision and digest; a surveyed SHA, a file hash, a local implementation or an agent verdict is no ground for joint approval; a change of meaning returns to a new shared change review; a derived instance that has not adopted yet never copies the source repository's execution history, approval records or uninitialized application duties as its adoption evidence; the current Registry declares only adoptions with current approval grounds (section 6) | manual review | The owning Task tracks unapproved candidates and later decisions |
| R15 | Local role-document adoption | The adoption scope and the approval, verification and acceptance grounds are recorded in that repository's owning Spec Task and linked to an existing revision and input digest; a derived project records its own intake and adoption decision and never uses the template's approval history as its own grounds (Local role-document adoption) | manual review | The owning Spec Task record |
| R16 | Any change | Use the smallest sufficient canonical role, limit edits to approved scope, and record handoffs when ownership changes; parallel work requires disjoint paths or an explicit integration owner; do not create a generic swarm state, shadow progress store, or frozen inventory that duplicates the canonical role, Skill, or document source (section 7) | `bash scripts/ws.sh validate` and the other Verification commands | Confirmation that no duplicate authority remains in an active surface (Verification) |
| R17 | Verifying this policy | Run `python3 scripts/validation/runtime.py contracts`, `python3 scripts/validation/runtime.py harness-contract`, and `bash scripts/ws.sh validate`, and confirm runtime projections resolve, tracked links are portable, and no retired term or duplicate authority remains in an active surface (Verification) | The named commands | The command results and confirmation |
| R18 | A provider adapter needs provider-specific syntax or metadata | It may contain them when the runtime requires it, and it may not weaken approval, security, lifecycle, role, or evidence rules; a new authority surface requires an approved Architecture Decision and matching validation (Exceptions) | manual review; matching validation for a new authority surface | The approved Architecture Decision |

The rule text below is canonical; this table is its index.

###### 1. Authority and precedence

Use the narrowest current authority. Direct user instructions and applicable
repository instructions govern the task; Stage 00 owns reusable workspace
policy; Stage 99 owns document profiles and forms; the active Spec Package owns
execution state. Provider adapters and transient context may project those
authorities but may not redefine them.

When two current sources conflict, use the current instruction's explicit
corrective scope to amend the owning source and its affected consumers. If
authority or corrective scope is unresolved, stop only the affected mutation.
The approval classification belongs to
[Approval Boundaries](../04.quality/0001-approval-boundaries.md). Historical text, generated
output, and provider memory never override current governed documents.

Current requirements and confirmed user decisions outrank an existing
implementation. Before reusing one, judge its design fitness: compare the
target design derived from current requirements with the implementation's
meaning, interfaces and guarantees, and keep only the parts that fit. A past
completion or a matching structure is not fitness, and the target is never
lowered to match what exists.

###### 2. Canonical vocabulary

[Repository Vocabulary](../../../.agents/knowledge/glossary.md) defines the meaning of the
common policy and governance terms. This table names each artifact family's
owning stage; for Task, Policy, Role and Skill it defers to that vocabulary.

| Term | Meaning or owning stage |
| --- | --- |
| Requirement | Measurable stakeholder outcome or constraint; Stage 01 |
| Architecture Description | Current system structure and significant boundaries; Stage 02 |
| Architecture Decision Record (ADR) | A significant architecture choice, its context and consequences; Stage 02 |
| Spec | Approved change scope and acceptance contract; Stage 03 |
| Plan | Ordered work, dependencies, verification and rollback for one Spec; Stage 03 |
| Task | Stage 03, within one Plan; meaning in Repository Vocabulary (TERM-TASK) |
| Policy | Stage 00 for common governance, Stage 05 for operations; meaning in Repository Vocabulary (TERM-POLICY) |
| Guide | Reader-oriented explanation or instruction for a defined purpose; the owning domain, including Stage 05 operational guidance |
| Runbook | Repeatable operational steps, checks, failure response and recovery; Stage 05 |
| Hook | Provider-native event handler for advisory context or a named check; provider wiring owns execution, not approval meaning |
| SDLC Gates | Human authorization transitions defined by `sdlc-gates.md`; executable checks provide evidence, not approval |
| Fixture | Bounded test input that distinguishes a behavior; its direct test owns the expectation |
| Role | Stage 00 provider-neutral roles; meaning in Repository Vocabulary (LOCAL-ROLE) |
| Agent | A runtime execution of assigned responsibility; a native role adapter declares routing but does not prove invocation or permission enforcement |
| Skill | Stage 00 Skills; meaning in Repository Vocabulary (LOCAL-SKILL) |
| Provider | A runtime's mechanics, native schema and supported connections; Stage 00 provider contracts and native adapters |

A `Spec Package` comprises one Spec and its subordinate Plan, Tasks, and native
contracts. The Spec declares `SPEC-####` in `artifact_id`; each Plan uses one
`parent_ids` entry naming its Spec and each Task one naming its Plan. Stage 99 owns each profile's fields, allowed
states, transition graph and retention mode; vocabulary does not restate them.
The Scope Gate, Authorization Gate and Integration Gate are the SDLC
authorization transitions. Checks, validators and CI jobs produce evidence.

Superseded names, prefixes, lifecycle states, redirects, and compatibility aliases
must not be reintroduced into active authoring surfaces.

###### 3. Instruction and runtime surfaces

- `AGENTS.md` is the concise workspace entrypoint. `CLAUDE.md` is a provider
  overlay, not a second policy tree.
- A folder `README.md` is written for people: what the folder holds and how to
  navigate it. A folder `AGENTS.md` is written for agents and exists only where
  an assigned role authors or executes governed work under a folder-specific
  route. It states the folder's purpose and function for agents and links the
  owning `.agents/roles/` file, the applicable Skill or policy, and the matching
  `.claude/` and `.codex/` projections, then lists the folder's working rules
  and the checks to run, restating no policy. Every other folder
  keeps `README.md` alone, and a subfolder, such as each Spec Package, inherits
  its parent's `AGENTS.md` instead of carrying its own. A folder that gains or loses an owning role adds or
  removes its `AGENTS.md` in the same change (ADR-0015).
- `.claude/**` and `.codex/**` contain authored native metadata and generated
  adapters. Each native source owns its concrete model/effort/permission/Skill
  choices; common selection intent stays in Stage 00. They link to the common
  owners instead of copying role or common policy bodies.
- Canonical roles live in `.agents/roles/*.md`. Runtime role
  files derive their identity and intent from that set.
- Governed Skills live in
  `.agents/skills/<name>/SKILL.md`. Add a Skill only when it
  owns a reusable procedure not already covered by a retained Skill or policy.
- Native hooks and provider-specific metadata may differ by runtime. Hooks stay
  provider-local, while authorization and evidence boundaries remain common.
- MCP and other executable integrations are explicit approved opt-ins; no
  tracked default server establishes common authority.

###### 4. Context and evidence

Load only the authority needed for the current role and task. Durable progress,
approvals, decisions, and verification evidence belong in the active Spec
Package or applicable Stage 05 record. `.workspace/**` and provider memory are
transient and non-authoritative.

Local checks prove only the checkout behavior they executed. Hosted workflow,
repository-setting, human-approval, and deployment claims require evidence from
those respective systems.

###### 5. Path and document portability

- Use repository-relative links in tracked content and lowercase kebab-case
  names for generated Markdown paths.
- Do not place machine-specific absolute paths, credentials, private data, or
  local runtime state in reusable files.
- Keep root and provider routers concise. Detailed rules belong in their single
  Stage 00 owner; document shape belongs in the Stage 99 registry and form.
- New active paths must resolve through an existing registry or runtime
  contract. Git history, not tracked compatibility copies, preserves retired
  bodies.

###### 6. Shared-contract consumption

The common decision owner is `buenhyden`. Docs Governance, QA Inspector and
SRE Ops review their local document, quality and operations scopes. Consume
one approved edition from one canonical owner; do not independently publish
different meanings under the same contract ID and version. Compare the
existing portable kit and Stage 00/99 owners before choosing that source.

A shared contract moves from candidate (draft) to approved edition (approved)
to local adoption (adopted), and each step is recorded apart. Before claiming
adoption, the consuming Registry or manifest records actual `contract_id`,
`version`, `single_authoring_owner`, `approved_by`, `approved_at`, `state`
(draft, approved or adopted), `source_revision`, `content_digest`,
`approval_ref`, `scope`, `exceptions`,
`effective_from`, `migration`, `rollback`, `local_adapter`, `extensions` and
`consumer_version`. A proposal or missing approval stays pending
in the owning Task, rather than being installed as approved runtime policy.
Local corrective work may continue under the current instruction while a
shared decision is unresolved. One repository's local check establishes neither
another adapter's adoption nor agreement across repositories. No ordinary
work requires a network read or cross-repository QA merely to consume an
already pinned edition. Keep private execution records out of public delivery.

When no jointly approved edition is confirmed, record the sources accessed and
the extent checked, and name exactly one candidate for the first edition. A
commit, digest or approval reference that does not exist yet is not a
prerequisite for starting. When the candidate content changes, raise the
candidate edition of the same canonical text to keep it apart from earlier
inputs. After the actual source commit exists, compute the digest of the
declared shared inputs, and link the actual approval decision to that
edition, revision and digest. A surveyed SHA, a file hash, a local
implementation or an agent verdict is no ground for joint approval. The
candidate, the local implementation, approval of the final edition,
individual adoption and full joint adoption stay distinct. Consumer-specific
paths, tools, internal schemas, native representations and applicability are
local adapters that keep the same meaning; a change of meaning returns to a
new shared change review. The maintained source, the generated main skeleton
and derived initialization are different inputs. A derived instance that has
not adopted yet never copies the source repository's execution history,
approval records or uninitialized application duties as its adoption
evidence. The current Registry declares only adoptions with current approval
grounds, and unapproved candidates and later decisions are tracked in the
owning Task.

###### Local role-document adoption

Stage 00 owns the meaning of a local document contract and Stage 99 its form.
The adoption scope and the approval, verification and acceptance grounds are
recorded in that repository's owning Spec Task and linked to an existing
revision and input digest. A local implementation means neither publication
of a joint edition nor adoption by another repository. A derived project
records its own intake and adoption decision and never uses the template's
approval history as its own grounds.

###### 7. Change discipline

Use the smallest sufficient canonical role, limit edits to approved scope, and
record handoffs when ownership changes. Parallel work requires disjoint paths or
an explicit integration owner. Do not create a generic swarm state, shadow
progress store, or frozen inventory that duplicates the canonical role, Skill,
or document source.

##### Exceptions

A provider adapter may contain provider-specific syntax or metadata when the
runtime requires it. It may not weaken approval, security, lifecycle, role, or
evidence rules. A new authority surface requires an approved Architecture
Decision and matching validation.

###### Approval and Review

A new authority surface needs an approved Architecture Decision and matching
validation, as Exceptions states. This policy names no specific
approver for provider-specific adapter syntax and records no separate review or
withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Run `python3 scripts/validation/runtime.py contracts`,
`python3 scripts/validation/runtime.py harness-contract`, and
`bash scripts/ws.sh validate`. Confirm runtime projections resolve to the
canonical roles and Skills, tracked links are portable, and no retired term or
duplicate authority remains in an active surface.

##### Limits

Local checks prove only the checkout behavior they executed (section 4); a
passing local check does not establish hosted workflow, repository-setting,
human-approval, or deployment claims. One repository's local check establishes
neither another adapter's adoption nor agreement across repositories
(section 6). Checks, validators and CI jobs produce evidence; they are not the
authorization transitions section 2 names.

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. Under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md), routine review follows
[Quality Standards](../04.quality/0005-quality-standards.md) and a protected Stage 00 policy
change needs human authorization before mutation. This policy names no other
reviewer or approver.

##### Review Triggers

A change to this policy follows the amendment basis under Authority.
The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [SDLC](../03.process/0006-sdlc.md)
- [SDLC Gates](../03.process/0007-sdlc-gates.md)
- [Harness Governance](../../../.agents/governance/harness-library.md)
- [Documentation Protocol](../03.process/0002-documentation-protocol.md)
- [Memory and Context](../../../.agents/governance/memory-and-context.md)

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
