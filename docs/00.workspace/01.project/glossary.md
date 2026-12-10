---
title: "hermes-producer-plugin Workspace Glossary"
version: "2.0.1"
type: "governance/workspace-glossary"
status: "active"
owner: "Governance Architect"
updated: "2026-12-09"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# hermes-producer-plugin Workspace Glossary

## 문서 개요

### 목적과 독자

Document: hermes-producer-plugin Workspace Glossary. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope).

### 본문과 규칙

#### Purpose

Record this derived workspace's identity bindings. The [Repository Vocabulary](../../../.agents/knowledge/glossary.md) owns common meaning; these local bindings do not redefine it.

#### Scope

Applies to hermes-producer-plugin and its [identity manifest](../../../.project-template.json). Bootstrap binds the reviewed project name and derived workspace mode; product requirements and application-stack decisions remain with their owners.

#### Local Extensions

| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |
| --- | --- | --- | --- | --- | --- | --- |
| LOCAL-WORKSPACE-NAME | Workspace identity name | 작업환경 식별 이름 | Scope: this derived workspace. The identity manifest binds project_name to hermes-producer-plugin. | A common product definition; a branch name | [Project Initialization Intake](../03.process/project-initialization-intake.md) | None |
| LOCAL-ACTIVE-MODE | Active workspace binding mode | 현재 작업환경 바인딩 모드 | Scope: this workspace's identity manifest. `workspace_mode=derived` records personalization after bootstrap and intake. | Derived project (LOCAL-DERIVED-PROJECT); an adopted application stack | [Project Initialization Intake](../03.process/project-initialization-intake.md) | None |

#### Maintenance

Governance Architect owns these local bindings. Update them through their policy owner and the [Versioning policy](../03.process/versioning.md). Local rows use None for Contract Version; change common definitions at the Repository Vocabulary.

#### References

- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)
- [Project Initialization Intake](../03.process/project-initialization-intake.md)
- [Workspace Project Map](README.md)

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [References](#references).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
