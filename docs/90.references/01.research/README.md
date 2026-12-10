---
title: "Research Index"
version: "1.0.1"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-09"
scope: {"subject": "hermes-producer-plugin reference evidence", "layer": "reference"}
---
# Research Index

## 문서 개요

### 목적과 독자

문서: Research Index. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin reference evidence. 책임 계층: `reference`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 패키지는 Stage 90의 Research 계열을 색인합니다. 각 프로젝트는 검토된 증거 패키지를 선택하고, 출처와 요구사항 추적성을 잃지 않으면서 그것을 갱신합니다.

- Research 패키지를 추가하거나 갱신하는 연구자와 증거 관리자.
- 근거 기반 주장과 인용을 소비하는 엔지니어와 리뷰어.
- Technical Writer 하에서 Research 패키지를 작성하거나 검증하는 에이전트.

###### Inputs and Outputs

이 패키지는 Research 질문과 근거 기반 주장을 소유합니다.

직접 자식은 `NNNN-<slug>/` 디렉터리이고 `README.md`와 `m####-*.md` 멤버를 가진 패키지만 등록합니다.

##### Excluded Responsibilities

###### Classification

기준과 관찰된 증거는 Audit에 속하고, 스키마와 출처는 Data에 속하며, 활성 런타임 정책은 각각의 소유 Stage에 속합니다.

Research 패키지는 질문, 출처 기록, 주장, 한계, 권고를 등록된 식별자를 통해 서로 연결합니다. 브랜치와 저장소 관찰은 증거이지, 외부 Source나 런타임 채택이 아닙니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| None | 직접 하위 문서가 없습니다. |

##### Owners

구성원 작성·검증은 Technical Writer가, 색인 유지는 Docs Governance가 맡으며 그 역할 링크는 Usage의 Entry Points에 있습니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

이 색인은 References Hub 아래에서 Audits와 Data 색인과 연결됩니다.

- [References Hub](../README.md)
- [Audits](../02.audits/README.md)
- [Data](../03.data/README.md)

###### Policy and Templates

프로필, 식별, 라이프사이클, 섹션 형태는 오직 Stage 99 registry에 의해서만 정의됩니다.

- 책임 역할: [Technical Writer](../../../.agents/roles/technical-writer.md)(작성·검증), [Docs Governance](../../../.agents/roles/docs-governance.md)(색인)
- [Stage 99 registry](../../99.templates/registry.json)

##### Checks

###### Create and Review

패키지 README는 `reference/research-pack` 양식(Overview, Scope, Findings, Verification, Related Documents)을 따르고, 모든 멤버는 공통 역할 core `research` 역할의 Question and Scope, Sources, Analysis, Application and Limits를 기록합니다.

구성원 추가·수정과 참조 점검은 Technical Writer가 맡고, 색인 유지는 Docs Governance가 맡습니다. 색인 표는 `bash scripts/docs/update-doc-readme-index.sh 90.references/research`로 갱신합니다.

###### Transition and Exit

패키지 제거는 별도로 승인된 Task에서만 하며, 제거된 패키지는 Git history로 남습니다.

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
