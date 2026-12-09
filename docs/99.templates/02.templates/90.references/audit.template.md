---
title: "{{TITLE}}"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "references"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "reference"}
---
# {{TITLE}}

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Record one audit: criteria, observed evidence, findings, remediation and verification state. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns one audit's evidence and findings; remediation decisions stay with their owners. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 판정 대상과 기준; 증거 수준·조사 범위; 발견·유지·미관측; 개선·검증·인수 경계의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Scope

<!-- 작성 규칙: The assurance question, the audited subject and what was read. -->

##### Subject

<!-- 작성 규칙: The assurance question and decision this Audit supports, and the exact surfaces, revision or time boundary and exclusions inspected. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{SUBJECT}}

##### Read Coverage

<!-- 작성 규칙: The criteria used to judge the subject, who owns each criterion, and what was actually read under each. If nothing applies, state why and what would change that; never write a bare N/A. -->

| Criterion | In-scope surface |
| --- | --- |
| {{CRITERION}} | {{SURFACE}} |

#### Findings

<!-- 작성 규칙: Each supported conclusion or unresolved gap, judged against its criterion. Do not turn absent evidence into a passing finding. -->

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| {{FINDING_ID}} | {{CRITERION}} | {{EVIDENCE}} | unverified | {{REMEDIATION}} | {{OWNER}} | {{ACCEPTANCE}} |

##### Evidence

<!-- 작성 규칙: What was actually inspected, the source and revision, the observation method and a retrievable evidence location; separate observations from interpretation. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{EVIDENCE}}

##### Conflicts and Gaps

<!-- 작성 규칙: Conflicts between sources and gaps the evidence leaves open, with their practical severity. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{GAP}}

#### Actions

<!-- 작성 규칙: The corrective actions, their owners and the conditions that accept them. -->

##### Owners

<!-- 작성 규칙: The corrective action and accountable owner for each gap, with its decision date or accepted deferral. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{REMEDIATION}}

##### Acceptance Conditions

<!-- 작성 규칙: Which criteria have been checked against current evidence, the actual result and its limits, which remain unverified, and links to criteria, source Research, remediation Tasks, prior Audits and verification artifacts. A planned check is not a completed check. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{ACCEPTANCE}}

## 적용과 확인

### 적용 방법

<!-- 작성 규칙: 이 종류의 문서를 실제로 사용하는 방법과 해당 소비자를 적습니다. -->

### 확인 기준

<!-- 작성 규칙: 본문의 목적에 해당하는 확인만 적고 구현·검증·사용자 인수를 구분합니다. 모든 문서에 코드 시험이나 사용자 인수를 강요하지 않습니다. -->

## 관계와 출처

### 관련 문서

<!-- 작성 규칙: 목적이 있는 직접 관계만 선택적으로 기록합니다. Relation은 requires, designs, implements, verifies, operates, defines, cites 중 하나이며 Target은 기존 링크 규칙을 따릅니다. 모든 문서의 양방향 링크나 외부 HTTP 검사를 강요하지 않습니다. -->

<!--
| Relation | Target | Purpose |
| --- | --- | --- |
| requires | Related document link | Explain the dependency |
-->

<!-- 작성 규칙: 실제 정본 소유자를 향하는 목적 있는 링크와 관계 의미를 적습니다. -->

### 외부 근거

<!-- 작성 규칙: 출처와 적용·제외 이유를 적습니다. 외부 권고나 링크 존재가 실행·승인 권한을 부여하지 않습니다. -->
