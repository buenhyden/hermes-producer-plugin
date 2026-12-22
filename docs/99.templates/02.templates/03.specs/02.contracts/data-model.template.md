---
title: "{{TITLE}}"
version: "0.1.0"
type: "sdlc/data-model"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "specs"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
lifecycle: "draft"
---
# {{TITLE}}

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 개체와 식별; 필드 자료형·제약; 관계와 상태; 읽기·쓰기·이관 경계의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

<!-- 작성 규칙: Place this form at the data-model path the Registry names inside its owning Spec Package and remove every authoring comment. -->

#### Purpose

<!-- 작성 규칙: State which Spec Package behavior this model makes precise. -->

#### Scope

<!-- 작성 규칙: Name the bounded entities this model owns and the ones it deliberately excludes. -->

#### Entities

<!-- 작성 규칙: Table each entity with its fields, types, nullability, and invariants. -->

#### Relationships

<!-- 작성 규칙: State cardinality and ownership direction between the entities above. -->

#### Constraints

<!-- 작성 규칙: Record uniqueness, referential, and lifecycle constraints a validator can check. -->

#### Related Documents

<!-- 작성 규칙: Link the owning Spec, its Plan, and the native contracts that project this model. -->

## 적용과 확인

### 적용 방법

<!-- 작성 규칙: 이 종류의 문서를 실제로 사용하는 방법과 해당 소비자를 적습니다. -->

### 확인 기준

<!-- 작성 규칙: 본문의 목적에 해당하는 확인만 적고 구현·검증·사용자 인수를 구분합니다. 모든 문서에 코드 시험이나 사용자 인수를 강요하지 않습니다. -->

## 관계와 출처

### 외부 근거

<!-- 작성 규칙: 출처와 적용·제외 이유를 적습니다. 외부 권고나 링크 존재가 실행·승인 권한을 부여하지 않습니다. -->
