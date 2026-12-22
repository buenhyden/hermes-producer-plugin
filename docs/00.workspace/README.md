---
title: "Workspace Governance"
version: "2.0.2"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Governance

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

사람과 에이전트가 함께 지키는 워크스페이스(W) 계층 정책과 현재 작업환경의
구조·유지 문서를 연결합니다. 공통 실행 용어는 공통 glossary가, 구체적인 로컬
바인딩은 이곳의 project glossary가 소유합니다.
에이전트 실행(A)과 실행 강제(I) 정책은 [Agent Governance](../../.agents/governance/README.md)가 소유합니다.

###### Audience
워크스페이스 정책을 찾거나 바꾸는 사람과 에이전트.

###### Inputs and Outputs

규칙(rule)은 지속되는 의미를 서술합니다. 통제(control)는 그 의미를 시행
(enforcement), 증거, 예외, 검증에 결부시킵니다.

##### Excluded Responsibilities

에이전트 실행(A)과 실행 강제(I) 규칙은 `.agents/governance/`에, 제품 요구와
구조는 Stage 01·02에, 제품 운영 절차는 Stage 05에, 문서 형식은 Stage 99에, 실행
상태는 현재의 Spec Package에 속합니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [01.project](./01.project/) | Workspace Project Map |
| [02.architecture](./02.architecture/) | Workspace Architecture |
| [03.process](./03.process/) | Workspace Process Policies |
| [04.quality](./04.quality/) | Workspace Quality Policies |
| [05.environment](./05.environment/) | Workspace Environment Policies |
| [06.maintenance](./06.maintenance/) | Workspace Maintenance |

##### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect입니다.

###### Authority Boundary

소유 파일을 다시 서술하는 대신 그 파일을 수정합니다. 각 정책의 책임 계층은
SDLC의 Responsibility Layers가 정합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Docs Index](../README.md)
- [Agent Governance](../../.agents/governance/README.md)

###### Policy and Templates

- Document Registry (`docs/99.templates/registry.json`)

##### Checks

###### Create and Review

정책을 추가하기 전에, 어떤 현재의 소유자도 그 규칙을 흡수할 수 없음을
증명합니다. 공통 점검에는 `bash scripts/ws.sh validate`를 사용합니다.

###### Transition and Exit

이 색인 자체에는 상태 전이가 없습니다. 정책이 추가되거나 제거되면 Documents 표를 갱신합니다.
