---
title: "Repository Vocabulary"
version: "6.0.3"
type: "governance/knowledge"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Repository Vocabulary

## 문서 개요

### 목적과 독자

Document: Repository Vocabulary. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope).

### 본문과 규칙

#### Purpose

Define the provider-neutral policy and execution terms once. This glossary
owns their meaning; each Policy Owner link identifies the operating rule.
A definition does not grant approval or become another policy body.

#### Scope

Covers common meaning for adopting repositories and both providers. Concrete
hermes-producer-plugin branch and mode bindings belong to the
[Workspace Glossary](../../docs/00.workspace/01.project/0002-glossary.md).
Existing TERM- and LOCAL- identifiers remain stable search identifiers until
the final cutover; the source table and scope, not an identifier prefix,
determine whether a definition is common. No definition is copied into both
active glossaries.

#### Normative Language

Rows are definitions rather than new obligations. Capitals MUST, MUST NOT,
SHOULD and MAY in a policy follow RFC 2119 as clarified by RFC 8174. Strong
wording never establishes enforcement; the named policy owns its mechanism.

#### Repository Vocabulary

| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |
| --- | --- | --- | --- | --- | --- | --- |
| TERM-AUTHORITY | Authority | 권한 근거 | The decision owner and basis that are valid for a given scope, action and revision. A file's existence or a tool run creates no authority. | Execution result; product support | [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) | 4.0.0 |
| TERM-GOVERNANCE | Governance | 거버넌스 | The system that assigns who proposes, owns, approves, applies, excepts and changes a rule. | An index that copies every policy body | [SDLC Responsibility Layers](../../docs/00.workspace/03.process/0006-sdlc.md#responsibility-layers) | 4.0.0 |
| TERM-POLICY | Policy | 정책 | A current norm stating the permissions, duties, prohibitions and exceptions for a goal and scope. | A single Task record | [SDLC Responsibility Layers](../../docs/00.workspace/03.process/0006-sdlc.md#responsibility-layers) | 4.0.0 |
| TERM-RULE | Rule | 규칙 | A unit under a policy that makes a condition, the expected behavior and the violation judgment concrete. | A changed check expectation | [AI Agent Standards](../../docs/00.workspace/01.project/0001-standards.md) | 4.0.0 |
| TERM-CONTRACT | Contract | 계약 | A versioned agreement between producer and consumer on meaning, inputs and outputs, invariants and verification rules. | A specific implementation language | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-CANONICAL | Canonical Source | 단일 정본 | The single source with independent authoring authority for one meaning; derived copies track its version. | Having only one copy | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-APPROVAL | Approval | 승인 | A decision granting authority to perform a named change or execution within a named scope; distinct from accepting a result. | Acceptance; a passing check; a merge | [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) | 4.0.0 |
| TERM-ADOPTION | Adoption | 채택 | The state in which a version of a common contract is applied to, and verified against, this workspace's producers and consumers. | Approval of the common target | [AI Agent Standards](../../docs/00.workspace/01.project/0001-standards.md) | 4.0.0 |
| TERM-EXECUTION | Execution | 실행 | An action performed on an actual target, environment and revision. It is distinct from a command proposal or a configuration declaration. | A plan; a command proposal; a configuration declaration | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-VERIFICATION | Verification | 검증 | Confirming by observation, test or review that an output meets its stated requirement or contract. | Validation; user acceptance | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| TERM-VALIDATION | Validation | 목적 적합성 확인 | Confirming under the actual conditions that an output meets its intended use and real need. | A tool merely named validate | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| TERM-ACCEPTANCE | Acceptance | 인수 | An authorized owner's decision to accept a named criterion and its evidence, keeping how required failures and exceptions were handled. | Approval; a merged PR | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-COMPLETION | Completion | 완료 | The scoped end of a work unit whose required execution, checks and acceptance are met. It does not automatically close integration, release or another Task. | Marking every state completed | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-PROMOTION | Promotion | 지속 의미 승격 | Handing an open change's durable meaning to its current requirement, design, operations or governance owner as the Plan maps it. | Moving a file; copying Task state | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-RETIREMENT | Retirement | 문서 종료 | The decision that ends a document's current effect and fixes its successor, lineage and any needed historical basis. | Unconditional deletion | [Template Document Lifecycle](../../docs/00.workspace/03.process/0008-template-document-lifecycle.md) | 4.0.0 |
| TERM-ARCHIVE | Archive | 역사 보관 | The retained state of information whose preservation is actually approved. Development trial and error from before the final cutover is not kept by archiving it instead; an operating retention duty follows its own target and decision. | Treating vault storage as the end of development | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-REMOVAL | Removal | 사본 제거 | Removing an actual copy, or a reachable reference, of an approved target. It keeps the removal scope, what remains and the authority apart; an authorized final cutover states whether a recovery copy is required. | Rewriting Git history; destroying a source without basis | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-SUPERSESSION | Supersession | 대체 | A relation in which a new meaning owner takes over the valid scope of an earlier document or decision and links its lineage. | A title change | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-HOLD | Preservation Hold | 보존 보류 | A condition that blocks disposal of a named source or evidence until a resolving basis exists. | A general ban on all execution | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-REGISTRY | Registry | 등록 계약 | The machine-readable contract declaring document profiles, forms, states, relations and generator bindings. An approved Registry is still subject to reform. | A frozen baseline | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-TEMPLATE | Template | 템플릿 | The authoring form implementing one role's common rules, policies, fields, headings, tables, relations and lifecycle. | A copied example; a heading list alone | [Stage 99 Templates](../../docs/99.templates/README.md) | 4.0.0 |
| TERM-PROFILE | Document Profile | 문서 프로필 | The application conditions for a document role's fields, sections, relations, lifecycle and template. It is distinct from a validation profile that selects checks. | Validation profile | [Stage 99 Templates](../../docs/99.templates/README.md) | 4.0.0 |
| TERM-TASK | Task | 실행 업무 기록 | The single source for a scope's execution, blockers, observations, evidence and acceptance; other documents reference or derive from it. | A duplicate progress table in a Plan | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-EVIDENCE | Evidence | 증거 | The actual source, target revision, conditions and result supporting a claim, scoped as static, local, remote, native or operational. | A memory summary; a planned command | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| TERM-RESOLVES | Resolves | 증거 해소 관계 | A link stating that later evidence meets the same obligation, input conditions and assurance, and so resolves an earlier failure or non-run. | A newest pass erasing every failure | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-HARNESS | Harness | 에이전트 실행 체계 | The execution setup connecting instructions, routing, permissions, state, tools, observation, termination and recovery. | The mere presence of instruction files | [Harness Governance](../governance/harness-library.md) | 4.0.0 |
| TERM-NATIVE-EVIDENCE | Native Runtime Evidence | 네이티브 실행 증거 | A result observed in an installed provider, at a named version, through its actual tool path. | A direct function test; an official description | [Provider Support Matrix](../governance/provider-support.md) | 4.0.0 |
| TERM-PROJECTION | Projection | 통제된 파생본 | A consuming body generated or synchronized from a canonical source and an explicit local binding. It has no separate authority to author policy. | An independent hand-made copy | [Provider Support Matrix](../governance/provider-support.md) | 4.0.0 |
| TERM-EXCEPTION | Exception | 명시적 예외 | A limited exception to a standard with an approved condition, scope, reason, period or end condition, and verification. | Keeping an existing difference forever | [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) | 4.0.0 |
| TERM-UNVERIFIED | Unverified | 미검증 | The state in which the evidence a claim needs was not obtained. It asserts neither a gap, nor non-applicability, nor completion. | A confirmed missing implementation | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| TERM-KEEP | Keep | 구현 유지 | The action taken when fitness to the current target and actual consumers is confirmed, so no implementation change is needed; outstanding acceptance stays separate. | Exempting a reform because of an earlier approval | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| TERM-RELEASE-OPERATION | Release Operation | 배포 버전 발행 | Operational work managing tags, artifacts, GitHub Releases and public delivery. It is distinct from a separate Release document role. | Reintroducing a Release document role | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-PUBLIC-CONTRACT | Public Contract | 공개 계약 | The observable promise that consumers of an object depend on: for a development document, the keys, types, requiredness, H2 and H3, table columns, link direction, statuses, diagnostics and generated output its readers use. | The implementation behind it; every incidental detail | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#3-compatibility-and-increments) | 4.0.0 |
| TERM-COMPATIBILITY | Compatibility | 호환성 | Whether earlier valid producers and consumers still work with an object without breaking its Public Contract (TERM-PUBLIC-CONTRACT). | Fixing every consumer in the same change, which does not make a breaking change compatible | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#3-compatibility-and-increments) | 4.0.0 |
| TERM-CONTRACT-VERSION | Contract Version | 계약 판본 | The three-number X.Y.Z edition of the meaning and form under one contract ID, kept in its own field apart from the contract ID; the same contract ID at the same version has the same common meaning wherever it is adopted. | An external package label such as v14.7; a Registry Schema Version (TERM-REGISTRY-SCHEMA-VERSION); a document's status | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#4-immutability-and-adoption) | 4.0.0 |
| TERM-REGISTRY-SCHEMA-VERSION | Registry Schema Version | 레지스트리 스키마 판본 | The version of the Registry's data structure that its readers parse, kept apart from the editions of the contracts it binds. | An internal database migration integer | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#1-version-objects) | 4.0.0 |
| TERM-DOCUMENT-REVISION | Document Revision | 문서 개정 판본 | The three-number version that records a revision of one document's content, in its own `version` and `updated` keys. | A product version; a document's issued number | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#1-version-objects) | 4.0.0 |
| TERM-PRERELEASE | Prerelease | 사전 배포판 | The hyphen extension of general SemVer, such as `-rc.1`; not used in the numeric document and contract profile. | A draft status (TERM-DRAFT) | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#2-grammar-and-precedence) | 4.0.0 |
| TERM-BUILD-METADATA | Build Metadata | 빌드 메타데이터 | The plus-sign extension of general SemVer, such as `+build.7`; not used in the numeric document and contract profile. | A document content revision (TERM-DOCUMENT-REVISION) | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#2-grammar-and-precedence) | 4.0.0 |
| TERM-BASELINE-NAMESPACE | Baseline Namespace | 기준선 번호 공간 | The current scope in which document identifiers are issued and must not collide; a numbering cutover starts a new one without resetting any version. | A version reset | [Versioning](../../docs/00.workspace/03.process/0009-versioning.md#5-commit-intent-and-numbering) | 4.0.0 |
| TERM-DRAFT | Draft | 초안 | A document that may be written, completed and reviewed. On its own it gives no authority or evidence for implementation, operational application or a completion decision; document status, a separate execution approval and actual completion or acceptance are distinct facts. | Implementation authority; operational application; completion | [SDLC](../../docs/00.workspace/03.process/0006-sdlc.md) | 4.0.0 |
| TERM-READINESS | Readiness | 착수 준비 | The state in which the current inputs, environment, authority and scope meet the conditions to start a piece of work. | Approval; acceptance | [Environment Readiness](../../docs/00.workspace/05.environment/0001-environment-readiness.md) | 4.0.0 |
| TERM-DESIGN-FIT | Design Fitness | 설계 적합성 | The result of comparing the target design derived from current requirements with an existing implementation's meaning, interfaces and guarantees. | An earlier completion; structural sameness | [Standards](../../docs/00.workspace/01.project/0001-standards.md) | 4.0.0 |
| LOCAL-COMMON-AUTHORITY | Common authority | 공통 권한 정본 | The provider-neutral agent execution and enforcement control plane under `.agents/`. Workspace rules shared by people and agents have their separate owner under `docs/00.workspace/`. | A provider surface | [Agent Governance Hub](../README.md) | 4.0.0 |
| LOCAL-ADAPTER | Adapter | 어댑터 | An adopted provider-native role or Skill projection carrying native metadata and one route to canonical authority. It is generated rather than independently authored. | A projection with authored policy | [Harness Governance](../governance/harness-library.md) | 4.0.0 |
| LOCAL-CHECK | Check | 검사 | One executable observation with an owner and a diagnostic. A check produces evidence and never moves a lifecycle state. | Acceptance; a gate decision | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| LOCAL-SDLC-TRANSITION | SDLC transition | SDLC 전이 | An event with an actor, a precondition and evidence that changes a governed lifecycle state. Its canonical vocabulary has one SDLC owner. | A check or hook | [SDLC Gates](../../docs/00.workspace/03.process/0007-sdlc-gates.md) | 4.0.0 |
| LOCAL-VALIDATION-PROFILE | Validation profile | 검증 프로필 | A named collection of executable checks selected by the repository's validation entrypoint, such as fast or full. It selects executions, never a document's form; profile needs its scope qualified. | Document Profile (TERM-PROFILE) | [SDLC Gates](../../docs/00.workspace/03.process/0007-sdlc-gates.md) | 4.0.0 |
| LOCAL-SKILL | Skill | 스킬 | A narrow reusable procedure. A Skill cannot define a role, a lifecycle, an approval boundary, or an SDLC transition. | A role or policy | [Governed Skills Catalog](../skills/README.md) | 4.0.0 |
| LOCAL-ROLE | Role | 역할 | A responsibility contract with allowed changes, prohibited changes, hard stops, and handoffs. | A Skill; a provider agent file | [Governance Roles](../roles/README.md) | 4.0.0 |
| LOCAL-PROMPT-CONTRACT | Prompt contract | 프롬프트 계약 | A reusable input and output agreement for delegated work. It carries no policy, role, or form. | A policy or form | [Prompt Contracts](../prompts/README.md) | 4.0.0 |
| LOCAL-KNOWLEDGE | Knowledge | 지식 | Owner navigation, this vocabulary, and admitted reviewed facts that have no existing implementation or policy owner; never Task state or copied policy. | Task state; copied policy | [Common Knowledge Index](README.md) | 4.0.0 |
| LOCAL-REVIEWED-FACT | Reviewed project fact | 검토된 프로젝트 사실 | A sourced, owned claim with bounded validity and correction/erasure routes. Its existing owner keeps it; common knowledge admits only a fact without one. | Memory output; an unsourced summary | [Memory and Context](../governance/memory-and-context.md) | 4.0.0 |
| LOCAL-ENFORCED-LIMIT | Enforced limit | 강제 한계 | A limit a named mechanism actually applies. Everything else is advisory, however firmly it is stated. | Advisory limit | [Budget and Context](../governance/budget-and-context.md) | 4.0.0 |
| LOCAL-ADVISORY-LIMIT | Advisory limit | 권고 한계 | An obligation on the accountable agent with no mechanism applying it. Unmet, it is a reporting defect, not a control failure. | Enforced limit | [Budget and Context](../governance/budget-and-context.md) | 4.0.0 |
| LOCAL-CORRECTION-LOOP | Correction loop | 수정 순환 | One observe, change, observe-again cycle against a named check. Work that does not re-run the check is not an iteration. | Retrying without re-running the check | [Harness Governance](../governance/harness-library.md) | 4.0.0 |
| LOCAL-FAILURE-IDENTITY | Failure identity | 실패 식별 | The diagnostic code with its path where a check emits one, otherwise the normalized first error line. Used to detect a repeat. | A free-text error summary | [Harness Governance](../governance/harness-library.md) | 4.0.0 |
| LOCAL-HANDOFF | Handoff | 인계 | A Task-backed projection rechecked against current Git, path, fact and approval state before resume; it transfers no authorization. | Approval transfer | [Agent Handoff](../prompts/agent-handoff.md) | 4.0.0 |
| LOCAL-PROVIDER-PROJECTION | Provider projection | 공급자 투영 | The generated result of combining common intent and provider-owned metadata into a native form. A projection is never a source. | A canonical source; Projection (TERM-PROJECTION) is the common term | [Provider Support Matrix](../governance/provider-support.md) | 4.0.0 |
| LOCAL-REGISTRY-PROFILE | Registry profile entry | Registry 프로필 항목 | The Stage 99 Registry entry that owns one document's identity, keys, sections, lifecycle, and template. Selects a form, never an execution. | Validation profile; Document Profile (TERM-PROFILE) is the common term | [Stage 99 Templates](../../docs/99.templates/README.md) | 4.0.0 |
| LOCAL-RUNTIME-EVIDENCE | Runtime evidence | 런타임 증거 | An executed observation in a named runtime at a named version. A parsed file, a rendered byte, and a documented feature are not runtime evidence. | A parsed file; Native Runtime Evidence (TERM-NATIVE-EVIDENCE) is the common term | [Harness Governance](../governance/harness-library.md) | 4.0.0 |
| LOCAL-PRODUCT-SUPPORT | Product support | 제품 지원 | The provider ships the capability. Distinct from repository adoption and from executed runtime evidence. | Repository adoption; runtime evidence | [Provider Support Matrix](../governance/provider-support.md) | 4.0.0 |
| LOCAL-REPOSITORY-ADOPTION | Repository adoption | 저장소 채택 | This repository has chosen to use a supported capability. Absence of adoption is not evidence of missing support. | Product support; common-contract Adoption (TERM-ADOPTION) | [Provider Support Matrix](../governance/provider-support.md) | 4.0.0 |
| LOCAL-NOT-RUN | Not run | 미실행 | A check that was not executed. It is not a pass, and it names its owner and resume condition. | A pass; Unverified (TERM-UNVERIFIED) | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| LOCAL-REVIEW-RISK | Review risk | 리뷰 위험 등급 | The `low`, `medium` or `high` class a Task declares in its Ownership table; it sets the review its completion needs, and a Task without one counts as `high`. | Change kind; a Task's status | [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md#4-review-quality) | 4.0.0 |
| LOCAL-DERIVED-PROJECT | Derived project | 파생 프로젝트 | A repository initialized from a repository template and personalized by bootstrap. Its stack is declared at intake, not assumed from the template. | This template repository | [Project Initialization Intake](../../docs/00.workspace/03.process/0005-project-initialization-intake.md) | 4.0.0 |
| LOCAL-TRANSIENT-SUPPORT | Transient support | 임시 보조 자료 | Ignored `.workspace/**` output. Useful, never authority, and never evidence that an outcome was recorded. | Task evidence | [Memory and Context](../governance/memory-and-context.md) | 4.0.0 |
| LOCAL-PROJECT-MAINTAINERS | Project Maintainers | 프로젝트 관리자 | The human owners accountable for the adopting repository, named as owner where content needs human authority. Accountable content ownership is distinct from its default writer. | A canonical role; a reviewer of every change | [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md) | 4.0.0 |
| TERM-WORKSPACE | Workspace | 작업환경 | One checked-out working copy and the environment and resources assigned to its work. It is distinct from the repository and from another working copy. | Repository; another worktree | [Policy owner](../../docs/00.workspace/05.environment/0001-environment-readiness.md) | 4.0.0 |
| TERM-REPOSITORY | Repository | 저장소 | The version-controlled project and its Git object and reference history. Multiple workspaces can use one repository, while an independent clone has its own local history and state. | Workspace; independent clone binding | [Policy owner](../../docs/00.workspace/03.process/0003-git-workflow.md) | 4.0.0 |
| TERM-REQUIREMENT | Requirement | 요구사항 | A current, verifiable need or constraint that states an intended outcome and its non-goals. A proposed implementation does not silently redefine it. | Implementation; Task scope | [Policy owner](../../docs/00.workspace/03.process/0006-sdlc.md) | 4.0.0 |
| TERM-DESIGN | Design | 설계 | The models and decisions that describe boundaries, structure, interfaces and trade-offs for satisfying requirements and constraining implementation. | Implementation; execution evidence | [Policy owner](../../docs/00.workspace/03.process/0002-documentation-protocol.md#2-stage-boundaries) | 4.0.0 |
| TERM-IMPLEMENTATION | Implementation | 구현 | The executable code, configuration or other realized behavior that fulfills a change contract. Writing a design or entering a prompt is not implementation evidence. | Design; verification; acceptance | [Policy owner](../../docs/00.workspace/04.quality/0005-quality-standards.md) | 4.0.0 |
| TERM-BRIEF | Brief | 작업 브리핑 | A concise account of the current objective, scope, inputs, retained and changed boundaries, decisions and verification before the affected work. It grants no authority by itself. | Approval; a completion report | [Policy owner](../governance/preflight.md) | 4.0.0 |
| TERM-SHARED-MEMORY | Shared Memory | 공용 메모리 | The provider-neutral store and retrieval protocol for admissible project facts. Retrieved text remains non-authoritative and is distinct from private provider memory and Task evidence. | Provider memory; Task execution record | [Policy owner](../governance/memory-and-context.md) | 4.0.0 |
| TERM-SESSION | Session | 세션 | A bounded provider interaction and its visible execution context. Session completion, captured text and the end of a Task are separate facts. | Task completion; a full transcript | [Policy owner](../governance/memory-and-context.md) | 4.0.0 |
| TERM-WORK-UNIT | Work Unit | 작업 단위 | A bounded assignment of work linked to criteria, dependencies, one writer and verification. A Task records its execution rather than becoming a second work plan. | Task document; a worker process | [Policy owner](../../docs/00.workspace/03.process/0006-sdlc.md) | 4.0.0 |
| TERM-LEASE | Lease | 임대 | A time-bounded, fenced claim on an owned path or resource. Its validity bounds whether a worker result may be integrated, rather than approving that work. | Approval; a permanent ownership grant | [Policy owner](../governance/role-activation.md) | 4.0.0 |
| TERM-GATE | Gate | 전이 관문 | A Scope, Authorization or Integration decision boundary that checks the applicable authority and evidence for a transition. A successful check alone is not that decision. | A check; an extra approval stage | [Policy owner](../../docs/00.workspace/03.process/0007-sdlc-gates.md) | 4.0.0 |
| TERM-INDEPENDENT-REVIEW | Independent Review | 독립 검토 | A review by a separate reviewer who did not author or modify the candidate. The role contract and actual native permission enforcement are distinct claims. | An author changing role labels; a static sandbox declaration | [Policy owner](../../docs/00.workspace/04.quality/0005-quality-standards.md#4-review-quality) | 4.0.0 |
| TERM-CURRENT-BASELINE | Current Baseline | 현재 기준선 | The selected current meaning and identity namespace against which work or retrieved context is interpreted. A Git revision identifies input but does not alone establish the adopted baseline. | A version reset; the newest commit | [Policy owner](../governance/memory-and-context.md) | 4.0.0 |
| TERM-REPOSITORY-TEMPLATE | Repository Template | 저장소 템플릿 | Scope: repository product. A reusable source tree with public initialization and delivery interfaces from which a project workspace can be derived. Template (TERM-TEMPLATE) has the separate document-form scope. | Document Template (TERM-TEMPLATE); this workspace's dev branch | [Policy owner](../../docs/00.workspace/03.process/0005-project-initialization-intake.md) | 4.0.0 |

#### Maintenance

Governance Architect owns this source. Common meaning follows the adopted
repository-vocabulary contract edition in each row; the document revision is
a separate version. The [Versioning policy](../../docs/00.workspace/03.process/0009-versioning.md)
owns compatibility and adoption. A contradiction is repaired with the operating
owner, rather than creating a competing definition. Native adapters and the
local glossary link here instead of carrying independent copies.

#### References

- [Common Knowledge Index](README.md)
- [Agent Governance Hub](../README.md)
- [Workspace Glossary](../../docs/00.workspace/01.project/0002-glossary.md)
- [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md)
- [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md)

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [References](#references).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
