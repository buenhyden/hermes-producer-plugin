---
title: "Codex Runtime Surface"
version: "3.2.3"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin provider support", "layer": "provider"}
---
# Codex Runtime Surface

## 문서 개요

### 목적과 독자

문서: Codex Runtime Surface. 목적과 독자: [Audience](#audience).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin provider support. 책임 계층: `provider`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

이 디렉터리는 Codex 안내와 정규 Stage 00 역할별 네이티브 어댑터를 담고 있습니다.

###### Audience
Codex-native 동작을 변경하는 유지 관리자, 그리고 Codex 런타임 메타데이터에서
공통 authority로 가는 로컬 경로를 해석(resolve)하는 에이전트.

##### Inputs and Outputs

여기서 관리하는 파일은 이 안내 문서, 네이티브 원본
[role-projections.json](./role-projections.json), 생성된 `agents/*.toml`,
native 기억만 끄는 [config.toml](./config.toml), 폴더 router·세션 수집·요청 intake hook을 두는 [hooks.json](./hooks.json)입니다. 채택 범위와
네이티브 역할의 모델·권한 경계는
[Provider Support Matrix](../.agents/governance/provider-support.md)가 소유합니다.
루트 `AGENTS.md`에서 공통 거버넌스로 진입하고, 저장소 루트에서 작업 디렉터리까지
경로에 있는 `AGENTS.md`만 네이티브 계층으로 로드합니다. 그 아래 폴더의 라우트는
아래 Create and Review에 적은 hook이 전달하며, 공통 Skill과 생성 메타데이터는
[Skill catalog](../.agents/skills/README.md)에서 찾습니다. Codex Skill 탐색은
`.agents/skills/`를 사용하며 명시적 invocation을 요구합니다.

정규 역할 위임은 `spawn_agent`에 `agent_type="<role id>"`와
`fork_turns="none"`을 지정하고, handoff 필드
(`.agents/prompts/`)를 메시지에 담습니다. 전체 기록 fork(`fork_turns` 생략
또는 `"all"`)는 부모의 agent type·모델·reasoning effort를 상속하므로
`agents/`의 역할 어댑터가 적용되지 않습니다.

#### Contents

##### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [role-projections.json](./role-projections.json) | 모델·effort·권한·Skill 설정과 선택 제한의 단일 네이티브 원본 |
| [agents/](./agents/) | 정규 역할별 하나의 네이티브 어댑터 |
| [config.toml](./config.toml) | `[memories]` 생성·사용을 끄는 프로젝트 설정. 다른 key는 검증에서 거부 |
| [hooks.json](./hooks.json) | 폴더 router, 세션 수집, 분석 notice와 별도 UserPromptSubmit 요청 intake. 사건과 관측 경계는 [Provider Support](../.agents/governance/provider-support.md)가 소유하며 다른 hook은 검증에서 거부 |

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
정확한 모델 ID라 새 모델이 나오면 승인된 변경으로 갱신합니다.

#### Workflow

##### Create and Review

공통 역할·class·Skill 본문은 공통 소스를, Codex 모델·권한·Skill 메타데이터는
이 디렉터리의 native 원본을 변경합니다. 승인된
`python3 scripts/harness/render-provider-projections.py --write`는 네이티브
프로젝션을 재생성합니다. `--check`는 쓰기 없이 드리프트를 검증합니다. 멤버십은
공통 파일에서 오며, 중복된 카운트나 인벤토리에서 오지 않습니다.

Codex는 작업 디렉터리 아래의 폴더 `AGENTS.md`를 스스로 읽지 않으므로, 이
저장소는 `hooks.json`에 폴더 router용 advisory `PreToolUse`·`PostCompact` hook을 채택합니다(채택한 hook 사건의 전체 목록은 [Provider Support](../.agents/governance/provider-support.md)가 소유합니다). 이 hook은
공용 `scripts/harness/folder-router-context.py`를 호출해 `apply_patch`나 shell
명령이 건드리는 경로의 가장 가까운 폴더 `AGENTS.md`의 같은 내용을 세션에서 반복 전달하지 않습니다. 내용이 바뀌면 다시 전달하며,
압축 뒤에는 `PostCompact` hook이 기록을 지워 다시 전달되게 합니다.
세션 수집 hook은 `scripts/harness/session-capture.py hook --provider codex`를
호출해 hook 입력의 `prompt`·`last_assistant_message`만 정제해 기록하고, stdout 없이
항상 0으로 끝나므로 세션을 막지 않습니다. transcript 내용은 읽지 않습니다.
신뢰된 프로젝트에서 운영자가 `/hooks`로 hook을 신뢰한 뒤에만 실행됩니다.
`UserPromptSubmit`의 별도 intake는 `scripts/harness/native-request-brief.py hook --provider codex`를
호출해 현재 요청의 원문 없이 식별자·digest를 private 파일로 전달합니다.
반환 context는 [공용 브리핑 절차](../.agents/prompts/agent-handoff.md#native-request-intake)의
입구이며 사용자에게 표시했다는 증거가 아닙니다. 첫 변경 전에 실제 이해 응답을
보여 주고 기존 Task 검증기를 사용합니다. 정의 변경 뒤에는 정상 `/hooks` 검토·신뢰
절차를 거치며 trust 우회 옵션을 사용하지 않습니다. 미지원·미관측 실행면은 기존
명시적 intake를 사용하며 CLI 관측을 Desktop·SSH·Cloud 성공으로 확대하지 않습니다.
`SessionStart`의 두 번째 hook은 `scripts/harness/session-analysis.py notice`를 호출해
예약 분석이 실패·정체·지연됐을 때만 한 줄을 출력합니다(Requirements item 12).
Claude 훅은 여기서 결코 재생(replay)되지 않습니다. 가장 가까운 파일의
지시문 discovery, 프로젝트 신뢰(trust), 계정 모델 액세스, 네이티브
invocation, 권한 시행은 정적 파싱과는 다른 런타임 증거를 필요로 합니다.
[Postflight](../docs/00.workspace/04.quality/0004-postflight.md)에 따라 영향을 받는 검증과
실제 최종 입력을 확인합니다. 인계만으로 aggregate를 추가 실행하지 않습니다.

##### Change and Retirement

원본의 `configured` 상태는 유지보수용 선택입니다. 생성 release와 파생 intake는
class 모델·effort와 eligibility를 비우고 `intake`로 표시합니다. 역할은 부모
세션의 샌드박스와 승인 설정을 상속합니다. 파일 쓰기 차단이 필요한 검토는
위임하기 전에 승인된 읽기 전용 부모 세션에서 실제 권한을 확인합니다.
민감 파일 읽기 거부가 필요한 경우 해당 경로도 확인합니다. 실제 모델 상속과
계정 접근은 별도 관측합니다.
목적지 선택은 [Model Policy](../.agents/governance/model-policy.md)를 따릅니다.
adapter나 hook을 제거할 때는 그 소비자인 `runtime.py contracts` 검사와 Provider
Support의 Codex 행을 같은 변경에서 고치고, 제거 승인은 Approval Boundaries를 따릅니다.

###### Restricted Native Review Invocation

현재 [환경 계약](../docs/00.workspace/05.environment/0001-environment-readiness.md#restricted-review-execution)과
설치된 CLI 도움말로 지원하는 권한 체계를 선택합니다. named permissions를 지원하면
명시적으로 선택한 profile 하나에서 source와 최소 runtime은 읽기, 소유한 scratch만
쓰기를 허용하고 root와 명령의 network는 거부합니다. sandbox helper가 실제 Codex
설치 경로에서 재실행되어야 하면 해석된 binary 디렉터리만 읽도록 허용합니다.
도구에 home이나 인증 저장소 읽기를 부여하지 않습니다. named profile과 legacy
sandbox flag를 섞어 더 강한 경계라고 판단하지 않습니다.

선택한 검토는 별도의 제한된 부모에서 실행합니다. 지원되는 ignore-user-config를
사용하여 개인 연동을 가져오지 않으면서 기존 계정의 backend 인증은 유지합니다.
ephemeral은 하위 검토자의 session 문맥 저장과 함께 동작함을 확인한 경우에만
사용합니다. Codex0.169.0에서 관측된 ephemeral/thread-store 실패에는 그 flag만
제외한 제한된 부모를 사용하며 권한 profile은 유지합니다. 불필요한 search, apps,
MCP와 hooks는 지원 설정으로 끄고 실제 시작·도구 증거를 확인합니다. project trust로
역할 발견이 안 되면 현재 생성된 역할을 명시적인 CLI agent config 경로로 전달하고
기존 model과 effort를 유지합니다. 격리된 dummy source에서 실제 child 실행과
권한 상속을 확인합니다. 메타데이터 로딩은 네이티브 성공 증거가 아닙니다.
중첩 실행을 위해 trust를 우회하거나 전역 디렉터리 권한을 변경하지 않습니다.

Task에는 정확한 version, 설정 출처, 입력과 surface, 실제 읽기·쓰기 거절,
검토 판정과 미관측 도구·비용을 기록합니다. 관측한 경계만 enforced로 보고하며
동등한 성공 증거와 해당 검토 범위를 재사용합니다. 이 호출은 commit/CI hook이 아닙니다.

#### Related Documents

##### Upstream and Downstream

- [Root AGENTS.md](../AGENTS.md)
- 하위: 경로의 라우트를 읽고 `hooks.json`을 실행하는 Codex 런타임, 그리고 이 파일들을 검사하는 `scripts/validation/runtime.py contracts`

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
