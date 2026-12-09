---
title: "Project-Template Workspace Glossary"
version: "2.0.0"
type: "governance/workspace-glossary"
status: "active"
owner: "Governance Architect"
updated: "2026-11-20"
scope: {"subject": "Project-Template", "layer": "workspace"}
---
# Project-Template Workspace Glossary

## 문서 개요

### 목적과 독자

Document: Project-Template Workspace Glossary. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: Project-Template. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope).

### 본문과 규칙

#### Purpose

Define this workspace's branch and mode bindings. The
[Repository Vocabulary](../../../.agents/knowledge/glossary.md) owns common
meaning; this document links that source without changing or copying it.

#### Scope

Applies to the maintained Project-Template repository and its
[identity manifest](../../../.project-template.json). Definitions identify
roles and bindings, not the progress of a branch or a Task. Common terms,
including Repository Template and Derived project, keep their meaning at the
common glossary. Another repository records its own local bindings at intake.

#### Local Extensions

| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |
| --- | --- | --- | --- | --- | --- | --- |
| LOCAL-TEMPLATE-DEV | Template dev | 템플릿 개발 브랜치 | Scope: this Project-Template repository. The branch named dev carries the maintained template source and engineering documents; topic work reaches it through the governed PR route. | The initialized publication branch; the current topic branch | [Git Workflow](../03.process/git-workflow.md) | None |
| LOCAL-TEMPLATE-MAIN | Template main | 초기화된 배포 브랜치 | Scope: this Project-Template repository. The branch named main carries the initialized distribution surface produced from the approved development source. A dev change does not by itself publish that surface. | The development branch; a generic main branch in another repository | [Git Workflow](../03.process/git-workflow.md) | None |
| LOCAL-TEMPLATE-MODE | Template workspace mode | 템플릿 작업환경 모드 | Scope: the local .project-template.json binding. workspace_mode=template identifies template maintenance; this repository currently declares that value. It does not activate an application stack. | A branch name; an adopted application stack | [Project Initialization Intake](../03.process/project-initialization-intake.md) | None |
| LOCAL-DERIVED-MODE | Derived workspace mode | 파생 작업환경 모드 | Scope: the local .project-template.json binding. workspace_mode=derived identifies a personalized project after bootstrap and intake. The common Derived project definition is LOCAL-DERIVED-PROJECT; it is not redefined here. | The current template-mode checkout; model/account availability | [Project Initialization Intake](../03.process/project-initialization-intake.md) | None |

#### Maintenance

Governance Architect owns these bindings. A local change follows its named
policy owner and the [Versioning policy](../03.process/versioning.md).
Local rows use None for Contract Version because they are not an independent
edition of a common definition. A common-definition change is made at the
Repository Vocabulary rather than being overridden here.

#### References

- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)
- [Git Workflow](../03.process/git-workflow.md)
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
