---
title: "{{TITLE}}"
version: "0.1.0"
type: "sdlc/architecture-decision"
status: "proposed"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "architecture"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
---
# {{TITLE}}

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Record one architecture decision: its context, choice, alternatives, consequences and lineage. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the decision, its authority and effect, the alternatives weighed and the follow-up responsibility. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 현재 맥락; 고려한 대안; 선택과 이유; 현재 영향과 관련 설명의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Context

<!-- 작성 규칙: The situation that needs a decision. Do not treat accepted as implemented or accepted work. -->

##### Problem and Drivers

<!-- 작성 규칙: The problem, the forces driving the decision and its constraints. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Decision Scope

<!-- 작성 규칙: What the decision covers and the consumers it affects. If nothing applies, state why and what would change that; never write a bare N/A. -->

#### Options

<!-- 작성 규칙: The comparison of feasible options, with cost and risk. -->

##### Considered Options

<!-- 작성 규칙: The alternatives actually considered. If nothing applies, state why and what would change that; never write a bare N/A. -->

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Trade-offs

<!-- 작성 규칙: Benefits, risks, costs and why each other option was not chosen. If nothing applies, state why and what would change that; never write a bare N/A. -->

#### Decision

<!-- 작성 규칙: The decision made and its effect. -->

##### Chosen Option

<!-- 작성 규칙: The choice, when it applies and the normative owner. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Authority and Effect

<!-- 작성 규칙: Who decided, the approval evidence and when it takes effect. If nothing applies, state why and what would change that; never write a bare N/A. -->

#### Consequences

<!-- 작성 규칙: The results of the decision and who is responsible for them. -->

##### Impacts

<!-- 작성 규칙: Effects on implementation, operations and quality, plausible failure modes and mitigations. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Follow-up

<!-- 작성 규칙: Rollout, recovery, follow-up responsibility, the evidence that confirms the decision was applied, the signal for reconsideration, and the requirements, grounds and earlier or later decisions it relates to. If nothing applies, state why and what would change that; never write a bare N/A. -->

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
