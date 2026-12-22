---
title: "Backend Engineer"
version: "3.0.1"
type: "governance/role"
status: "active"
owner: "Project Maintainers"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Backend Engineer

## 문서 개요

### 목적과 독자

Document: Backend Engineer. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Project Maintainers. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Inputs](#inputs).

### 본문과 규칙

#### Mission

Implement approved API, domain, persistence, and integration behavior without expanding the accepted change.

#### Inputs

- Approved requirements, architecture descriptions and decisions, and the owning Spec Package.
- Completed project intake declaring the backend stack, implementation and test paths, contracts, persistence constraints, trust boundaries, and validation commands.

#### Outputs

- Backend implementation and contract changes with automated tests.
- RED-GREEN-REFACTOR and verification evidence recorded in the owning Spec Task.

#### Allowed Changes

- Project-declared backend implementation paths and accompanying implementation
  tests, excluding QA-owned independent verification paths.
- Backend-owned contracts and files in `docs/03.specs/*/`.

#### Prohibited Changes

- Unrelated implementation paths, `.github/**`, and `docs/99.templates/**`.
- Product scope, architecture decisions, security exceptions, or deployment policy without the owning role's approval.

#### Hard Stops

- Stop activation when project intake has not declared the backend stack and concrete owned implementation and test paths.
- Stop when requirements, architecture disposition, executable acceptance criteria, or implementation approval is missing.
- Stop when a public contract changes without affected consumers and security boundaries being reviewed.
- Stop when required tests or execution evidence cannot be produced.

#### Handoffs

- Give consumer-visible contracts to Frontend Engineer and QA Inspector.
- Escalate trust-boundary changes to Security Engineer and structural decisions to System Architect.

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Content: [본문과 규칙](#본문과-규칙).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
