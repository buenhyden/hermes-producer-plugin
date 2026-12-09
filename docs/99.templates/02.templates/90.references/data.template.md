---
title: "{{TITLE}}"
version: "0.1.0"
type: "reference/data"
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

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Record one dataset: scope, provenance, refresh, schema, repository facts and staleness boundaries. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns one dataset's description; live and private data stay outside the repository. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 자료 출처와 획득 범위; 형식·필드 의미; 품질·유효성·제약; 소비자와 사용 방법의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Purpose

<!-- 작성 규칙: The reproducible repository facts this dataset makes available. -->

##### Consumers

<!-- 작성 규칙: The consumers of this dataset and the decisions they use it for. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{CONSUMER}}

##### Boundaries

<!-- 작성 규칙: Included repositories, paths, commits, time boundary and exclusions, and links to the generating script, source repository state, consumers and superseded datasets. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{DATASET_SCOPE}}

#### Provenance

<!-- 작성 규칙: Where each fact comes from and how it is reproduced. -->

##### Collection

<!-- 작성 규칙: Each source, the collection method, the actual generation command, the event that makes a refresh necessary and the owner who can rerun it. Mark any unverified source explicitly. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{PROVENANCE}}

| Generation command | Refresh trigger | Owner |
| --- | --- | --- |
| {{GENERATION_COMMAND}} | {{REFRESH_TRIGGER}} | {{OWNER}} |

##### Versions and Dates

<!-- 작성 규칙: The revision or capture time of each source and the date it was read. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{CAPTURED_AT}}

#### Interpretation

<!-- 작성 규칙: How to read each field and where the facts stop holding. -->

| Field | Type | Unit | Meaning | Limits |
| --- | --- | --- | --- | --- |
| {{FIELD}} | {{FIELD_TYPE}} | {{UNIT}} | {{FIELD_MEANING}} | {{FIELD_LIMITS}} |

##### Schema and Units

<!-- 작성 규칙: The observed facts with source references and units where relevant; distinguish raw values from interpretations or proposed targets. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{FACT}}

##### Limits

<!-- 작성 규칙: Which source, revision, date or environment change makes each fact stale, and when a consumer must refresh or stop relying on it. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{STALENESS_BOUNDARY}}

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
