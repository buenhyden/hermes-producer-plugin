---
title: "Governed Skills Catalog"
version: "3.0.2"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Governed Skills Catalog

## 문서 개요

### 목적과 독자

문서: Governed Skills Catalog. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin agent execution. 책임 계층: `agent`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 패키지는 거버넌스 대상 워크스페이스 작업을 위한 좁고 재사용 가능한
절차들을 담고 있습니다.

에이전트, 유지 관리자, 리뷰어는 실행 전에 기존 절차를 선택하고 그 소유
authority를 검증하기 위해 이 카탈로그를 사용합니다.

###### Inputs and Outputs

이 카탈로그는 현재의 `skills/*/SKILL.md` 절차 인벤토리를 소유합니다. 공통
정책, 역할, 생애주기, 승인, 또는 provider 런타임 메커니즘은 소유하지 않습니다.
Skill은 SDLC Gate가 아닙니다.

##### Excluded Responsibilities

###### Classification

공통 본문을 읽는 것과 provider-native invocation은 별개의 관측이며, native Skill 설정은 각 provider의
`role-projections.json`에서 생성됩니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [agent-eval](./agent-eval/) | 에이전트 표면이 선언한 동작을 산출하는지 평가 |
| [agent-instruction-surface](./agent-instruction-surface/) | Stage 00 지시 권위와 native 어댑터 조사·변경 |
| [change-review](./change-review/) | 변경 지적을 심각도로 분류하고 명시한 판정 반환 |
| [ci-quality-check](./ci-quality-check/) | 품질 검사를 진단하고 단계별 실제 실행 증거 확인 |
| [git-flow-pr-policy](./git-flow-pr-policy/) | 현재 Git·pull request 규칙을 변경에 적용 |
| [governance-audit](./governance-audit/) | 거버넌스 표면을 조사하고 실행 가능한 처분 도출 |
| [ops-sop](./ops-sop/) | Stage 05 규칙에 맞는 운영 문서 작성 |
| [repo-bootstrap](./repo-bootstrap/) | 템플릿에서 복제한 프로젝트 초기화 |
| [research-brief](./research-brief/) | 구현 전 범위를 좁힌 조사와 권고 도출 |
| [risk-report](./risk-report/) | 변경 위험을 평가하고 처치·owner·관측 신호 연결 |
| [rule-conformance-audit](./rule-conformance-audit/) | 선언한 규칙을 적용 대상 문서·이력과 대조해 측정 |
| [skill-package-conformance](./skill-package-conformance/) | 리소스 완결성과 준비된 package의 정확한 보존 확인 |
| [spec-driven-sdlc](./spec-driven-sdlc/) | 하나의 Spec Package를 작성·실행·검증·종결 |

##### Owners

이 카탈로그의 소유자는 front matter `owner`에 기록된 Governance Architect이며, 이 카탈로그가 소유하는 범위는 위 Purpose의 Inputs and Outputs가 정리합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Agent Governance Hub](../README.md)

###### Policy and Templates

- [Harness Governance](../governance/harness-library.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- Stage 99 Registry (`docs/99.templates/registry.json`)

##### Checks

###### Create and Review

[Harness Governance](../governance/harness-library.md), [Provider Support](../governance/provider-support.md), [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)이 Skill 실행 경계를 소유합니다.

카탈로그의 trigger에 맞는 절차를 읽어 선택합니다. 각 절차의 입력·결과·실패 계약을 적용하되
호출자의 역할이나 승인 범위를 넓히지 않습니다. 검증은 현재 목적과 실제 입력으로
선택하고, 일반 작업 시간·시도 budget을 새 승인 요건으로 만들지 않습니다.

###### Transition and Exit

이 카탈로그 자체에는 상태 전이가 없습니다. Skill의 추가·활성화·교체는 [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)의 승인을 거치며, 구성원이 바뀌면 Documents 표를 갱신합니다.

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
