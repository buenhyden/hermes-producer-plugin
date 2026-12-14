---
title: "Template Forms"
version: "4.0.1"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin document templates", "layer": "template"}
---
# Template Forms

## 문서 개요

### 목적과 독자

문서: Template Forms. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin document templates. 책임 계층: `template`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 디렉터리는 family별로 묶인 모든 재사용 가능한 양식을 담고 있으며,
registry profile ID가 작성자가 사용할 양식을 결정합니다. 독자는 다음과 같습니다.

- 작성자와 agent
- Template maintainer

###### Inputs and Outputs

입력은 Registry의 `family:kind` profile ID 선택이고, 출력은 그 profile의 공통 외피와 역할 payload를 채운 문서 또는 명시적으로
추출해 렌더링한 native payload입니다. native 정의 전체를 실행면에 복사하지 않습니다.

##### Excluded Responsibilities

###### Classification

[registry](../registry.json)에서 필요한 `family:kind` profile ID를 찾은 뒤,
그 profile의 `template` 정의를 선택합니다. 일반 Markdown은 공통 외피를
채우고 native Markdown은 명시된 출력 payload만 기존 renderer로 생성합니다. profile ID가 authoritative한
선택을 제공하며, 양식이 위치한 하위 디렉터리는 양식을 둘러보는 사람을 위한
편의일 뿐 유지해야 할 두 번째 catalog가 아닙니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [00.workspace](./00.workspace/) | Stage 00 workspace 양식 (공통 어휘) |
| [01.requirements](./01.requirements/) | Stage 01 양식 |
| [02.architecture](./02.architecture/) | Stage 02 양식 |
| [03.specs](./03.specs/) | Stage 03 Spec Package 양식 |
| [05.operations](./05.operations/) | Stage 05 양식 |
| [90.references](./90.references/) | Stage 90 양식 |
| [91.agent-governance](./91.agent-governance/) | 공통 agent 지침·역할·Skill·prompt·knowledge 양식 |
| [92.runtime](./92.runtime/) | provider runtime 양식 |
| [93.common](./93.common/) | README·changelog와 W/A가 재사용하는 rule·control·contract 양식 |
| [94.evaluations](./94.evaluations/) | 평가 기록 양식 |
| [98.archive](./98.archive/) | Stage 98 양식 |

##### Owners

이 index의 소유자는 front matter `owner`에 기록된 Docs Governance입니다.

양식과 profile의 binding은 Registry가 유일하게 기록하며, 이 사실은 Usage의 Checks 아래 Create and Review에 적혀 있습니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

상위 기준은 Stage 99 Template Catalog와 Registry이며, 하위는 위 Documents 표의 Stage별 양식 디렉터리입니다.

###### Policy and Templates

이 디렉터리의 현행 규범과 양식 참조는 Registry와 Template Catalog가 소유하며, 아래 목록은 그 연결입니다.

- [Template Catalog](../README.md)
- [Document Contract Registry](../registry.json)

##### Checks

###### Create and Review

registry가 양식을 선택합니다; 양식은 authoritative target, profile 규칙,
validator 동작을 선언하지 않습니다. validation 전에 모든 prompt를 대체하고
authoring comment를 제거합니다. Registry가 어떤 profile을 어떤 양식이
지원하는지를 기록하는 유일한 곳이므로, 이 README는 family 디렉터리만
나열하고 form-to-profile binding은 담지 않습니다. index generator가
Documents table을 작성합니다. Guide, Policy, Runbook의 서로 다른 H2 순서는
현재 Stage 99 profile에서, H3는 등록된 양식에서 읽습니다. 사람을 위한 governance rule/control/contract는
Policy core payload를 유지합니다. Role·Prompt·Knowledge는 공통 외피 안의
등록된 payload를 사용하고, native Skill·provider adapter는 별도 출력 문법을
보존합니다. 양식의 `draft`는 새
사본의 시작 상태이며 현재 문서의 status를 덮어쓰지 않습니다. 작성
주석과 placeholder는 발행 전 실제 내용으로 교체합니다.

Spec와 Plan 양식은 승인 권한의 다섯 상태만 기록합니다.
현재 Plan의 역할 payload `Work Breakdown`은 `Work Unit | Outcome | Depends On |
Owner | Write Scope | Acceptance | Checks`로 예정 작업과 검사를 잇습니다.
이전 동결 generation의 열은 해당 원래 판본에서 읽습니다. 실제 실행과 완료는 Task에서
읽습니다. 단일 Task는 frontmatter `status`가 필수이고, 복수 item Task는
그 key를 제거한 뒤 `Execution Log > Work Performed`의 H4 `Execution Items`에
`Item | Work Unit | Owner | Status | Blocker`를 기록합니다.

###### Transition and Exit

양식을 바꾸려면 Registry profile, 이 폴더의 template, 생성기와 판독기, 검사기와
시험을 하나의 승인된 Spec에서 함께 바꿉니다. 공통 계약 판본이 바뀌면 채택 기록과
digest가 같은 변경에서 갱신되고, 현재 문서는 form-migration receipt로 이행합니다.
양식을 폐지할 때는 그 profile의 대상 문서, `consumer_paths`의 소비자와 Stage 99
README의 링크를 같은 변경에서 정리합니다. 각 문서의 상태 전이와 승격은 이 폴더가
아니라 문서 자신의 profile과 SDLC가 정합니다.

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
