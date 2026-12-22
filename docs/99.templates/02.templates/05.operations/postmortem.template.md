---
title: "{{TITLE}}"
version: "0.1.0"
type: "operation/postmortem"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "operations"
artifact_id: "{{ARTIFACT_ID}}"
component: "postmortem"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
---
# {{TITLE}}

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Review one closed incident to find causes and corrective actions. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the causal analysis, impact review, corrective actions and their verification. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 사건 범위; 근거가 있는 원인·기여 조건; 개선 조치와 책임; 효과 확인의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Facts

<!-- 작성 안내: 발생·영향·관측. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 검증하지 않은 원인 확정·책임 전가·미실행 조치 완료를 금지한다. -->

##### Timeline

<!-- 작성 안내: 발생·영향·관측 중 Timeline에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Impact

<!-- 작성 안내: 발생·영향·관측 중 Impact에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

#### Causes

<!-- 작성 안내: 검증한 원인·불확실성. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 검증하지 않은 원인 확정·책임 전가·미실행 조치 완료를 금지한다. -->

##### Contributing Factors

<!-- 작성 안내: 검증한 원인·불확실성 중 Contributing Factors에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Uncertainty

<!-- 작성 안내: 검증한 원인·불확실성 중 Uncertainty에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

#### Actions

<!-- 작성 안내: 효과를 판정할 조치·소유자. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 검증하지 않은 원인 확정·책임 전가·미실행 조치 완료를 금지한다. -->

##### Prevention

<!-- 작성 안내: 효과를 판정할 조치·소유자 중 Prevention에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Owners and Checks

<!-- 작성 안내: 효과를 판정할 조치·소유자 중 Owners and Checks에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

| Action | Owner | Condition | Evidence |
| --- | --- | --- | --- |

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
