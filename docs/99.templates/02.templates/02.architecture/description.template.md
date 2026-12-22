---
title: "{{TITLE}}"
version: "0.1.0"
type: "sdlc/architecture-description"
status: "draft"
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

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Describe the current system structure, interfaces, quality constraints and the decisions that shape them. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the current building blocks, runtime and interface contracts, decision links and their trace to requirements. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 설명 대상과 경계; 구조와 인터페이스; 실행·배포 관점; 품질 속성과 관련 결정의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Context and Boundaries

<!-- 작성 규칙: Why this current structure exists and what it must respect. Do not treat past execution logs as current structure. -->

##### System Boundary

<!-- 작성 규칙: The system, version and environment boundary described, the intended readers, and external actors, systems and data flows. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Constraints

<!-- 작성 규칙: Requirement, quality, technical and security constraints. If nothing applies, state why and what would change that; never write a bare N/A. -->

#### Structure

<!-- 작성 규칙: The structure that applies now. State the solution strategy before the components. -->

##### Building Blocks

<!-- 작성 규칙: Components, their responsibilities and owners. In each diagram give a title, type, scope and legend, name every element and its abstraction level, and label every relationship with its intent, direction and protocol. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Interfaces

<!-- 작성 규칙: Inputs, outputs, calls, schemas and compatibility conditions between components. If nothing applies, state why and what would change that; never write a bare N/A. -->

<!-- Conditional table: only when an external interface exists. -->

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |

#### Runtime Behavior

<!-- 작성 규칙: Runtime, deployment and interactions: the important request, data and failure flows between components. -->

##### Normal Flow

<!-- 작성 규칙: The main runtime and deployment flows, recurring crosscutting concepts and differences between environments. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Failure and Recovery

<!-- 작성 규칙: Failure, retry, isolation and recovery boundaries. If nothing applies, state why and what would change that; never write a bare N/A. -->

#### Quality Scenarios

<!-- 작성 규칙: Quality scenarios and how each is verified. -->

##### Scenarios

<!-- 작성 규칙: Quality scenarios, risks and their follow-up owners. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Trade-offs

<!-- 작성 규칙: Measured trade-offs, unresolved risks and technical debt, and the domain terms a reader needs. If nothing applies, state why and what would change that; never write a bare N/A. -->

#### Decisions and Adoption

<!-- 작성 규칙: The decisions behind the structure and how far the current implementation adopts them. -->

##### Decisions

<!-- 작성 규칙: The ADRs and choices in effect, with their reasons; link each significant decision to its ADR instead of restating it. If nothing applies, state why and what would change that; never write a bare N/A. -->

##### Adoption Boundaries

<!-- 작성 규칙: Links between requirements and design constraints, the current version, what it replaces and historical references. If nothing applies, state why and what would change that; never write a bare N/A. -->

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
