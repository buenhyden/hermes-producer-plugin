---
title: "Common Knowledge Index"
version: "4.0.1"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Common Knowledge Index

## 문서 개요

### 목적과 독자

문서: Common Knowledge Index. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin agent execution. 책임 계층: `agent`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 패키지는 에이전트가 올바른 소유자를 빠르게 찾기 위해 읽는 선별된
orientation 자료와 기존 소유자가 없는 검토된 재사용 사실을 담을 수 있습니다.
지도는 소유자를 안내하고, 용어집(Repository Vocabulary)은 공통 정책·거버넌스
용어의 의미 정의 정본이며 운영 규칙은 각 정책이 소유합니다. 사실은 출처와 유효
범위를 갖춘 하나의 현재 기록으로 유지합니다.

###### Audience
세션을 시작하거나 주 역할(primary role)을 변경하는 에이전트, 그리고 어떤
관심사가 어느 소유자로 귀결되는지를 한눈에 확인해야 하는 유지 관리자.

###### Inputs and Outputs

기존 구현 또는 정책 소유자가 없는 검토된 사실만
[Memory and Context](../governance/memory-and-context.md)의 요건을 충족한 뒤
등록된 knowledge 문서의 Entries에 둘 수 있습니다. Stage 90은 필요한 출처
증거를 담고, 동일한 현재 사실 본문을 중복해서 보유하지 않습니다.

##### Excluded Responsibilities

###### Classification

project map은 소유자 안내를 맡습니다. 공통 용어 의미의 단일 정본은 [Repository Vocabulary](./glossary.md)입니다. 규칙, 역할 계약, Skill 절차,
문서 형식, Task 실행 상태는 해당 소유자를 가리키며 여기로 복사하지 않습니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [glossary.md](./glossary.md) | Repository Vocabulary |
| [project-map.md](./project-map.md) | Project Map |

##### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect이며, 각 문서가 맡는 범위는 위 Excluded Responsibilities의 Classification이 정리합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Agent Governance Hub](../README.md)
- [Prompt Contracts](../prompts/README.md)
- Stage 90 References (`docs/90.references/README.md`)

###### Policy and Templates

- [Agent Bootstrap Governance](../governance/bootstrap.md)
- [Memory and Context](../governance/memory-and-context.md)

##### Checks

###### Create and Review

[Memory and Context](../governance/memory-and-context.md)와 [Bootstrap](../governance/bootstrap.md)이 사실 등록과 읽기 경계를 소유합니다.

###### Transition and Exit

이 색인 자체에는 상태 전이가 없습니다. 사실의 승격·정정·삭제는 [Memory and Context](../governance/memory-and-context.md)가 소유하며, 구성원이 바뀌면 Documents 표를 갱신합니다.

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
