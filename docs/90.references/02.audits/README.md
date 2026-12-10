---
title: "Audits Index"
version: "1.0.1"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-09"
scope: {"subject": "hermes-producer-plugin reference evidence", "layer": "reference"}
---
# Audits Index

## 문서 개요

### 목적과 독자

문서: Audits Index. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin reference evidence. 책임 계층: `reference`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 패키지는 Stage 90의 Audit 계열을 색인합니다. Audit 패키지는 명시된 범위와 기준을, 그것을 점검하며 관찰한 증거와 함께 기록합니다.

- Audit 패키지를 추가하거나 갱신하는 감사자와 증거 관리자.
- 발견 사항을 그 기준과 증거로 거슬러 추적하는 엔지니어와 리뷰어.
- Technical Writer 하에서 Audit 패키지를 작성하거나 검증하는 AI 에이전트.

###### Inputs and Outputs

이 패키지는 Audit 기준과 관찰된 증거를 소유합니다.

직접 자식은 `NNNN-<slug>/` 디렉터리이고 `README.md`와 `m####-*.md` 멤버를 가진 패키지만 등록합니다.

##### Excluded Responsibilities

###### Classification

근거 기반 연구 질문과 주장은 Research에 속하고, 스키마와 출처는 Data에 속하며, 활성 런타임 정책과 시정조치 추적은 각각의 소유 Stage에 속합니다.

#### Current Contents

##### Paths

Audit 패키지가 없으면 Documents 표에는 빈 상태 행 하나만 남습니다. 이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| None | 직접 하위 문서가 없습니다. |

##### Owners

구성원 작성·검증은 Technical Writer가, 색인 유지는 Docs Governance가 맡으며 그 역할 링크는 Usage의 Entry Points에 있습니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

이 색인은 References Hub 아래에서 Research와 Data 색인과 나란히 놓입니다.

- [References Hub](../README.md)
- [Research](../01.research/README.md)
- [Data](../03.data/README.md)

###### Policy and Templates

프로필, 식별, 라이프사이클, 섹션 형태는 오직 [Stage 99 registry](../../99.templates/registry.json)에 의해서만 정의됩니다.

- 책임 역할: [Technical Writer](../../../.agents/roles/technical-writer.md)(작성·검증), [Docs Governance](../../../.agents/roles/docs-governance.md)(색인)
- [Stage 99 registry](../../99.templates/registry.json)

##### Checks

###### Create and Review

각 Audit 패키지의 멤버는 패키지에 명시된 기준에 대한 발견 사항, 격차, 시정조치, 검증 상태를 기록합니다. 구성원 추가·수정과 참조 점검은 Technical Writer가 맡고, 색인 유지는 Docs Governance가 맡습니다. 색인 표는 `bash scripts/docs/update-doc-readme-index.sh 90.references/audits`로 갱신합니다.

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
