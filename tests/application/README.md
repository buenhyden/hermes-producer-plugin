---
title: "Application Test Surface"
version: "1.2.0"
type: "common/readme"
status: "active"
owner: "QA Inspector"
updated: "2026-12-23"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Application Test Surface

## 내용 계약

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

이 디렉터리는 이 저장소의 제품인 Windows Native Producer와 Linux Attester의 테스트를
보관합니다. 저장소 계약 테스트와 섞이지 않도록 애플리케이션 경계를 명시합니다.

###### Audience
애플리케이션 동작을 추가하는 파생 프로젝트 관리자, 그리고 어떤 테스트가 재사용 가능한
템플릿을 검증하는지 파생 애플리케이션을 검증하는지 판단하는 에이전트.

##### Inputs and Outputs

단위(unit), 통합(integration), 컴포넌트(component), 엔드투엔드(end-to-end) 등 스택별
테스트는 프로젝트 인테이크(intake)가 런타임과 테스트 프레임워크를 선택한 뒤 여기에
속합니다.

저장소가 소유하는 템플릿 계약 테스트는 형제 트리인 `tests/template_contract/`에
속합니다. 프로덕션 코드는 두 테스트 트리 중 어느 쪽도 임포트해서는 안 되며, 템플릿 계약
테스트는 애플리케이션 테스트를 임포트해서는 안 됩니다.

#### Contents

##### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [Producer test stack](producer/test-stack.toml) | Windows Native Producer 애플리케이션 시험의 런타임·프레임워크 선언 |
| [attester](attester/) | Linux에서 도는 Attester·Publisher·플러그인 시험, 계약 자료, 후보 검증 스크립트, 설치 확인 스크립트 |

##### Classification

이 트리는 파생 애플리케이션 스택의 테스트만 소유하며, 저장소 계약 테스트는 `tests/template_contract/`가 정본입니다.

#### Workflow

##### Create and Review

이 테스트들을 실행 가능하게 만드는 스택 매니페스트와 프로젝트 인테이크가 갖추어진
뒤에만 여기에 테스트를 추가합니다. 저장소 계약 테스트는 `tests/template_contract/`
아래에 유지하고, 인계(handoff) 전에 `bash scripts/ws.sh validate`를 실행합니다.

Producer 제품 시험은 통합 러너(`scripts/qa/run-producer-tests.py --tier bundle`) 또는 직접 [Windows 시험 실행기](producer/run_windows_bundle_tests.py)로 실행합니다.
`--scratch`에는 저장소 밖의 격리 디렉터리를 지정합니다. `--git-usr-bin`에는 OpenSSL을 제공하는 Git의 도구 디렉터리를
지정합니다. 실행 결과는 Windows Native에서 확인하고, Linux 건너뜀이나 루프백 시험을
실제 제출·발송 증거로 사용하지 않습니다. 참고로 `run_windows_bundle_tests.py`는 건너뛴 테스트(`skipped`)가
1건이라도 있으면 실패 처리하므로, 로컬 Windows 호스트에서 실행할 때는 symlink·junction 생성 권한(개발자 모드 또는 관리자 권한)이 필요합니다.

Linux 시험은 `producer/attester/requirements.lock`과 `jsonschema==4.10.3`을 설치한 환경에서
`python scripts/qa/run-producer-tests.py --tier attester`로 실행합니다. 실제 대기 시간을 재는 시험이 있어 몇 분 걸립니다. 아래의 Gateway 시험과 promtool 이미지가 필요한 시험 말고 건너뛴 시험이 있으면 실패합니다.
`test_attester_cursor.py`의 Gateway 시험은 `HYHOME_BLOGDATA_ROOT`가 blog-data checkout을 가리킬 때만 돌고,
`attester/install-check.sh`는 Docker와 PyPI가 필요해 CI에서 돌지 않습니다. `attester/check-hermes-candidate.py`는
`producer/publisher/candidates.py`가 해시를 고정하므로 한 바이트도 바꾸지 않습니다.

###### Authority Boundary

[Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md)가
필요한 테스트 유형, 커버리지 기대치, 통과 의미론을 소유합니다.
[Project Initialization Intake](../../docs/00.workspace/03.process/0005-project-initialization-intake.md)가
파생 스택이 언제 이 요건들을 활성화하는지를 소유합니다. 이 색인은 프레임워크를
선택하지도, 애플리케이션 동작을 선언하지도 않습니다.

##### Change and Retirement

현재 `tests/application/producer/`에는 123개 네이티브 Windows 번들 회귀 테스트가 활성 운영 중이며, 루트 8개 Producer 단위·NTFS·SACL·라이선스 테스트와 함께 `scripts/qa/run-producer-tests.py` 및 `ci-global.yml`(`windows-producer`)에서 관리됩니다. `tests/application/attester/`의 시험은 `linux-attester` 작업이 돌립니다. 테스트 추가·분리·은퇴는 해당 Spec Package의 검증 기준을 따릅니다.

#### Related Documents

##### Upstream and Downstream

상위 색인은 [Project Test Surface](../README.md)입니다.

##### Policy and Templates

- [Project Test Surface](../README.md)
- [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md)
- [Project Initialization Intake](../../docs/00.workspace/03.process/0005-project-initialization-intake.md)
- [Scripts and Utilities](../../scripts/README.md)
