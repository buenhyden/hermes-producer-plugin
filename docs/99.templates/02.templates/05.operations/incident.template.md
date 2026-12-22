---
title: "{{TITLE}}"
version: "0.1.0"
type: "operation/incident"
status: "open"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "operations"
artifact_id: "{{ARTIFACT_ID}}"
component: "incident"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
lifecycle: "draft"
---
# {{TITLE}}

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Record the observed facts of one incident while it is handled. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the event, impact, timeline, resolution and evidence of one incident. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 현재 사건 범위와 영향; 관찰된 사실과 가설; 대응 및 상태; 후속 의무와 책임의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Impact

<!-- 작성 안내: 대상·시점·확인된 영향. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 추측을 관측 사실로 쓰거나 역사 로그를 변경하지 않는다. -->

##### Affected Users

<!-- 작성 안내: 대상·시점·확인된 영향 중 Affected Users에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Observed Scope

<!-- 작성 안내: 대상·시점·확인된 영향 중 Observed Scope에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

#### Response

<!-- 작성 안내: 실제 수행과 결과. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 추측을 관측 사실로 쓰거나 역사 로그를 변경하지 않는다. -->

##### Timeline

<!-- 작성 안내: 실제 수행과 결과 중 Timeline에 해당하는 사실·규칙만 기록. 각 시각은 명시적 UTC offset을 포함한 ISO 8601로 적습니다. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

| 시각 | 확인된 사실 | 출처 |
| --- | --- | --- |
| {{TIMESTAMP}} | {{CONFIRMED_FACT}} |  |

##### Actions

<!-- 작성 안내: 실제 수행과 결과 중 Actions에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

| Action | Owner | Condition | Evidence |
| --- | --- | --- | --- |
| {{RESPONSE_ACTION}} | {{OWNER}} | {{CURRENT_STATE}} | none |

#### Resolution

<!-- 작성 안내: 복구 관측·현재 위험·담당. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 추측을 관측 사실로 쓰거나 역사 로그를 변경하지 않는다. resolved/closed 상태에서는 실제 관측한 UTC offset 포함 ISO 8601 시각을 resolved_at에, 복구 관측을 resolution_evidence에 적습니다. resolved에서 investigating으로 재조사하면 기존 사실을 보존하고 Timeline에 새 영향을 설명합니다. closed는 종단 상태이며 새 사건에는 새 Incident를 만듭니다. -->

##### Verified State

<!-- 작성 안내: 복구 관측·현재 위험·담당 중 Verified State에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Remaining Work

<!-- 작성 안내: 복구 관측·현재 위험·담당 중 Remaining Work에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

| 역할 | 담당자 | 인계 상태 |
| --- | --- | --- |
| 사고 지휘자 | {{OWNER}} | {{CURRENT_STATE}} |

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
