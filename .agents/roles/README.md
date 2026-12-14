---
title: "Governance Roles"
version: "4.0.2"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Governance Roles

## 문서 개요

### 목적과 독자

문서: Governance Roles. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin agent execution. 책임 계층: `agent`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

이 패키지는 워크스페이스가 사용하는 현재의 정규 역할 파일들
(current canonical role files)을 담고 있습니다. 각 역할은 미션과 소유 경계
(ownership boundaries)를 하나의 현재 계약 안에 결합합니다.

###### Audience
오케스트레이터, 전문 에이전트, 런타임 어댑터 유지 관리자, 그리고 리뷰어는
소유권을 선택하고 검증하기 위해 이 패키지를 사용합니다.

###### Inputs and Outputs

역할 파일은 미션, 입력, 출력, 허용된 변경과 금지된 변경, hard stop, 그리고
handoff를 소유합니다.

##### Excluded Responsibilities

###### Classification

`.claude/agents/*.md`와 `.codex/agents/*.toml`에 있는
provider-native projections(공급자 네이티브 프로젝션)는 정규 파일명을
따르고, 자신의 네이티브 메타데이터를 보존하며, 역할 본문을 복사하지 않고 이
파일들로 라우팅합니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [agent-evaluator.md](./agent-evaluator.md) | Agent Evaluator |
| [backend-engineer.md](./backend-engineer.md) | Backend Engineer |
| [code-reviewer.md](./code-reviewer.md) | Code Reviewer |
| [docs-governance.md](./docs-governance.md) | Docs Governance |
| [frontend-engineer.md](./frontend-engineer.md) | Frontend Engineer |
| [git-commit.md](./git-commit.md) | Git Commit |
| [governance-architect.md](./governance-architect.md) | Governance Architect |
| [infra-devops.md](./infra-devops.md) | Infra DevOps |
| [ops-manager.md](./ops-manager.md) | Ops Manager |
| [platform-engineer.md](./platform-engineer.md) | Platform Engineer |
| [product-manager.md](./product-manager.md) | Product Manager |
| [qa-inspector.md](./qa-inspector.md) | QA Inspector |
| [researcher.md](./researcher.md) | Researcher |
| [risk-manager.md](./risk-manager.md) | Risk Manager |
| [security-engineer.md](./security-engineer.md) | Security Engineer |
| [sre-ops.md](./sre-ops.md) | SRE Ops |
| [system-architect.md](./system-architect.md) | System Architect |
| [technical-writer.md](./technical-writer.md) | Technical Writer |
| [role-projections.json](./role-projections.json) | provider 공통 역할 설명과 모델 분류 |

##### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect이며, 역할 파일이 소유하는 범위는 위 Purpose의 Inputs and Outputs가 정리합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

상위 색인은 [Agent Governance Hub](../README.md)입니다. 역할 파일의 provider-native projection은 [Claude](../../.claude/README.md)와 [Codex](../../.codex/README.md) surface가 보유합니다.

###### Policy and Templates

- [Role activation](../governance/role-activation.md)
- [Role routing](../governance/role-routing.md)
- [Approval boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Provider support matrix](../governance/provider-support.md)

##### Checks

###### Create and Review

[Role Activation](../governance/role-activation.md)과 [Role Routing](../governance/role-routing.md)이 역할 선택과 배정 규칙을 소유합니다.

###### Transition and Exit

이 색인 자체에는 상태 전이가 없습니다. 역할 파일이 추가되거나 제거되면 Documents 표를 갱신하며, 역할 선택과 배정의 변경은 위 Entry Points의 Policy and Templates가 나열한 정책이 소유합니다.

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
