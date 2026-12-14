---
title: "Requirements Hub"
version: "5.0.2"
type: "common/readme"
status: "active"
owner: "Product Manager"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Requirements Hub

## 문서 개요

### 목적과 독자

문서: Requirements Hub. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Product Manager. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

Stage 01은 솔루션과 무관한 제품 요구사항과 관찰 가능한 인수 결과를 담습니다. 제품 소유자, 아키텍트, Spec 작성자와 리뷰어가 현재 요구사항을 찾는 진입점입니다.

###### Inputs and Outputs

이 디렉터리는 `####-slug.md` 형식의 flat Requirement Package 파일을 관리합니다. 문서 경계와 PRD·SRS·Interface Requirement 관점은 [Documentation Protocol](../00.workspace/03.process/0002-documentation-protocol.md)을 따릅니다.

##### Excluded Responsibilities

Architecture 선택, Spec 범위의 설계와 Task, 운영 절차와 과거 이력 본문은 각자의 stage에서 찾습니다.

#### Current Contents

##### Paths

현재 요구사항 문서는 아래 목록에서 확인합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [0002-producer-local-adoption.md](./0002-producer-local-adoption.md) | 요구사항 검토 초안 |
| [0001-project-intake.md](./0001-project-intake.md) | Project Initialization Intake |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |

###### Classification

하위 유형은 없고 모든 Requirement Package는 `####-slug.md` 형식의 flat 파일입니다. 목록의 AGENTS.md와 CLAUDE.md는 폴더 라우트이며 Requirement 본문이 아닙니다.

##### Owners

초기화 기록과 Producer 반입 요구사항 초안의 소유 역할은 [Product Manager](../../.agents/roles/product-manager.md)입니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Architecture](../02.architecture/README.md)
- [Spec Packages](../03.specs/README.md)
- [Operations](../05.operations/README.md)

###### Policy and Templates

아래 Registry 링크는 이 단계의 양식과 프로필 정본입니다.

- [Document Registry](../99.templates/registry.json)

##### Checks

###### Create and Review

요구사항과 인수 기준을 확인하고, 구조적 선택이 바뀌면 Architecture를 함께 검토합니다. 문서 양식은 [Stage 99 Registry](../99.templates/registry.json)의 `sdlc:requirement` profile로 선택합니다. 실행 승인, 증거와 완료 판정은 소유 [Spec Package](../03.specs/README.md)의 Task가 기록합니다.

###### Transition and Exit

요구사항 문서의 효력은 해당 Requirement Package의 `status`에 기록합니다. 실행 승인, 증거와 완료 판정은 소유 Spec Package의 Task가 기록하며, 철회된 Requirement의 ID는 이력으로 남습니다.

## 적용과 확인

### 적용 방법

적용 방법: [Usage](#usage).

### 확인 기준

확인 기준: [Checks](#checks).

## 관계와 출처

### 관련 문서

내용: [본문과 규칙](#본문과-규칙).

### 외부 근거

내용: [본문과 규칙](#본문과-규칙).
