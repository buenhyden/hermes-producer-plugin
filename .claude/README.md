---
title: "Claude Runtime Surface"
version: "2.2.3"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin provider support", "layer": "provider"}
---
# Claude Runtime Surface

## 문서 개요

### 목적과 독자

문서: Claude Runtime Surface. 목적과 독자: [Audience](#audience).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin provider support. 책임 계층: `provider`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

이 디렉터리는 tracked 상태인 Claude-native settings, provider-local 세션 훅,
정규 Stage 00 역할별 하나의 얇은(thin) 어댑터, 공통 Skill별 하나의 생성된
entrypoint를 담고 있습니다.

###### Audience
Claude-native 동작을 변경하는 유지 관리자, 그리고 Claude 런타임 메타데이터에서
공통 authority로 가는 로컬 경로를 해석(resolve)하는 에이전트.

##### Inputs and Outputs

여기서 소유하는 것은 [role-projections.json](./role-projections.json),
`settings.json`, `hooks/**`, `agents/*.md`, 그리고
생성된 `skills/*/SKILL.md` entrypoint입니다. 루트 `CLAUDE.md`는 공통 진입점 `AGENTS.md`,
bootstrap과 승인 정책을 직접 import합니다. `AGENTS.md`에는 provider 전용 문법이 없습니다.
Claude는 폴더별 `AGENTS.md`를 자동으로 읽지 않으며, 루트 `AGENTS.md`의
규칙에 따라 작업 폴더에 가장 가까운 것을 읽습니다.
네이티브 원본은 모델·effort·도구·Skill 설정과 선택 제한을 소유합니다.
생성된 역할 메타데이터는 이름, 설명과 하나의 정규 역할 경로를 가지며 모든
역할에 `tools` allowlist를 유지합니다. 그 allowlist를 생략하면
해당 역할에 모든 subagent 도구가 부여되므로, 이는 수작업으로 제거되는 대신
projected(투영) 됩니다. Skill은 명시적인 사용자 invocation을 요구하고 공통
본문을 읽습니다. 어떠한 `allowed-tools` 권한 부여나 중복 절차도 도입되지 않습니다.

#### Contents

##### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [role-projections.json](./role-projections.json) | 모델·effort·권한·Skill 설정과 선택 제한의 단일 네이티브 원본 |
| [settings.json](./settings.json) | Claude-native 권한(파괴적 명령·secret 파일 거부, Git 전달 상시 위임과 그 제외 범위는 [Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md), 집행 한계는 [Provider Support](../.agents/governance/provider-support.md), bypass 모드 비활성화), lifecycle wiring, native auto memory 비활성화 |
| [hooks/](./hooks/) | 세션 시작과 Git 전달 가드. 별도 UserPromptSubmit intake와 기존 수집은 공용 scripts를 호출합니다. 사건과 관측 경계는 [Provider Support](../.agents/governance/provider-support.md)가 소유하며 폴더 router는 CLAUDE.md import로 전달합니다. |
| [agents/](./agents/) | 정규 역할별 하나의 네이티브 어댑터 |
| [skills/](./skills/) | 공통 Skill을 읽는 explicit-call entrypoint |

##### Classification

###### Authority Boundary

공급자 공통 에이전트 실행·강제 규약은 [.agents](../.agents/README.md)가, 사람과
에이전트가 함께 지키는 작업환경 정책은 [Workspace Policies](../docs/00.workspace/README.md)가
소유합니다. 검증된 지원 범위와
제약은 [Provider Support Matrix](../.agents/governance/provider-support.md)에
있습니다. 역할의 동작, 승인, 모델 정책, SDLC는 이 어댑터에서 비롯되지 않습니다.
provider가 생성한 컨텍스트는 일시적(transient)으로 남으며, 소유하는 Spec
Package가 현재 범위, 승인, 실패, 실행 증거를 보유합니다.
이 surface에 의해 활성화되는 provider 메모리와 MCP 서버는 없습니다. 역할 class별 모델과
effort는 [role-projections.json](./role-projections.json)에 `configured`로 설정되어 있으며,
계열 별칭(`fable`, `opus`, `sonnet`)이라 계정이 제공하는 최신 모델을 따릅니다.

#### Workflow

##### Create and Review

공통 역할·class·Skill 본문은 공통 소스를, Claude 모델·도구·Skill 메타데이터는
이 디렉터리의 native 원본을 변경합니다. 승인된 유지 관리 작업 중에만
`python3 scripts/harness/render-provider-projections.py --write`를 사용해
재생성합니다. `--check`는 쓰기 없이 tracked 어댑터 바이트를 비교합니다.
정규 파일명이 역할과 Skill 멤버십을 도출하며, 인벤토리를 별도로 복사하지
않습니다.

권고성(advisory) SessionStart 훅은 자신만의 저장소 루트를 사용하고, 파일명을
보고하지 않으며, 유효하지 않은 루트나 Git 조회 오류에 대해 exit 1을 반환합니다.
등록된 타임아웃은 15초로 유지됩니다. 훅 결과는 조치를 승인하지 않으며 Codex에
의해 결코 재생(replay)되지 않습니다. 직접적인 shell 테스트는 네이티브 이벤트
전달이나 신뢰(trust)를 증명하지 않습니다.
`UserPromptSubmit`에서는 기존의 조용한 수집과 별도로
`scripts/harness/native-request-brief.py hook --provider claude`를 호출합니다.
현재 요청 식별자와 digest만 private 파일에 두고
[공용 브리핑 절차](../.agents/prompts/agent-handoff.md#native-request-intake)를 전달합니다.
일반 CLI 응답 경로는 `--append-system-prompt`에 현재 공용 handoff 절차를
전달해 첫 변경 전 표시 의무를 적용할 수 있습니다. 공용 파일을 그대로 읽어
전달하며 별도 정책 사본이나 실행 wrapper를 만들지 않습니다.
확인된 최초 응답 경로에서는 공용 호출자가 실제로 확인한 현재 Task·범위·입력
사실과 출처를 함께 제공합니다. Claude는 그 사실을 인용한 이해 브리핑을 먼저
표시하고, 아직 직접 하지 않은 파일·진행 상태 검사를 예정으로 구분합니다.
이후 실제 입력을 확인하고 차이가 있으면 변경 전에 이해를 갱신합니다.
`claude --brief`와 `SendUserMessage` 경로는 설치 버전뿐 아니라 해당 계정의
사용 조건과 실제 활성 도구도 확인해야 합니다. 제한 실행에서 도구를 직접
열거하면 이 메시지 도구도 포함합니다(예: `Read,Write,SendUserMessage`).
파일 권한이나 MCP 범위를 넓히지 않습니다. 메시지 도구의 성공 결과와 실제
내용을 첫 변경보다 앞서 확인하며, 호출 인자나 수정 후 최종 응답만으로
표시 성공을 판정하지 않습니다. 일반 텍스트 경로는 따로 관측해야 합니다.
context·ready는 사용자 표시 증거가 아니며, 모델은 첫 변경 전에 실제 이해 응답을
보여 줍니다. 기존 Task·권한 검사는 유지하고 부분 모호성은 의존 범위만 보류합니다.
현재 설정 발견·신뢰·event·표시·첫 변경은 각각 관측합니다. CLI 성공을 Desktop·SSH·Cloud에
확대하지 않으며, 미지원·미관측 경로는 명시적 현재 요청 intake로 대체합니다.
[Postflight](../docs/00.workspace/04.quality/0004-postflight.md)에 따라 최종 입력과 영향을 받는
검증을 확인하며, 인계만으로 aggregate를 추가 실행하지 않습니다.

##### Change and Retirement

원본의 `configured` 상태는 유지보수용 선택입니다. 생성 release와 파생 intake는
class 모델·effort와 eligibility를 비우고 `intake`로 표시합니다. 역할 발견 경로와
기존 도구 allowlist는 유지하며, 실제 모델 상속·계정 접근은 별도 관측합니다.
목적지 선택은 [Model Policy](../.agents/governance/model-policy.md)를 따릅니다.

###### Restricted Native Review Invocation

현재 [환경 계약](../docs/00.workspace/05.environment/0001-environment-readiness.md#restricted-review-execution)과
설치된 CLI 도움말을 확인합니다. 지원되는 restricted 실행은 무관한 user/project/local
설정을 제외하고 native file-tool의 작업 디렉터리를 제한하지만 shell, MCP,
plugin이나 managed hook을 자동 격리하지 않습니다. 필요한 도구만 선택하고
명시적인 빈 strict MCP 설정을 사용하며 불필요한 hook은 지원 설정으로 끕니다.
더 강한 managed 정책은 유지하고 명시적인 agent payload에 hook/MCP를 추가하지 않습니다.

기존 생성 역할의 prompt, model, effort와 Read/Grep/Glob allowlist를 그대로
읽어 선택된 경로를 유지합니다. 실제 부모 permission mode를 기록하며 child의
권한 메타데이터만을 독립 경계로 간주하지 않습니다. 쓰기 거절 관측에는 명시적인
native deny 규칙 아래 소유한 dummy source만 대상으로 쓰기 도구를 노출할 수
있고 실제 검토자는 읽기 도구만 유지합니다. 모델의 거부 발언이나 출력 파일의
부재 대신 실제 거절된 도구 결과를 확인합니다. 선택한 도구·hook·외부 surface를
제한할 수 없으면 failed 또는 unobserved로 남깁니다. file-tool 규칙만으로
전체 프로세스의 OS 격리를 주장하지 않습니다.

기존 계정과 지원되는 유한한 print-mode turn/budget 제한을 사용하고 시간 초과나
취소 시 process group을 중단합니다. 금액은 관측된 값만 보고하며 절대적인 청구
보장으로 해석하지 않습니다. 권한 결과, 실제 child의 검토 범위·판정과 사용자
인수는 소유 Task에서 각각 구분합니다.

#### Related Documents

##### Upstream and Downstream

- 상위: 공통 [root router](../AGENTS.md)를 가져오는 [Claude root adapter](../CLAUDE.md)
- 하위: `CLAUDE.md`와 이 폴더의 설정을 읽는 Claude Code 런타임, 그리고 `scripts/validation/runtime.py contracts`가 검사하는 projection

##### Policy and Templates

- [Provider Support Matrix](../.agents/governance/provider-support.md)
- [Harness Governance](../.agents/governance/harness-library.md)
- [Role Routing](../.agents/governance/role-routing.md)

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
