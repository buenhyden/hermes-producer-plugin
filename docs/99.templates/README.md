---
title: "Template Catalog"
version: "7.2.3"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin document templates", "layer": "template"}
---
# Template Catalog

## 문서 개요

### 목적과 독자

문서: Template Catalog. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin document templates. 책임 계층: `template`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

Stage 99는 registry, machine-readable schema, 재사용 가능한 문서 양식을
소유합니다. Registry가 로컬 profile·소비자 binding을 소유하며, 채택된 common-document-contract는
공통 외피·메타 의미·종류별 payload의 정본입니다. 이 README는 두 계약의 실제
연결을 해석하는 human-readable guide입니다.

###### Family Responsibilities

Stage 00 governance 문서는 rules, controls, roles, provider 차이, 재사용
가능한 절차를 정의합니다; provider adapter는 policy owner가 되지 않습니다.
Stage 01은 검증 가능한 이해관계자 요구사항을 기록합니다. Stage 02는 현재
Architecture Description과 지속적인 ADR을 소유합니다. Stage 03은 경계가
정해진 Spec Package와 그 하위의 Plan, Task, native contract를 소유합니다.
Stage 05는 Guide, Operations Policy, Runbook, Incident, Postmortem을
소유합니다. Stage 90은 non-authoritative한 Audit, Research, Data 증거를
소유하며 Diátaxis technical reference가 아닙니다. Stage 98은 catalog와
superseded, retired, resolved, Tombstone의 네 가지 non-current disposition을
소유합니다. 옮긴 본문은 frozen으로 두고 복구는 Git 이력이 맡으며, Tombstone
route record는 metadata-only로 남습니다. Stage 99는 지원되는 모든 family가 사용하는 등록된 양식을 제공합니다.
현재 양식과 target을 정의하는 것은 이 요약이 아니라 선택된 Registry profile입니다.

P03의 common/local glossary와 workspace architecture·maintenance는
[Product Architecture](../02.architecture/README.md)의 accepted 결정이
정한 독립 owner를 path identity로 등록합니다. Workspace view는 제품 AD의
요구사항 배분 표를 복제하지 않으며, 공통 정의와 로컬 바인딩도 각각 한 양식에만 둡니다.

###### Audience

- 문서 maintainer
- governed 양식을 선택하는 작성자와 agent

###### Inputs and Outputs

Registry는 family, profile, path, stable identity, 기존 상태·보존·payload binding과
양식 선택을 소유합니다. common-document-bindings는 실제 profile/target의 kind,
scope와 상태 대응을 명시하며 미지원 의미를 자동 추론하지 않습니다.

현재 Registry는 Project-Template의 지역 채택판입니다. 공동 WGOV-CORE 새
판본의 승인이나 다른 저장소 채택을 뜻하지 않습니다. 이 registry가 유일한 현재
document-contract generation입니다. Generation 7 Spec·Plan·Task 본문은
`identity_controls.form_generations` 수령 기록의 역투영으로만 읽으며, 완료 Task와
승인 Spec을 전환 전후로 비교할 때만 쓰고 현재 문서로 검증하지 않습니다. 그 밖의
이전 generation reader와 채택 marker는 남아 있지 않습니다.

##### Excluded Responsibilities

Stage 00은 policy의 의미를 소유하며, validator는 두 번째 document-contract authority를 만들지 않고 registry를 그대로 사용합니다.

#### Current Contents

##### Paths

아래 Documents 표는 Stage 99 아래의 직접 하위 항목을 나열하며, 각 항목의 목적은 Purpose 열이 설명합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [01.contracts](./01.contracts/) | Registry와 Frontmatter schema 계약 |
| [02.templates](./02.templates/) | Template Forms |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |
| [registry.json](./registry.json) | Document Contract Registry |

##### Owners

이 catalog의 소유자는 front matter `owner`에 기록된 Docs Governance입니다.

###### Classification

하위 유형과 정본의 구분은 Registry가 선언하며, 아래 항목이 그 해석과 provider 양식의 위치를 안내합니다.

###### Registry-Owned Contracts

WORKSPACE-DOCUMENT-CORE의 네 H2와 여덟 H3가 현재 비-native 문서와 Markdown
정의의 물리적 외피입니다. 역할별 section ID·표·조건은 `내용 계약 > 본문과 규칙`
안의 payload에서 유지합니다. 아래의 기존 영어 H2/H3 명칭은 그 역할 payload의
논리 위치이며, 물리 문서에서는 H4/H5로 배치됩니다. `common_document.role_view`
가 물리 행 위치를 보존하면서 실제 소비자에게 이 payload를 제공합니다.

채택된 공통 계약의 `section_rules`가 여덟 H3 각각의 목적, 담을 내용, 금지 내용을
정합니다. Registry profile의 `section_rules` 검사 선택과는 다른 필드입니다. 각 template의 `작성 규칙` 주석은 그 범위 안에서 역할에 맞게
구체화할 뿐 새 의미를 더하지 않습니다. `common_document`는 규칙이 여덟 H3와
정확히 대응하지 않으면 외피 판독을 거절합니다.
`scripts/docs/project-template-definitions.py`는 정규화한 계약 digest를 출력하여
다른 workspace와 공통 의미가 같은지 비교하게 합니다.

공통 metadata 의미는 title, version, kind, owner, lifecycle, scope입니다. 기존
`type`을 kind로 명시 대응하며 같은 의미의 kind를 별도로 중복 저술하지 않습니다.
`scope`는 subject와 layer만 가진 명시적 object이고 기존 stage `layer`와 다른
축입니다. Task·Incident·Data Model의 실행/사건 상태는 document lifecycle이
아니므로 별도 lifecycle을 기록합니다. 문서 상태를 해석하는 status_mapping이
있는 profile은 lifecycle을 중복 작성하지 않습니다. active나 검사 PASS는
실제 사용자 인수가 아닙니다.

선택적인 `Relation | Target | Purpose` 표는 외피의 관련 문서 또는 외부 근거에
쓸 수 있습니다. requires, designs, implements, verifies, operates, defines,
cites의 공통 의미를 실제 관계 reader/export가 읽습니다. 기존 Registry의 여덟
기계 관계는 구조·수용·승격 등의 별도 모델입니다. 모든 문서의 양방향 링크나
commit 중 외부 HTTP 확인은 요구하지 않습니다.

원래 문법을 소비하는 native Markdown은 정의의 명시적 native-payload marker와
fence 안에 실제 출력 payload를 둡니다. renderer와 form reader는 그것만 꺼내며
provider 설정·frontmatter·권한에 공통 문서 key나 제목을 주입하지 않습니다.
JSON/YAML/TOML/GraphQL/Proto asset도 원래 문법과 기존 생산자를 유지하고 같은
읽기 전용 definition projection에 연결됩니다.

기존 발급 Spec 125까지의 본문은 이행 중 원래 generation으로 읽습니다. 실제
동결된 사건·출처 기록은 local binding의 경로·profile·상태·본문 digest가 모두
맞을 때만 한시적으로 그대로 읽습니다. 새 발행 문서나 바뀐 동결 본문은 이
예외를 받지 않습니다. 이 좁은 이행 예외는 P17에서 처분하며 보편 corpus pin이나
업무별 SHA 승인 조건이 아닙니다.

모든 profile은 `family:kind` 형태의 internal stable ID를 가집니다. 문서는
Registry가 지정한 authored `type`을 Frontmatter에 기록합니다. internal ID와
다른 경우 Registry의 `authored_type`이 그 대응을 선언합니다. loader는 target
path에서 정확한 profile을 선택한 뒤 authored type을 검사합니다. 여러 authored
type을 가진 profile이 한 양식을 공유하면 그 양식은 `TYPE` selector token을
가지며, 현재 Registry의 모든 양식은 단일 authored type을 씁니다. 하나의 authored
type(예: `common/readme`)은 여러 profile이 공유할 수 있어 internal ID와
일대일이 아니므로, validator가
profile diagnostic을 보고하면 internal ID로 [registry.json](./registry.json)의
정확한 `profiles[]` entry를 찾습니다.

`lifecycle_class`는 `authority`, `execution`, `evidence`, `archive` 중 하나입니다.
`retention_mode`는 `move-frozen-body`, `sealed-record`, `git-history-only`,
`retain-in-place` 중 하나이며 disposition 동작만 나타내고 profile의 domain
lifecycle을 대체하지 않습니다.

- `move-frozen-body`는 governed payload를 등록된 Stage 98 target으로 옮기며,
  옮긴 본문은 수정하지 않습니다.
- `sealed-record`는 Stage 98 route에 metadata-only disposition을 생성합니다.
- `git-history-only`는 non-current 본문을 working authority surface에서 제거하며
  복구는 Git 이력에 의존합니다. 완료된 Spec, Plan, Task와 package contract가
  이 mode를 사용합니다.
- `retain-in-place`는 등록된 경로에 현재 standing 문서를 유지합니다. 어떤 README와
  folder router가 이 mode를 쓰는지는 Documentation Protocol section 5가 정합니다.

`prose_language`는 profile마다 `ko-first`, `ko-preferred`, `en-first`,
`owner-defined`, `native` 중 하나를 명시합니다. 어떤 값이든 기계 key, heading과
원시 증거는 번역하지 않습니다.

- `ko-first`: README, Stage 05 profile과 Stage 90 pack 문서.
- `ko-preferred`: 한국어를 권장하지만 검사하지 않는 값입니다. 현재 이 값을
  쓰는 profile은 없습니다.
- `en-first`: `.agents/`의 비-README governance profile, 루트와 폴더
  `AGENTS.md` router, Stage 01, 02, 03의 일곱 비-README 문서 profile(Stage 03 data-model 포함). 이
  저장소의 영어 선택을 선언하며 검증기가 한글 설명을 보고합니다. 이미 수용된
  Task와 보관된 기록은 일괄 재작성하지 않습니다.
- `owner-defined`: Stage 90 audit, research, data 본문과 Tombstone. owner가
  언어를 정합니다.
- `native`: provider-native 형식. key, status, stable ID와 기계가 읽는 heading의
  문법은 언어 선언으로 바뀌지 않습니다.

`stable_identity`는 `kind`, `keys`, `path_number_source`, `prefixes`를 가지며,
선택적으로 `identity_forms`를 가집니다.

- `kind`는 profile이 path, package, artifact, component, native contract 중
  무엇을 식별하는지 나타냅니다.
- `keys`는 등록된 Frontmatter identity key를 안정적인 우선순위 순서로 나열합니다.
  path 또는 native profile은 Frontmatter identity key를 가지지 않습니다.
- `path_number_source`는 governed number가 없는지, 디렉터리로 제공되는지, 파일명으로
  제공되는지를 나타냅니다.
- `prefixes`는 공유되는 `PREFIX-####` 문법을 위해 numeric identity key를 대문자
  prefix에 매핑합니다. 리터럴 `component` discriminator, identity form이 관리하는
  key는 제외되며, 둘 다 없는 profile은 빈 map을 선언합니다.
- `identity_forms`는 고정 prefix 바깥의 값을 조합하는 identifier를 나타냅니다.
  `{filename_number}`, `{directory_number}`, `{year_directory}`는 경로에서 읽습니다.
  `{retired_prefix}`만 경로에서 읽지 않는 패턴 token이며, Tombstone이 더 이상 존재하지
  않는 artifact를 명명하기 위해 씁니다.
- `layer`는 profile이 그 key를 요구할 때만 존재하며, governed 문서가 선언하는
  정확한 `layer` 값을 나타냅니다.

`readme`는 README profile을 표시합니다. `documents_table`이 참이면 README는
자신의 디렉터리가 가진 direct member를 색인합니다. 자식 디렉터리는 하나의 row이며,
그 안의 파일은 부모가 아니라 그 디렉터리 자신의 member입니다. 따라서 folder-only인
부모는 자식 collection으로 연결됩니다. `readme.documents_parent`와
`readme.documents_heading`은 index 표가 들어갈 H2와 역할별 H3를 가리키며, 기존
`Documents` 링크 앵커가 쓰이는 문서는 그 이름을 해당 H3 아래 H4로 보존합니다.
`scripts/docs/update-doc-readme-index.sh`가 `docs/` 아래 색인의 table을 생성하고,
`readiness.py doc-readiness`가 모든 README의 색인을 tree와 비교합니다.

Registry는 `required_keys_by_status`로 조건부 metadata를 선언하고, profile의
`key_conditions`는 선택 key가 적용되는 조건을 key마다 적습니다. 취소된 Task는
`cancellation` object에 사유, 승인 출처와 수용 기준 처리 근거를, `resolved` 또는
`closed` Incident는 `resolved_at`과 종결 관찰 근거 `resolution_evidence`를
기록합니다. `resolved_at`은 시간대가 있는 ISO 8601 시각이고 `updated`는 문서
수정일입니다.

Document Frontmatter schema는 공통 scalar envelope을 정의합니다. Document Profile
schema는 Registry top-level object와 각 `$defs.profile` object를 모두 닫습니다.
cross-field graph와 filesystem invariant는 여전히 fail-closed Registry loader의
책임입니다. 현재 Registry에는 `archive_controls`가 없습니다. 과거 revision이 이 키를
담고 있으면 loader는 읽되 무시하며, Stage 98 보존 본문과 catalog 항목은 검증하지
않습니다.

###### Artifact Identifier Grammar

하위 기록은 자신이 속한 소유자를 자신의 identifier에 조합하므로, 그 번호는
workspace 전체 sequence가 아니라 그 소유자 안에서 고유하고 의미를 가집니다.
아래 table은 registry entry가 authoritative한 상태를 검증하며 독립적으로 유지되지
않습니다.

| Profile | `artifact_id` grammar |
| --- | --- |
| `sdlc:requirement` | `REQ-####` |
| `sdlc:architecture-description` | `AD-####` |
| `sdlc:architecture-decision` | `ADR-####` |
| `sdlc:spec` | `SPEC-####` |
| `sdlc:plan` | `SPEC-{directory_number}-PLAN-0001` |
| `sdlc:task` | `SPEC-{directory_number}-TSK-{filename_number}` |
| `operation:guide` | `GDE-####` |
| `operation:policy` | `POL-####` |
| `operation:runbook` | `RUN-####` |
| `operation:incident` | `inc-{year_directory}-{directory_number}` |
| `operation:postmortem` | `inc-{year_directory}-{directory_number}-PM` |
| `reference:audit-pack` | `AUD-####` |
| `reference:research-pack` | `RES-####` |
| `reference:data-pack` | `DATA-####` |
| `reference:audit` | `AUD-{directory_number}-m{filename_number}` |
| `reference:research` | `RES-{directory_number}-m{filename_number}` |
| `reference:data` | `DATA-{directory_number}-m{filename_number}` |
| `archive:tombstone` | `tomb-{retired_prefix}-{filename_number}` |
| `governance:workspace-project` | `WS-PRJ-{filename_number}` |
| `governance:workspace-decision` | `WS-ADR-{filename_number}` |
| `governance:workspace-process` | `WS-PRC-{filename_number}` |
| `governance:workspace-quality` | `WS-QUA-{filename_number}` |
| `governance:workspace-environment` | `WS-ENV-{filename_number}` |

닫힌 `identity_controls.issued_high_water` object는 owner-level prefix마다 가장 큰
발급 번호를 기록합니다. 현재 owner 문서가 없어도 도달 가능한 history에서 발급이
입증된 번호는 예약된 채로 남습니다. document protocol이 할당 규칙을 소유하며,
Registry loader는 알 수 없는 prefix, 0 이하 값, 현재 발급된 owner보다 작은 값,
비순차적인 변경을 거부합니다. 전체 document-contract validation은 그 map과 후보 owner
문서를 도달 가능한 전체 Git history와 비교합니다. history가 없거나 얕으면 관찰되지
않은 더 작은 번호를 비어 있다고 취급하지 않고 사용 불가로 보고합니다.

###### Provider Projection Forms

공통 역할 manifest(`.agents/roles/role-projections.json`)는
`provider-role-projections.schema.json`에 따라 `role_id`, `canonical_role`,
`description`, `model_class`만 기록합니다. Claude와 Codex 각각의 닫힌 native schema는
해당 provider의 model selection, 역할별 permission override, Skill policy, model
policy와 등록된 4개의 runtime 양식 경로(`claude-agent`, `claude-skill`,
`codex-agent`, `codex-skill`)를 검사합니다.

`configured` 선택은 명시한 model metadata를 양식에 출력합니다. `intake` 선택은
class의 model 항목과 model policy를 비워 model/effort 줄을 생략하므로 목적지
런타임이 자신의 모델 선택을 적용합니다. 두 선택 모두 등록된 역할 경로와 permission
override를 유지합니다.

4개의 runtime 양식은 독립적인 policy owner가 아니라 deterministic renderer
(`scripts/harness/render-provider-projections.py`)의 입력입니다. renderer는 manifest
role inventory가 canonical Stage 00 role 파일명과 일치할 것을 요구하며, `--check`는
아무것도 쓰지 않고 렌더링된 모든 UTF-8 byte를 비교합니다. model의 의미는 Stage 00
model policy가 소유합니다. 생성된 adapter 자체는 runtime discovery나 enforcement의
증거가 아닙니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

상위 기준은 Stage 00 정책이고, 하위는 Stage별 양식과 Registry를 쓰는 작성 절차입니다.

- [Provider projection manifest](../../.agents/roles/role-projections.json)

###### Policy and Templates

현행 규범은 Registry, 그 schema와 Documentation protocol이 소유하며, 아래 목록이 그 연결입니다.

- [Document Contract Registry](./registry.json)
- [Registry schemas](01.contracts/)
- [Documentation protocol](../00.workspace/03.process/0002-documentation-protocol.md)

##### Checks

###### Create and Review

양식에 authoritative target path를 인코딩하거나 registry 규칙을 중복시키지
않습니다. 선택한 profile의 양식을 복사하고, prompt와 placeholder를 승인된 증거로
대체한 뒤 authoring comment를 제거합니다. registry, schema, 양식, validator, test
변경은 하나의 검토된 contract slice로 만듭니다. positive conformance case는
Registry에서 도출하고, 수동 fixture는 좁은 범위의 negative 또는 boundary mutation에만
남겨둡니다. active 문서는 결정을 위해 현재 authority를 사용하며 Archive internals에
의존하지 않습니다.

###### Roles

1. 문서 경로와 복합 `type` classifier로부터 정확히 하나의 registry profile을
   결정합니다.
2. 그 profile의 `lifecycle_class`와 `stable_identity` 선언을 읽습니다.
3. profile에 등록된 양식을 복사합니다.
4. Frontmatter, section, link, lifecycle, repository control을 검증합니다.

###### Frontmatter and Sections

scalar Frontmatter 값은 큰따옴표로 둘러싼 문자열입니다. `parent_ids`,
`supersedes`, `superseded_by`는 inline JSON 배열, `cancellation`과 `scope`는 닫힌 inline JSON
object입니다. Git 이력의 이전 본문은 과거 표현을 유지하며 당시 계약으로 읽습니다.

Native profile은 `frontmatter.mode: absent`를 명시합니다. 이는 governed envelope을
제외하며, provider-native header와 실행 가능한 marker는 각자의 format이 여전히
요구합니다.

`section_rules`는 선택적이고 닫힌 `ordered`, `substantive` Boolean object입니다.
선언한 profile은 현재 모두 둘 다 `true`입니다. `ordered`는 등록된 필수 H2의 상대
순서를, `substantive`는 각 필수 H2에 실제 보이는 내용을 검사합니다. H3 이름, 구분선,
작성 주석, placeholder만으로는 내용을 채울 수 없으며, 짧지만 실제적인 링크·목록·표
행은 허용합니다. 선택적인 README 색인의 생성된 빈 행은 router를 막지 않습니다.
`section_rules`를 선언하지 않은 profile에는 이 검사가 적용되지 않습니다. 루트
README는 공통 역할 core의 `root-readme`
네 H2(`Purpose`, `Getting Started`, `Repository Map`, `Support`)를, 문서 stage와
package의 navigation README는 같은 core `stage-readme`의 세 H2(`Responsibility`,
`Current Contents`, `Usage`)를 사용합니다. `scripts/`, `tests/`, provider, evaluation,
workspace와 `.github` 표면 README는 문서 stage가 아니므로 로컬 양식
README-SURFACE-FORM-1의 네 H2(`Surface Responsibility`, `Contents`, `Workflow`,
`Related Documents`)를 따르며, `Workflow` 아래 H3는 `Create and Review`와
`Change and Retirement`입니다. Archive catalog는 FU70-13에 따라 자기
profile-local 양식(`Overview`, `Scope`, `Access and Recovery`,
`Related Documents`)을 유지하며 색인은 `Scope > Members` 아래에 둡니다.
`common:readme-service`는 같은 core의 `service-readme` 양식(`Service`, `Usage`,
`Checks`)을 `services/*/README.md`에 등록하며, 이 저장소에는 해당 문서가
없습니다. 다른 README들의 색인 표는 Registry의 `readme.documents_parent`와
`documents_heading`이 가리키는 위치에 둡니다. 루트는 `Repository Map >
Current Paths`, stage README는 `Current Contents > Paths`, 표면 README는
`Contents > Current Items`입니다.
`reference:audit-pack`, `reference:research-pack`, `reference:data-pack`
package README는 발행 식별자와 함께 자기 profile의 H2와 색인 위치를 유지합니다.
개별 감사·조사·데이터 문서는 역할별 H2의 순서와 실질 내용을 검사합니다.
코드 펜스 안의 제목은 제외하며, 실제 중복 제목과 자리표시자뿐인 필수 절은 거부합니다.

Stage 00의 rule/control/contract 정책, Stage 01 Requirement, Stage 02 Architecture
Description과 ADR, Stage 05의 Guide, Runbook, Policy, Incident, Postmortem, 루트·stage·서비스 README, router, Skill과
Stage 90 기록 양식은 공통 역할 core의 해당 역할을 따릅니다. 각 profile의 `form_contract`가 H2와 H3의 제목,
순서, 필수·조건부 여부와 조건을, `template_definition`이 양식의 목적, 책임, 비목표,
정책·용어 참조, 표, 소비자, 검증과 이행을 선언하고, 최상위 `contract_adoptions`가
채택한 판본, 범위, 출처 digest, 승인자·승인일·상태(`draft`, `approved`,
`adopted`)와 승인 근거를 기록합니다. 양식을 묶지 않는 계약(Repository Vocabulary,
TemplateDefinition, QA-STAGES-1)의 범위는 profile 대신 실제 저장소 소비자
경로입니다. 채택 상태의 원장은 Registry의 `contract_adoptions`와 profile별
`retention_mode`이며, 아래 표는 그 원장에서 `scripts/docs/derive-adoption-view.py`가
생성하는 보기입니다. 계약 판본은 이 표에만 적고, `scripts/validation/docs_ledger.py`가
표와 본문의 판본 사본, Documentation Protocol 5절의 stage별 보존 방식을 원장과
비교합니다.

###### Adopted Contracts

| Contract | Edition | State | Approved | Scope |
| --- | --- | --- | --- | --- |
| README-SURFACE-FORM-1 | 1.0.0 | adopted | 2026-11-13 | 4 |
| repository-vocabulary | 4.0.0 | adopted | 2026-11-20 | 1 |
| TemplateDefinition | 18.0.0 | adopted | 2026-11-20 | 2 |
| QA-STAGES-1 | 1.0.0 | approved | 2026-11-12 | 1 |
| workspace-document-role-design | 4.0.0 | adopted | 2026-11-17 | 32 |
| WORKSPACE-DOCUMENT-CORE | 1.1.1 | adopted | 2026-12-13 | 4 |
| WORKSPACE-GOVERNANCE-OWNERSHIP | 1.0.1 | adopted | 2026-12-13 | 4 |
| ARCHITECTURE-ARCHIVE-CONTRACT | 1.0.0 | adopted | 2026-12-13 | 4 |

공통 문서 양식을 따르는 역할들은 조건부 H2를 두지 않으며, 이전 조건부 절과 관련 문서 링크는 등록된 H3로 옮깁니다. 검사는 H2와
H3의 누락, 순서, 중복, 미등록 제목, 빈 내용과 선언된 표의 열 순서를 확인하고,
코드 펜스와 주석 안의 제목은 세지 않습니다. `form_contract.h1`은 공통 계약의
문서 제목 자리표시자이며, 문서 검사는 코드 밖의 H1이 정확히 하나이고 Frontmatter
`title`과 같은지 확인합니다. `template_definition.conditions`는 조건부 절마다 판정
방법을 하나씩 선언합니다. `front-matter` 판정은 나열한 key나 status가 있으면 그 절을
요구하고, `content-review` 판정은 의미 판단이므로 검토자가 기록합니다.
TemplateDefinition 투영은 이 판정 방식을 `conditions`에 원래 값으로 전달합니다.
기존 스무 필드와 conditions는 유지하고, common_document descriptor가 공통
외피·여섯 메타 의미·실제 kind payload·명시적 상태 mapping과 선택 관계 표를
공통 계약과 로컬 binding에서 읽기 전용으로 제공합니다. 독립된 두 번째 정본은
만들지 않습니다.
`template_definition.extensions`는 등록된 H3 아래의 H4 확장을 위치, 조건, 담당,
차이, 검증과 재검토 조건과 함께 선언합니다. `template_definition`은 판본,
검증과 이행 근거를 함께 가집니다. `headings`는 공통 양식이 없는 profile의 H2 정의(native 파일은
`Native Structure` 하나)이고, `validation`은 정상·위반·회귀 사례 목록,
`migration`은 의미 대응·보존 이력·되돌림이며, 표마다 이름, 열 의미·형식·필수
여부, 최소 행과 행 식별 열을 선언합니다.
`scripts/docs/project-template-definitions.py`는 모든 profile을
`01.contracts/template-definition.schema.json`으로 투영해 검사하고,
채택 원장의 digest를 투영 스키마와 그 스키마가 참조하는 판본 문법에 대조합니다.
별도 Release 역할 이름은 Registry 검사와 투영 스키마가 같은 규칙으로 거부합니다.
채택한 양식 판본별 의미 투영 digest를 출력합니다. digest는 키 정렬·공백 없는
UTF-8 JSON의 프로젝트 직렬화 규칙이며 RFC 8785가 아니고, 바이트 변화만 보여 줄 뿐
의미·권한·승인을 증명하지 않습니다. 소비자 경로, 정책·용어 링크, key 소비자,
회귀 시험, 절의 판정 입력인 profile별 key·status와 검토 방식, 확장의 검사 경로와
이행 이력은 저장소에 묶인 값이므로 digest에서 뺍니다. 양식 `headings`의 조건은
공통 의미이므로 digest에 포함합니다. `relationships`는 profile이 참여하는 Registry 관계 종류를 나열하며,
투영은 각 종류의 방향·개수·역조회 정책을 함께 싣습니다. `promotion`은 Task와, 승격을 받을 수 있는
`.agents/`, Stage 01, 02, 05의 거버넌스 문서 profile(README, router, native 파일
제외)에 붙습니다. `applicability`는 템플릿 경로 관례를 담으므로 digest에 남습니다.

거버넌스 문서의 Frontmatter는 YAML 라이브러리가 아니라
`scripts/lib/frontmatter_parsing.py`가 읽는 평면 scalar mapping입니다. native
Claude·Codex Skill 머리말은 자기 형식대로 PyYAML로 읽습니다. 한 줄에 key 하나, 중복 key는 `FM_DUPLICATE_KEY`, 미등록
key는 `DOC_UNKNOWN_KEY`, 따옴표 날짜는 `date.fromisoformat`으로 확인하는
`DOC_INVALID_DATE`로 거부합니다. JSON Schema는 draft 2020-12이며 계약 테스트는
Python `jsonschema==4.10.3`의 `Draft202012Validator`로 검사합니다. `format`은
주석으로만 쓰고 강제하지 않으며, 날짜는 별도 날짜 검사가 확인합니다. Stage 00 정책은 Stage 05 Policy와 같은
`policy` 역할을 따릅니다. 루트와 폴더 `AGENTS.md` router는 공통 역할 core의 `agent-instructions` 역할을
따르며, Frontmatter가 없는 native 파일이므로 문서 계약 검사 대신
`scripts/validation/root_router_contracts.py`가 Registry에서 읽은 H2와 H3를
검사합니다. `form_contract`가 없는 profile도 `template_definition`을 선언하며, 그
`contract_version`은 해당 양식의 숫자 판본입니다. 투영은 공유 양식의
`contract_id` 또는 로컬 `template_id`를 판본과 별도 필드에 넣습니다. 이런 profile은 표를 bound section id 대신
`heading_path`(H2와 선택적 H3 제목)로 선언하고, 문서 검사가 그 열 순서를 확인합니다. 이런 profile의 H3에는 지역 세부
절차를 둘 수 있으며 역할별 status, ID와 copy 시작값은 profile과 form 선언을
따릅니다.

`template_defaults`는 공유되는 copy 값을, `canonical_key_order`는 Frontmatter
key의 표현 순서를 선택합니다. `key_definitions`는 `canonical_key_order`의 각 key마다
목적, 값 형식, 작성 주체, 중복 위치, 실제 소비자, 생명주기와 이행을 같은 순서로
정의하며, 현재 profile이 쓰는 scalar 형식이 그 값 형식과 어긋나면 Registry 검사가
거부합니다. `relation_kinds`는 authority, structural_ownership, constraint, traceability,
promotion, supersession, change_impact, change_propagation 관계마다 방향, 수, 작성 위치, 역조회 방식과
검사 소유자를, `link_classes`는 Documentation Protocol 4절이
정의한 normative, evidence, historical, navigation 링크 역할을 그대로 옮겨 각각의
필수 속성, 표지와 검사 소유자를 기록합니다. Profile 선언이 필수 key, literal 값, section, 정확한
template binding을 선택하고, 선택적 metadata는 실제 값이 있을 때만 추가됩니다.
공유 양식은 authored-document validation 이전에 하나의 선택된 profile에 대해
selector를 해석합니다. 유일한 human catalog는 수동으로 유지되며 정확한 Registry
membership을 검사받습니다.

###### Spec Package Records

generation 11 Plan의 `Work Breakdown` H2 core 표는 `Work Unit | Outcome | Depends On |
Owner | Write Scope | Acceptance | Checks`이고, `Work Units` H3의 `Work Unit | Task` 확장
표가 각 Work Unit의 Task를 지정합니다. 동결된 generation-10 Plan의 `Work Breakdown` 표는
`Work Unit | Criteria | Work | Dependencies | Task | Verification`입니다. Checks와
Verification은 예정 검사입니다. 실제 실행과 완료는 Task에서
읽습니다. Plan은 정확히 하나의 Spec을, Task는 정확히 하나의 Plan을 `parent_ids`
배열로 가리킵니다. 둘 다 경로에서 계산한 자신의 `artifact_id`를 선언하며 Task가
별도의 `spec_id`를 작성하지 않습니다.

Task는 공통 metadata 여섯 key(`title`, `version`, `type`, `owner`, `updated`,
`layer`)가 필수입니다. 단일 실행 Task는 frontmatter `status`가 필수이고, 복수 item
Task는 그 key를 금지한 뒤 `Execution Log > Work Performed` 아래 H4 `Execution Items` 표
`Item | Work Unit | Owner | Status | Blocker`를 씁니다. item은 하나의 Task owner,
scope, 승인 경계 안에서 parent Plan Work Unit을 가리킵니다. 막힌 item은 Task 전체
인계를 막지만 독립된 다른 item의 작업을 막지 않습니다. `ready`에서 직접 `blocked`가
될 수 있으나 `ready`나 `blocked`에서 직접 `completed`가 되지 않습니다. 취소된 item은
닫힌 `cancellation` object의 `reason`, `authorization_ref`, `criteria_disposition`에
사유, 권한, 영향을 받은 ITEM/AC와 실제 재배정 또는 범위 변경 처분을 기록합니다.

관측은 Task `Verification Evidence` 표 한 곳에 `Evidence ID | Criteria | Work Unit |
Method | Input | Tool and Config | Command | Exit | Result | Location | Required |
Resolves` 열두 열로 기록합니다(generation 11; 동결된 generation 9·10 문서는 같은 자리의
`Evidence`와 `Candidate` 이름을 씁니다). `Method`가 `automated`이면
새 공통 외피의 `Input`은 실제 후보·의존 입력을 구체적으로 식별합니다. 모든
PASS에 독립 full SHA나 전체 corpus pin을 강제하지 않으며, 입력·도구·설정이
같으면 HEAD 차이만으로 재실행하지 않습니다. 명시적으로 쓴 Git 식별자는
검증합니다. 이전 외피 없는 generation의 SHA 보장은 원래 근거의 범위에서
유지합니다. `Command`와 정수 `Exit`는 실제 실행을 가리키며 PASS는 exit 0이어야 합니다.
`review`이면 `Command`는 `review`, `Exit`는 `n/a`입니다. Evidence ID는 Task 내
고유한 `EVD-0001` 형식이며 다른 Task의 참조는 `TaskID::EVD-0001` 형식입니다.
새 기준 표시는 owning Spec 안의 AC-0001부터 증가하며, 외부 참조는 그 Spec과
결합해 해석합니다. 기존 표시와 의미 ID는 P17에서 함께 이행합니다. Result는 `PASS`, `FAIL`, `ERROR`,
`NOT_RUN`, `CANCELLED`, `NOT_APPLICABLE` 중 하나이고(core가 허용하는 `DEFER`와
Method `observation`은 현재 판독기가 거부합니다), Required는 정확히 `true` 또는
`false`이며, Resolves는 `none` 또는 앞선 EVD ID 목록입니다. 보존된 이전 관찰은
지우지 않고, 같은 보장의 실제 후속 결과와 Review risk가 요구하는 검토로 해결합니다. 다른 Task는
증거에 기여할 수 있지만 한 기준의 수용 판단은 하나의 Task가 소유합니다.

기준별 단일 판정은 `Acceptance Decision > Criterion Decisions` 표 `Criterion | Intent |
Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To`에
기록합니다. Intent는 판정자의 의사(`accept`, `reject`, `not-required`,
`undecided`)이고 Acceptance는 실제 상태(`pending`, `accepted`, `rejected`,
`not-required`)이며, 필수 FAIL이 남아 있으면 Task 상태와 무관하게 `pending`입니다.
Decision은 실제 근거를 적는 자유 서술입니다.
Current Owner는 정규 역할 이름으로 책임을 표시하며 승인자 인증을 대신하지 않습니다.
`Required=false`는 필수 AC의 적용성을 임의로 철회하는 값이 아닙니다. 실제 검사
입력·도구·환경, 관측 위치와 필요한 권한·검토를 구분해 기록합니다. 같은 실행 식별을
수동 보조 표에 반복하지 않습니다.

현재 authority로 승격한 실제 결과는 하나의 통합 소유 Task가 `Handoff`의
H3 `Promotion Receipt`에 `Promotion ID | Durable contract | Promoted to | Where |
Target Commit | Consumer Updated | Verification Result | Accepted By | Residual`로
기록합니다. Plan은 예정 작업과 검사, 그리고 `Promotion Map > Owner and Receipt`(generation 11에서는 `Promotion Map > Durable Owners`)의
`Promotion ID | Origin | Target Owner | Target Document | Consumer Update |
Verification | Receipt Task` 승격 계획을 작성하는 유일한 원본이며, 각 receipt 행은
같은 ID와 대상의 Plan 행에 대응해야 합니다. generation 8로 완료된 패키지는
`identity_controls.form_generations` 세 번째 항목의 frozen 목록에 남아 이전 열을
유지합니다. 네 번째 항목은 generation 11의 제목 대응과 바뀐 열을 기록하며,
generation-10 양식으로 쓴 본문은 고정 digest를 가진
`01.contracts/sdlc-forms-generation-10.json` 사본으로 검사합니다. 완료·승인·배포는 서로 다른 사건입니다.

###### Validation and Failure Behavior

Registry validation은 알 수 없는 profile field, 안전하지 않은 path, 누락된 등록
asset, 모호한 target, 잘못된 lifecycle 선언, profile의 Frontmatter key와 일치하지
않는 stable identity를 거부합니다. 또한 잘못된 owner-identity high-water나
non-atomic allocation도 거부합니다. Document validation은 0개 또는 여러 개의 profile
match, placeholder, 금지된 key, 잘못된 status transition, 누락된 section, 해결되지
않은 link, 작성 주석이 남은 생성 문서를 거부합니다. 등록되지 않은 alias를 추가하거나
identity를 묵시적으로 추론하는 대신 멈춥니다.

###### Transition and Exit

상태 전이와 종결 규칙은 아래 Lifecycle and Status가 정합니다.

###### Lifecycle and Status

Spec와 Plan은 `authority` 문서이며 `draft`, `in-review`, `approved`, `cancelled`,
`superseded` 상태만 가집니다. `draft`→`in-review`/`approved`/`cancelled`,
`in-review`→`draft`/`approved`/`cancelled`/`superseded`,
`approved`→`in-review`/`cancelled`/`superseded`이며 `cancelled`와 `superseded`는
terminal입니다. `approved`는 계약의 실행 권한이고 완료 표시가 아닙니다. 재검토는
Task 사실을 보존하되 새 실행과 완료를 승인 전까지 차단합니다. 실행 결과를 Spec나
Plan 상태에 복제하지 않습니다.

Requirement는 `in-review`에서 `draft`로 돌아가 재작성할 수 있으며, `rejected`를
새 상태로 쓰지 않습니다. ADR은 `proposed`, `accepted`, `rejected`, `deprecated`,
`superseded`를 가지며 최초 상태 `accepted`는 `authorized_initial_statuses`와
Task의 `Scope > Inputs and Authority` 아래 H4 `Lifecycle Authorizations` 표로 입증합니다.

Stage 01–03에는 `superseded`, `deprecated`, `retired`, `rejected`, `cancelled`
상태의 문서가 남지 않습니다. 진행 중인 package 안의 `cancelled` Task만 예외입니다
(`LIFECYCLE_NONCURRENT_STATUS`).

`draft` 시작값을 갖는 17개 일반 작성 profile은 `initial_status: draft`를 명시하며,
그 값은 등록된 양식의 frontmatter 시작값과 일치해야 합니다. Requirement, Spec, Plan처럼 상태 그래프에 검토 후 `draft` 복귀 전이가
있어도 처음 작성한 초안의 출처를 보존합니다. status를 선언하지 않는 네 native runtime
양식에는 이 값을 추측해 넣지 않습니다. `authorized_initial_statuses`는 별도 승인이
필요한 예외적인 최초 상태에만 사용합니다.

Postmortem은 `draft`→`in-review`→`published`를 거칩니다. 같은 원인 범위를 다시
분석해 열린 시정 조치를 모두 넘겨받은 다른 Incident 묶음의 게시 Postmortem이 있을
때만 `published`→`superseded`로 이동하며, 대체는 양쪽의 `superseded_by`·`supersedes`로
기록합니다. 이전 묶음이 `resolved/`로 이동한 뒤에는 그 본문을 바꾸지 않고 새
Postmortem의 `supersedes`만 기록하며, 옮긴 묶음은 Git 이력으로 복구합니다. 현재
Postmortem 양식은 `Corrective Actions` 아래 `Actions`에 시정 Task의
링크, 책임자와 기대 검증을 기록하고, 게시 검사는 `Summary`, `Root Cause`와
`Corrective Actions` 아래 `Actions` 표만 읽습니다.

Incident는 `open`→`investigating`→`mitigated`→`resolved`를 거치고, `resolved`에서
`closed`로 가거나 실제 재발로 `investigating`으로 다시 열립니다. 재발로 다시 여는
Incident는 두 종결 필드를 그대로 유지하고 재발 이유·범위를 Timeline에 기록하며,
게시된 Postmortem은 그대로 유효합니다.

`current_allowed_statuses`는 대체 문서가 현재 권한으로 기능할 수 있는 상태를
프로필별로 좁힙니다.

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
