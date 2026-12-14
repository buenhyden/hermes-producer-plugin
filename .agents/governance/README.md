---
title: "Governance Policies Index"
version: "4.0.6"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Governance Policies Index

## 문서 개요

### 목적과 독자

문서: Governance Policies Index. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin agent execution. 책임 계층: `agent`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 패키지는 에이전트 실행(A)과 실행 강제(I) 계층의 현재 규칙(rule)과
통제(control)를 담고 있습니다. 사람과 에이전트가 함께 지키는 워크스페이스
정책(W)은 [Workspace Policies](../../docs/00.workspace/README.md)가 소유합니다.
각 관심사는 하나의 소유 파일을 가지며, 삭제된 호환성 절차와 정책 사본은
리다이렉트가 아니라 Git을 통해 복구됩니다.

###### Audience
거버넌스 질문을 해결하거나 강제 가능한(enforceable) 워크스페이스 계약을
변경하는 에이전트와 인간.

###### Inputs and Outputs

규칙(rule)은 지속되는 의미를 서술합니다. 통제(control)는 그 의미를 시행
(enforcement), 증거, 예외, 검증에 결부시킵니다.

##### Excluded Responsibilities

운영상의 제품 절차는 Stage 05에 속하고, 문서 형식은 Stage 99에 속하며, 실행
상태는 현재의 Spec Package에 속합니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [bootstrap.md](./bootstrap.md) | Agent Bootstrap Governance |
| [budget-and-context.md](./budget-and-context.md) | Budget and Context Control |
| [example-admissions.json](./example-admissions.json) | example-admissions.json |
| [formatting-and-linting.md](./formatting-and-linting.md) | Formatting and Linting Ownership |
| [harness-library.md](./harness-library.md) | Harness Governance |
| [hook-capability-registry.json](./hook-capability-registry.json) | 3개 공급자 및 Git 후크 역량 등록부 |
| [interaction-policy.json](./interaction-policy.json) | Task 단위 질문 예산 정책(schema 2.0.0) |
| [memory-and-context.md](./memory-and-context.md) | Memory and Context |
| [model-policy.md](./model-policy.md) | Model Policy & Reasoning Effort |
| [preflight.md](./preflight.md) | Preflight |
| [provider-support.md](./provider-support.md) | Provider Support Matrix |
| [role-activation.md](./role-activation.md) | Role Activation |
| [role-routing.md](./role-routing.md) | Role Routing |
| [shared-memory-contract.json](./shared-memory-contract.json) | 공유 메모리 3DB·세대 배치 계약(2.0.0) |
| [skill-discovery-contract.json](./skill-discovery-contract.json) | 3개 공급자 스킬 발견·경계 계약(1.0.0) |

##### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect입니다.

###### Authority Boundary

소유 파일을 다시 서술하는 대신 그 파일을 수정합니다. `bootstrap.md`는 세션
진입 순서를, `preflight.md`는 실행 전 확인을, `harness-library.md`는
provider-native 어댑터, 훅, 실행 통합(executable integration) 제약을
소유합니다. 각 정책의 책임 계층은 [SDLC](../../docs/00.workspace/03.process/0006-sdlc.md)의
Responsibility Layers가 정합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Agent Governance Hub](../README.md)
- [Roles](../roles/README.md)
- [Provider Support](./provider-support.md)
- [Workspace Policies](../../docs/00.workspace/README.md)

###### Policy and Templates

- [SDLC](../../docs/00.workspace/03.process/0006-sdlc.md)
- Document Registry (`docs/99.templates/registry.json`)

##### Checks

###### Create and Review

정책을 추가하기 전에, 어떤 현재의 소유자도 그 규칙을 흡수할 수 없음을
증명합니다. 정책은 의미론적(semantic)으로 유지하고, 통제는 관측 가능하게
유지하며, 런타임 고유의 절차는 provider 또는 운영 surface에 유지합니다.
공통 점검에는 `bash scripts/ws.sh validate`를 통해 `scripts/validation/**`를
사용합니다. provider 어댑터는 다른 provider의 훅을 재생(replay)하지 않습니다.

###### Transition and Exit

이 색인 자체에는 상태 전이가 없습니다. 정책이 추가되거나 제거되면 Documents 표를 갱신하며, 보존과 처분은 [Template Document Lifecycle](../../docs/00.workspace/03.process/0008-template-document-lifecycle.md)이 소유합니다.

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
