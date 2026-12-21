---
title: "GitHub Repository Surface"
version: "1.3.1"
type: "common/readme"
status: "active"
owner: "Infra DevOps"
updated: "2026-12-19"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# GitHub Repository Surface

## 문서 개요

### 목적과 독자

문서: GitHub Repository Surface. 목적과 독자: [Audience](#audience).

### 책임과 적용 범위

소유자: Infra DevOps. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

이 디렉터리는 최소 구성의 언어 중립 governance template을 위한 GitHub 전용
metadata를 보관합니다. 기본 application stack을 전제하지 않고 저장소
governance를 설명하고 검증합니다.

루트에 README가 없으면 GitHub가 `.github/`에서 저장소 README를 찾기 때문에 이
파일의 이름은 `README.md`가 아니라 `repository-surface.md`입니다. 이곳에 README
이름의 파일을 하나 더 두면 그 역할을 두고 루트 index와 경쟁하게 됩니다.

###### Audience
workflow, check, GitHub metadata를 변경하는 infra 담당자와, 이 저장소가 선언한
GitHub 동작을 evidence로 인용하기 전에 확인해야 하는 agent를 대상으로 합니다.


##### Inputs and Outputs

이곳이 소유하는 대상은 workflow, check helper, workflow helper script, issue 및
pull request form, `CODEOWNERS`, security policy, workflow scanner 설정입니다.

AI instruction layer는 이곳이 소유하지 않습니다. 공통 authority는 `.agents/`에
있고, Claude와 Codex는 각자의 디렉터리에 provider-native adapter를 둡니다.

#### Contents

##### Current Items

`workflows/`는 실행 topology를, `checks/`와 `scripts/`는 native helper를,
issue 및 PR form은 협업 입력을 제공합니다. 아래 Documents 표는 직접 구성 요소로
안내하고 Workflow Inventory는 실제 workflow consumer와 연결됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| `workflows/` | CI/CD·보안·릴리스 노트·진단·저장소 자동화 job |
| `checks/` | coverage 준비와 활성 스택의 프로젝트 선언 기준을 검사하는 quality-check helper |
| `scripts/` | 생성 내용을 YAML 밖에 두기 위한 workflow helper |
| `ISSUE_TEMPLATE/` | 구조화된 bug 및 feature request form |
| [PULL_REQUEST_TEMPLATE.md](./PULL_REQUEST_TEMPLATE.md) | PR 추적성, validation evidence, risk checklist |
| [CODEOWNERS](./CODEOWNERS) | `@buenhyden`을 소유자로 지정하며 서버 측 리뷰 강제 여부는 별도 확인이 필요합니다 |
| [SECURITY.md](./SECURITY.md) | 취약점 보고 정책 |
| `dependabot.yml` | dependency update 일정과 그룹 구성 |
| `labeler.yml` | labeler workflow가 읽는 path-to-label map |
| [zizmor.yml](./zizmor.yml) | workflow scanner 설정 |
| [actionlint.yaml](./actionlint.yaml) | Actionlint 기본 설정; 표준 GitHub-hosted 러너에는 사용자 정의 라벨이 필요하지 않음 |

##### Classification


하위 구분: `workflows/`는 실행 topology, `checks/`와 `scripts/`는 native helper,
issue·PR form은 협업 입력, `CODEOWNERS`·`SECURITY.md`·scanner 설정은 저장소
정책 파일입니다. 정본은 이 파일들 자체이며, 이 문서와 Workflow Inventory는 그 위치를
안내하는 비권위 기록입니다. 디렉터리 항목은 생성된 site index가 아니라 원본 저장소
위치를 가리킵니다.

#### Workflow

##### Create and Review


변경 범위를 담당 Task에 연결하고 `python3 scripts/validation/delivery.py workflows`,
`python3 scripts/validation/delivery.py metadata`, `bash scripts/ws.sh validate`로
검증합니다. 실제 hosted 결과와 활성화 여부는 담당 Task의 관측 증거로 확인합니다.

###### Authority Boundary
[GitHub Repository Governance](../docs/00.workspace/03.process/0004-github-repository-governance.md)는
branch protection, code owner, Actions 보안, token, secret 및 code scanning,
required check, AI instruction layer에 대한 Stage 00 authority입니다. 이 surface는
그 authority를 반영합니다.

이 안내서는 native file과 그 소비자를 설명할 뿐, 별도의 병렬 규칙 집합을 소유하지
않습니다. [CI/CD Workflow](../docs/00.workspace/03.process/0001-ci-cd-workflow.md)는 실행과
release 경계를,
[Environment Readiness](../docs/00.workspace/05.environment/0001-environment-readiness.md)는
전제 조건 분류를,
[Quality Standards](../docs/00.workspace/04.quality/0005-quality-standards.md)는
evidence와 조건부 application coverage를 소유합니다. validation profile은
명시적 pre-commit workflow와 별개로 각자의 전제 조건을 선택합니다.

###### Workflow Inventory

| Workflow | Classification | Purpose |
| :--- | :--- | :--- |
| `ci-global.yml` | CI/CD workflow | `main` 대상 PR에서 `pr-scope` 3단계 분류(`docs_only` / `producer_required` / `portability_required`, 루트 거버넌스 문서·워크스페이스 설정 정확 매핑) 및 PR 리뷰 트리아지 요약(문서·잠금 제외 코드 LOC 기준 `XS/S/M/L`, 추정 Review Risk, `producer/`·`source-lock.json` 잠금 경보) 후 `pre-commit`(canonical `changed --stage pr` + `ruff check`/format), 조건부 `windows-producer`(`scripts/qa/run-producer-tests.py` 단일 패스 커버리지 `>=75%` + 특권 SACL + `test_reuse_licensing` + 네이티브 번들 회귀), 조건부 `windows-portability`(관리형 도구셋 + Windows 이식성 및 `test_native_push_guard` 포함 파생 배송 계약 테스트)를 병렬 실행하고 `ci-result`로 fail-closed 집계합니다. |
| `ci-security.yml` | Security workflow | `main` 대상 PR에서 독립 Gitleaks secret scan을 실행하고 redacted SARIF를 하루 동안 보존합니다. schedule/manual에서는 trusted `main`의 전체 `validate-security.sh`(Bandit SAST·시크릿 스캔에 `producer/`·루트 `.py`·`scripts/` 포함)와 CodeQL `actions, python` 분석을 실행합니다. |
| `pr-lint.yml` | CI/CD workflow | `main` 대상 PR에서 base revision의 `.cz.toml` commit schema로 Pull Request 제목 형식을 검증합니다. |
| `release.yml` | Release automation | 신뢰된 `main`의 고정 SHA와 명시적 SemVer로 `prepare`(`PyYAML==6.0.1` 포함 훅 검증 후 changelog PR 준비) 또는 `publish`(파생 저장소 `hermes-producer-plugin-<version>.tar.gz`·`SHA256SUMS` 생성 및 파생 거버넌스·라이선스 검증 후 버전 release 게시)를 수행합니다. 기존 tag와 공개 asset은 바꾸지 않습니다. |
| `ai-remediation.yml` | Diagnostics | 모든 head branch에서 실패한 지정 workflow run의 허용 목록 metadata를 격리 runner에서 보존합니다. 실패한 head의 내용을 checkout하거나 실행하지 않으며, 그 artifact를 내려받거나 수정 사항을 push하지 않습니다. |
| `labeler.yml` | Repository automation | `producer`, `tests`, `runbook`, `security-lock`, `governance`, `cicd`, `scripts`, `documentation`, `template` 경로 규칙으로 PR에 label을 자동 부착합니다. PR head를 checkout하거나 실행하지 않으며, fork PR의 읽기 전용 token으로는 label 쓰기가 실패할 수 있습니다. |
| `stale.yml` | Repository automation | 30일 동안 활동이 없는 issue와 PR에 `status: stale` 라벨만 붙입니다. 자동으로 닫지 않으며 상태 판단은 담당자와 소유 Task가 합니다. QA나 merge 요건이 아닙니다. |

###### Evidence Boundary
- inventory와 governance 문서는 의도한 GitHub 동작을 설명할 뿐이며, required check, branch protection, CODEOWNERS review 강제, environment, code scanning, secret scanning이 활성화되어 있음을 증명하지 않습니다.
- `bash scripts/ws.sh validate`, workflow validator, metadata validator, security validation, harness replay의 로컬 명령 출력은 해당 checkout에서 저장소 로컬 명령이 어떻게 동작했는지만 증명합니다.
- hosted workflow evidence에는 GitHub Actions run/check 식별 정보가 있어야 합니다. server-side 강제를 주장하려면 저장소 설정 또는 API evidence가 있어야 합니다.
- derived project의 엄격한 검사는 placeholder가 교체되고 `DERIVED_PROJECT_REQUIRED=true`나 활성 stack manifest 같은 활성화 설정이 갖춰진 뒤에만 시작됩니다.
- 활성 stack의 coverage 기준은 프로젝트가 위험·baseline·측정 환경에 맞게 `COVERAGE_THRESHOLD`로 선언합니다. workflow의 `vars.COVERAGE_THRESHOLD` 참조는 구성 경로일 뿐 GitHub 변수 설정이나 hosted 실행의 증거가 아닙니다.
- coverage 자동 탐색은 예제·템플릿·빌드 출력 경로를 제외합니다. 그 위치의 보고서를 의도적으로 사용할 때는 `COVERAGE_FILE`을 명시하며, producer가 이번 실행에서 생성한 보고서여야 합니다.
- PR의 Windows 호환성 및 Producer 회귀 검사는 GitHub-hosted `windows-2022`에서 실행하고, 나머지 job은 `ubuntu-24.04`를 사용합니다. Producer 검사는 공개 원본의 고정 커밋에서 공유 입력을 가져와 해시를 확인합니다. PR 실행에는 운영망 접근, 운영 호스트 소켓, 영구 자격 증명 또는 신뢰 작업 공간을 연결하지 않습니다.
- 릴리스·예약·수동 작업은 같은 이미지 라벨을 사용하지만, 기존 이벤트·참조·권한 제한은 별도로 유지합니다. 라벨은 실제 실행 증거가 아닙니다. 적용 후 해당 PR과 정확한 후보 SHA의 실행 결과 및 required-check 설정을 소유 Spec Task에 기록합니다.
- `hermes-producer-plugin`은 `main`-only GitHub Flow 파생 저장소이며, 상위 템플릿 전용 스켈레톤 PR 워크플로우(`release-template-pr.yml`)는 제거되었습니다. `release.yml`의 publication `lint-format`이 병합된 정확한 `main` candidate를 최종 검증합니다.

###### GitHub Governance Change Boundary
- workflow와 GitHub metadata 변경은 governed intake, 활성 stack manifest, template-extension task가 구체적인 stack을 선언하지 않는 한 stack 중립을 유지해야 합니다.
- 로컬 workflow validation은 저장소 파일의 동작만 증명하며, GitHub server-side branch protection, required check, environment protection, CODEOWNERS review 강제를 증명하지 않습니다.
- 승인으로 `.github/**` 편집을 허가할 수 있지만, 각 변경에는 여전히 소유 Spec Task evidence, 명시적인 risk note, 그리고 `delivery.py workflows`, `delivery.py metadata`, `bash scripts/ws.sh validate`를 통한 대응 검증이 필요합니다.
- 외부 skill의 CI/CD, Docker, deployment, secret 패턴은 adapter 입력입니다. 별도의 governed activation record 없이 clone 시점 secret, 기본 deployment 대상, stack 전용 job을 base template에 추가해서는 안 됩니다.

###### Working Agreement
서술형 inventory를 실제 workflow 파일과 일치하게 유지합니다.
`scripts/validation/repo_metadata.py`는 행 coverage와 classification을 검사하고,
workflow topology와 실행은 YAML과 해당 script가 계속 소유합니다.
handoff 전에 `python3 scripts/validation/delivery.py workflows`,
`python3 scripts/validation/delivery.py metadata`,
`bash scripts/ws.sh validate`로 검증합니다.

##### Change and Retirement

이 안내서는 상태 전이나 승격 절차를 따로 두지 않습니다. workflow나 GitHub metadata 변경은 위 Working Agreement의 검증을 거쳐 담당 Task의 관측 증거로 닫히며, 더 이상 소비자가 없는 항목은 Workflow Inventory와 Documents 표에서 함께 제거합니다.

#### Related Documents

##### Upstream and Downstream

이 surface의 변경은 담당 Task가 소유하며, 실제 hosted 동작과 운영 의무는 각 프로젝트의 [Operations](../docs/05.operations/README.md)에서 정하고 관측으로 확인합니다.

##### Policy and Templates

- CI/CD 및 infrastructure 소유권: [`.agents/roles/infra-devops.md`](../.agents/roles/infra-devops.md)
- 승인 경계: [`docs/00.workspace/04.quality/0001-approval-boundaries.md`](../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- Git workflow 및 PR 정책: [`docs/00.workspace/03.process/0003-git-workflow.md`](../docs/00.workspace/03.process/0003-git-workflow.md)
- GitHub 저장소 governance: [`docs/00.workspace/03.process/0004-github-repository-governance.md`](../docs/00.workspace/03.process/0004-github-repository-governance.md)

## 적용과 확인

### 적용 방법

적용 방법: [Workflow](#workflow).

### 확인 기준

내용: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

관련 문서: [Related Documents](#related-documents).

### 외부 근거

내용: [본문과 규칙](#본문과-규칙).
