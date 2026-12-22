---
title: "{{TITLE}}"
version: "0.1.0"
type: "governance/workspace-decision"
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

<!-- 작성 규칙: 이 문서를 언제, 누가 읽는지 2~3문장으로 적습니다. 이 결정이 영향을 미치는 워크스페이스 유지관리자와 AI Agent가 읽습니다. 근거: MADR. -->

### 책임과 적용 범위

<!-- 작성 규칙: 지속 워크스페이스 제어 평면 결정만 소유하며 제품 개발 설계(docs/02.architecture)와 분리합니다. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 적용 전에 확인할 선행 조건, 의존 정책과 제약을 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 아래 H4는 Architecture Archive 계약이 이 kind에 요구하는 필수 절입니다. 제목을 바꾸거나 빼지 않습니다. 적용되지 않는 절은 이유와 실제 소유자를 적습니다. -->

#### Context and Decision Drivers

<!-- 작성 규칙: 현재 맥락과 결정 동인: 해결하려는 문제와 의사결정을 이끈 핵심 기준을 적습니다. -->

#### Considered Options

<!-- 작성 규칙: 검토한 대안: 최소 2개 이상의 대안과 각 대안의 장단점을 적습니다. -->

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

#### Decision and Rationale

<!-- 작성 규칙: 선택된 결정과 이유: 최종 선택, 적용 시점과 승인 근거를 적습니다. -->

#### Consequences and Follow-up

<!-- 작성 규칙: 긍정적·부정적 영향 및 후속 조치: 트레이드오프, 후속 적용 대상과 재검토 신호를 적습니다. -->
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
