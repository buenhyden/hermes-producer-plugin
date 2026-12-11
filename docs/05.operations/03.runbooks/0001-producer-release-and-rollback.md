---
title: "Research Producer release and rollback"
version: "0.2.1"
type: "operation/runbook"
status: "draft"
owner: "Ops Manager"
updated: "2026-12-11"
layer: "operations"
artifact_id: "RUN-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer release and rollback

## 문서 개요

### 목적과 독자

Research Producer release and rollback 문서입니다. 유지관리자와 검토자가 로컬 후보의 사실과 운영 승인 조건을 구분할 수 있도록 합니다.

### 책임과 적용 범위

검토 소유 역할: Ops Manager. 범위: hermes-producer-plugin 로컬 이관 후보. 운영 상태나 권한을 부여하지 않습니다.

## 내용 계약

### 입력과 전제

고정 Rev 16과 기존 증거를 사용합니다. 하단의 관련 문서와 실제 작업 기록을 함께 확인합니다.

### 본문과 규칙

#### Trigger and Scope

##### Trigger

정확한 후보 릴리스, 해당 릴리스의 A/B 인수 증거, 품질 검토, 승인된 시간·복귀 핀이 모두 확인된 경우만 실행합니다. 1인 프로젝트의 검토는 적용되는 소유자 검토 절차를 따릅니다.

##### Targets

정확한 Windows Producer 설치 대상과 A의 배포/소스 소비자만입니다. A Attester/공유, B Receiver/Vault, Cron, n8n 및 운영자 Telegram은 이 작업에서 변경하지 않습니다.

#### Preflight

##### Authority

A의 `SPEC-0276-TSK-0053` C가 전환 계약입니다. A `RUN-0053`은 n8n 참조이며 Producer 설치 명령을 소유하지 않습니다.

TSK-0053의 plugin과 publisher import 관계 설명은 현재 소스와 다릅니다.
실제 관계와 Docker 측 정정 의뢰 범위는 [공유 입력 결정](../../02.architecture/02.decisions/0030-pinned-shared-inputs.md)을 따릅니다.

##### Environment

실행 전 Windows Native 계정·유휴 상태, 읽을 수 있는 이전 릴리스 및 D: 외 검증 백업을 확인합니다. 시스템의 현재 실측값을 이 문서에서 가정하지 않습니다.

실제 Hermes 프로세스의 `HERMES_HOME`을 확인하고 플러그인 위치를 그
설치판의 설정과 대조합니다. `research-host`를 임의로 덧붙이지 않습니다.
공식 [Windows 설치 안내](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/windows-native.md)는
기본 사용자 데이터 경로를 설명하며, [플러그인 안내](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/plugins.md)는
사용자 플러그인 디렉터리와 활성화 설정을 설명합니다. 실제 설치판과 프로세스에
적용된 설정은 이 기본값과 별도로 확인합니다.
실행 계정의 DPAPI CurrentUser 자격은 다른 계정으로 단순 복사하거나
LocalMachine 범위로 변경하지 않습니다. 계정, ACL, CA/DNS 및 단일 작성자
상태는 설치 대상에서 확인하며 이 저장소의 도구 설치 성공으로 대체하지 않습니다.

#### Procedure

##### Steps

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 정확 ZIP·manifest·19개 해시, 소유자와 복귀 핀 확인 | 승인된 변경 기준 고정 | 중단 |
| 2 | 단일 작성자와 유휴 확인 후 검증 백업 | 원본·권한·복원 증거 마련 | 중단 |
| 3 | 승인된 대상에만 설치하고 파일 대조 | 디스크 상태만 검증 | 조건부 복귀 판정 |
| 4 | 다음 승인된 로드와 자연 실행 관측 | 설치와 실로드 별개 검증 | NO-GO 유지 |
| 5 | A/B와 증거 인수 및 정본 전환 기록 | 정본 한 곳과 승인 기록 | A 유지 |

승인된 유지보수 시간에는 Hermes와 관련 작성자를 먼저 중지합니다. 같은
Windows 계정으로 제품을 실행할 수 있는지, 유지보수 프로세스에 감사·백업·복원
권한이 할당되어 있는지, 별도 백업 루트에 접근할 수 있는지 확인합니다.
권한이 없으면 준비를 중단합니다.

1. `install_producer_windows.py prepare`에 `--home`, 이미 존재하는 별도 NTFS
   `--backup-root`, 검토된 `--original-layout`, 승인된 `--bundle`, 같은 `--lock`과
   `--maintenance-confirmed`를 전달합니다. 목록은 예를 들어
   `{"":["plugin.yaml"],"__pycache__":["module.pyc"]}`처럼 상대 디렉터리별 파일
   배열을 담는 JSON입니다. 반드시 실제 원본 트리와 정확히 일치해야 합니다.
2. 출력된 저널 디렉터리, 식별자, SHA-256 확인값을 저널과 독립된 장소에
   보관합니다. `verify`에 `--journal-dir`, `--journal-identity`,
   `--confirmation`, `--lock`을 전달해 원본 상태를 확인합니다.
3. 같은 인자와 `--maintenance-confirmed`를 사용해 `install`을 실행합니다.
   `verify`로 `candidate_installed`를 확인합니다. 재가동 전 실제 Hermes
   Python 실행이 설치 트리에 `__pycache__`를 쓰지 않도록 확인합니다.
   Python 실행 인자에 `-B`를 적용하거나, 환경 변수를 읽는 실행 방식에서는
   `PYTHONDONTWRITEBYTECODE=1`을 적용합니다. 격리 모드 `-I`에서는 `-B`를
   사용합니다. [Python 3.12 명령행 및 환경 변수](https://docs.python.org/3.12/using/cmdline.html#envvar-PYTHONDONTWRITEBYTECODE)
4. 복귀가 필요하면 `candidate_installed`에서 `rollback`을, 중단 뒤
   `restore_original`에서 `recover`를 실행합니다. 두 명령 모두 유지보수
   확인이 필요합니다. 그 밖의 불일치나 정전으로 확인할 수 없는 상태에서는
   저널과 백업을 보존하고 운영자가 수동으로 확인합니다.

권한 있는 SACL 복원 시험과 릴리스별 운영 권한을 확인한 뒤 전환을 승인합니다.
현재 구현은 트리 검사 후 파일 핸들을 닫고 디렉터리를 이동하므로 그 사이
새로 열린 작성자를 OS 차원에서 차단하지 않습니다. 운영자가 Hermes와 다른
작성자를 중지하는 협조적 유지보수 조건이 필수입니다. 이미 열린 쓰기 핸들은
검사에서 거부하며 불일치나 중단 시 남은 트리와 저널을 보존합니다.
구현 후보는 기존 lock을 읽어 19개
파일과 별도 프롬프트를 검증하고, 대상과 독립된 백업에 이전 파일·상태·권한을
보존해야 합니다. 스테이징과 교체, 실패 중 복구, 이미 변경된 대상의 충돌
처리, 복구 후 해시와 권한 확인을 격리된 Windows NTFS에서 검증해야 합니다.
백업 디렉터리의 이름 변경과 새 디렉터리의 배치는 서로 다른 단계이므로,
두 단계 사이의 중단도 저널로 복구해야 합니다. Windows의
[핸들 기반 이름 변경](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info)은
대상 이름과 부모 핸들을 지정할 수 있으며, 실제 필요한 삭제·생성 권한은
[파일 이름 변경 권한](https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information)을
따로 확인해야 합니다. 동일 볼륨 여부와 열린 핸들의 공유 조건을 검증하지
않은 경로 기반 교체만으로 안전한 전환이라고 판정하지 않습니다.
현재 Windows의 격리 NTFS 실험에서는 비어 있지 않은 `RootDirectory`와 상대
이름을 전달한 호출이 오류 87로 실패했습니다. 부모를 고정하고 `RootDirectory`를
비운 채 전체 대상 경로를 전달한 대조 호출은 성공했습니다. 이는 한 환경의
관측이며 실패 원인이나 전체 복구 안전성을 입증하지 않습니다.
부모 디렉터리 핀만으로 새 하위 파일 생성이 막히지 않는 것도 격리 시험에서
확인했습니다. Windows의 [디렉터리 oplock](https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_request_oplock)은
내용 변경에 대해 사전 차단이 아닌 알림이므로 유휴 상태의 단독 근거로 쓰지 않습니다.
진행 중인 제출의 식별자와 본문 digest는 보존하고 설치·복구를 이유로 재전송하지
않습니다. 실행 프로세스가 새 버전을 읽었는지는 파일 교체와 별도로 확인합니다.

##### Stop Conditions

권리·릴리스/복귀 SHA·역할·운영 승인·유휴 상태·결과가 하나라도 불명확하거나 다른 쓰기 또는 실패가 있으면 중단합니다.

#### Verification

##### Expected Results

정확한 19개 해시, 다음 승인된 실행의 버전과 ingest 전용 범위, 동일 보고서의 A/B 인수와 복귀 기준을 분리해 확인합니다.

##### Unverified Conditions

과거 비교의 공식 ZIP SHA-256은 `671a59205baa5ca6ff6ae2e9dd5b0281c1dc18b0207d7f004ad0e97dbad06037`, manifest SHA-256은 `1621c16cb1405a22f5c039a48bdf62ed17e6480b111d3de6ff069ed517cb308d`입니다. 현재 검토 후보에는 별도로 고정한 `tools.py` 수정과 공유 `winfs.py` 패치가 있으므로 공식 0.4.8과 멤버 바이트가 동일하다고 볼 수 없습니다. 원본·수정·조립 해시는 `source-lock.json`을 따릅니다. 복귀 비교용 0.4.7 커밋 `560b612402043b9213e710c86ee666d114603fbd`와 실제 사용 가능한 아티팩트는 별개입니다. 소유자는 `source-lock.json`의 공유 파일 8개에 대한 수정·재배포 허락과 MIT 라이선스, 운영 인수 완료를 확인했습니다. 이 확인은 원본의 저작권 고지 내용이나 실제 설치·로드·RTO·A/B ACK의 관측을 대신하지 않습니다.

#### Escalation

##### Next Owner

실행 책임은 지정 운영 소유자에게 있습니다. 취약점은 GitHub Security Advisories의 비공개 신고 양식으로 접수하며 이메일·공개 Issue를 쓰지 않습니다.

##### Recovery or Forward Repair

현재 관리자의 복귀 승인과 대상·스냅샷 일치를 재확인하고 검증된 이전 버전으로 복원합니다. 다른 사용자의 변경은 덮어쓰지 않고 실제 보고서를 재전송하지 않습니다.

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption contract](../../03.specs/0043-producer-local-adoption/spec.md) | 복귀·검증 범위를 정의한 변경 계약 |

## 적용과 확인

### 적용 방법

이 초안은 내부 검토용입니다. 실제 파일 반입, 게시, 정본 변경 또는 운영 실행 전에는 독립 확인과 각 소유자의 승인이 필요합니다.

### 확인 기준

정확한 대상과 권리, 가용한 현재 증거를 대조합니다. 미실행 및 부분시험은 전체 통과가 아닙니다.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Producer 로컬 반입 검증 Task](../../03.specs/0043-producer-local-adoption/01.tasks/tsk-0001-qualify-local-import.md) | 제품 경계와 근거를 함께 검토 |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub 비공개 신고 안내](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
