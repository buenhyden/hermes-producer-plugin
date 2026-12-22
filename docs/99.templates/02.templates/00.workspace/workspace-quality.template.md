---
title: "{{TITLE}}"
version: "0.1.0"
type: "governance/workspace-quality"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
created: "{{CREATED}}"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "workspace"}
---
# {{TITLE}}

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서를 언제, 누가 읽는지 2~3문장으로 적습니다. 검증 게이트와 품질 위험을 판단하는 유지관리자와 AI Agent가 읽습니다. 근거: ISO/IEC 25010. -->

### 책임과 적용 범위

<!-- 작성 규칙: 이 문서가 소유하는 품질 기준과 다른 정책이 소유하는 승인·배포 책임을 구분합니다. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 적용 전에 확인할 선행 조건, 의존 정책과 제약을 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 아래 H4는 Architecture Archive 계약이 이 kind에 요구하는 필수 절입니다. 제목을 바꾸거나 빼지 않습니다. 적용되지 않는 절은 이유와 실제 소유자를 적습니다. -->

#### Quality Attributes and Risk Levels

<!-- 작성 규칙: 품질 속성과 위험 등급: ISO/IEC 25010 품질 특성별 측정 기준과 위험 등급을 적습니다. -->

| Attribute | Measure | Risk level | Owner |
| --- | --- | --- | --- |

#### Stage Verification Matrix

<!-- 작성 규칙: 단계별 검증 매트릭스: Commit, Push, PR, Merge 단계마다 실행할 검사와 게이트를 적습니다. -->

| Stage | Check | Gate | Evidence |
| --- | --- | --- | --- |

#### Failure Handling and Exceptions

<!-- 작성 규칙: 실패 처리 및 예외 기준: 실패·미실행 결과의 처리와 허용되는 예외의 조건을 적습니다. NOT_RUN을 PASS로 적지 않습니다. -->
## 적용과 확인

### 적용 방법

<!-- 작성 규칙: 사람 또는 AI Agent가 이 문서의 규칙·절차를 실제로 적용하는 단계와 해당 소비자를 적습니다. -->

### 확인 기준

<!-- 작성 규칙: 준수 여부를 판별할 검증 명령, 자동 검사, 수동 검토 기준을 적고 구현·검증·사용자 인수를 구분합니다. 모든 문서에 코드 시험이나 사용자 인수를 강요하지 않습니다. -->

## 관계와 출처

### 관련 문서

<!-- 작성 규칙: 상위 정본, 하위 소비자, 연관 지속 문서만 기록합니다. Relation은 requires, designs, implements, verifies, operates, defines, cites 중 하나입니다. 지속 문서는 docs/02.architecture, docs/03.specs, docs/98.archive의 개별 본문을 링크하지 않습니다. -->

<!--
| Relation | Target | Purpose |
| --- | --- | --- |
| requires | Related document link | Explain the dependency |
-->

### 외부 근거

<!-- 작성 규칙: 참조한 국제 표준, 공식 문서, 외부 연구와 그 적용·제외 이유를 적습니다. 외부 권고나 링크 존재가 실행·승인 권한을 부여하지 않습니다. -->
