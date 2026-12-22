---
title: "Model Policy & Reasoning Effort"
version: "5.1.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Model Policy & Reasoning Effort

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define provider-neutral model selection intent, review depth, access evidence
and fallback approval. Concrete model identifiers, aliases, effort syntax,
allowlists and exclusions belong to the selected provider's authored source.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), which this policy cites.

##### Applies To

Applies to common role assignments, native projection, derived-project intake
and Task-scoped model invocation. The [common role manifest](../roles/role-projections.json)
assigns each canonical role one abstract class.

###### Exclusions

Native mappings live in the
[Claude source](../../.claude/role-projections.json) and
[Codex source](../../.codex/role-projections.json). Antigravity reads no model
from a repository file, so its class table lives in
[Provider Support](./provider-support.md#native-file-support). Those files are the single
native authors; generated adapters and native notes do not own another catalog.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Assigning a model class | The class states selection intent, not runtime permission, price, equal provider capability or an ordering of people; canonical role contracts continue to own paths, responsibility and hard stops [Role classes and task profiles] | none | none |
| R2 | Read-only reviewers sharing a class with an author | Read-only reviewers retain independence even when their model class is shared with an author [Role classes and task profiles] | none | none |
| R3 | Before invocation | The owning Task records purpose and risk, canonical role, selected provider/model/effort/tools, available access evidence, actual applicable resource constraints and any fallback approved for that condition; reuse the configured route when applicable; deterministic checks run their existing checker and require no model call [Role classes and task profiles] | none | the owning Task record |
| R4 | Provider native sources | Each provider source declares class mappings, per-role native permissions, Skill invocation metadata and its concrete model policy; a generated adapter is a projection, not a second model choice [Single native source] | `python3 scripts/harness/render-provider-projections.py --check`; `python3 scripts/validation/runtime.py contracts` | none |
| R5 | An eligible alternative | It is a candidate for prospective Task approval, never an automatic fallback; restrictions stay beside the relevant identifier in the native source, and their presence does not override the role contract or approve use [Single native source] | none | none |
| R6 | Configuring a route | Verify official provider documentation and installed runtime support for its exact fields, then record dated evidence in the Task; preserve configured choices until a scoped change approves a replacement [Single native source] | none | dated evidence in the Task |
| R7 | Generated release and derived intake | They preserve canonical roles, native discovery routes and permission restrictions while marking model selection as `intake`; every native class mapping is empty in that state, and no upstream concrete model, effort or model eligibility catalog is retained [Derived-project intake] | `python3 scripts/harness/render-provider-projections.py --check`; `python3 scripts/validation/runtime.py contracts` | intake output retains no upstream concrete choices |
| R8 | Before a destination adopts configured mappings | The destination records supported provider, actual model/account availability, selected model and supported effort, tool restrictions and approving scope [Derived-project intake] | none | the destination record |
| R9 | Completing model intake | Credentials and private runtime stores are never intake artifacts; unobserved native behavior remains explicitly unobserved; do not install, upgrade, probe a paid route or alter global settings to make intake appear complete [Derived-project intake] | none | none |
| R10 | Observing access | Use an authorized read-only runtime observation when available and record runtime/version, command, date, result and limits; otherwise record access as unobserved [Access and fallback] | none | the recorded observation or unobserved access |
| R11 | The assigned route is unavailable | Stop that invocation and report the missing capability; a substitute requires an existing approval naming its profile, condition, model/effort/tools and any applicable actual resource ceiling; do not silently choose a nearby class, broaden tools, increase cost, lower review depth or infer approval from a listed alternative [Access and fallback] | none | the existing approval |
| R12 | A billed probe | It is a billed call under Budget and Context, not a free access observation [Access and fallback] | none | none |
| R13 | Recording invocation evidence | Record support, access, invocation, effort/tools, fallback approval, failures and not-run checks separately in the owning Task [Verification] | none | the owning Task record |
| R14 | A compatibility or fallback exception | It requires prospective approval for its actual condition and scope under Approval Boundaries; without that approval the unavailable route remains unavailable; cost or speed cannot waive review independence, required evidence or a security check [Exceptions] | manual review | the prospective approval |
| R15 | Configuring a class | Use the same model tier and effort for the class in every configured provider; change it in all of them together [Role classes and task profiles] | `tests/template_contract/runtime/test_provider_parity.py` | none |

The rule text below is canonical; this table is its index.

###### Role classes and task profiles

| Class | Required intent |
| --- | --- |
| reasoning | Deep analysis for planning, architecture, governance, risk and independent review. Preserve the review depth required by the assigned decision. |
| operations | Delivery and service operations execution with reasoning sufficient for consequential recovery and operational decisions. |
| implementation | Domain, client, validation, security, research and evaluation work requiring substantive reasoning and affected-behavior evidence. |
| bounded | Narrow message, documentation and document-structure work whose inputs and outputs can be checked within an explicit assignment. |

Each class uses the same model tier and the same effort in every configured
provider, so moving a role between providers does not change its review depth.
[Provider Support](./provider-support.md#native-file-support) holds the tier table.
Change a class in all providers in one reviewed change.

The class states selection intent, not runtime permission, price, equal
provider capability or an ordering of people. Canonical role contracts continue to own paths,
responsibility and hard stops. Read-only reviewers retain independence even
when their model class is shared with an author. Native tool and sandbox fields
project only their documented granularity; they do not enforce writable path
ownership.

Before invocation, the owning Task records purpose and risk, canonical role,
selected provider/model/effort/tools, available access evidence, actual
applicable resource constraints and any fallback approved for that condition.
Reuse the configured route when applicable. Deterministic checks run their
existing checker and require no model call.

###### Single native source

Each provider source declares class mappings, per-role native permissions,
Skill invocation metadata and its concrete model policy. The renderer combines
that source with canonical role identity and the common class assignment.
Validation checks the closed source, configured mappings, exclusions and
rendered bytes. A generated adapter is a projection, not a second model choice.

An eligible alternative is a candidate for prospective Task approval, never an
automatic fallback. Restrictions on narrow utility, asynchronous review or
compatibility exceptions stay beside the relevant identifier in the native
source. Their presence does not override the role contract or approve use.
When configuring a route, verify official provider documentation and installed
runtime support for its exact fields, then record dated evidence in the Task.
Preserve configured choices until a scoped change approves a replacement.

###### Derived-project intake

Maintenance-source choices are not destination account access or project
approval. Generated release and derived intake preserve canonical roles, native
discovery routes and permission restrictions while marking model selection as
`intake`. Every native class mapping is empty in that state, and no upstream
concrete model, effort or model eligibility catalog is retained. Missing model
fields delegate selection to the actual runtime; they do not prove a particular
model or permission to use an account.

The destination records supported provider, actual model/account availability,
selected model and supported effort, tool restrictions and approving scope
before adopting configured mappings. Credentials and private runtime stores
are never intake artifacts. Selection of one provider does not establish access
to another. Unobserved native behavior remains explicitly unobserved; do not
install, upgrade, probe a paid route or alter global settings to make intake
appear complete.

###### Access and fallback

Repository adoption, published product support, account access, native
invocation and observed enforcement are separate observations. A catalog entry
or static check proves neither access nor successful invocation. Use an
authorized read-only runtime observation when available; record runtime/version,
command, date, result and limits. Otherwise record access as unobserved.

If the assigned route is unavailable, stop that invocation and report the
missing capability. A substitute requires an existing approval naming its
profile, condition, model/effort/tools and any applicable actual resource
ceiling. Do not silently choose a nearby class, broaden tools, increase cost,
lower review depth or infer approval from a listed alternative. No fallback
executor is adopted by this policy.

A billed probe is a billed call under [Budget and Context](./budget-and-context.md),
not a free access observation. Technical IO limits, actual token/spend ceilings
and cancellation retain their purpose. Ordinary authorized work needs no
session deadline, attempt allowance or verification-reserve approval.

##### Exceptions

A compatibility or fallback exception requires prospective approval for its
actual condition and scope under [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).
Without that approval the unavailable route remains unavailable. Cost or speed
cannot waive review independence, required evidence or a security check.

###### Approval and Review

Approval is prospective and follows
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), as Exceptions
states. This policy names no specific approver and records no separate review
or withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Use `python3 scripts/harness/render-provider-projections.py --check` and
`python3 scripts/validation/runtime.py contracts` for changed projection inputs.
Confirm that each configured adapter matches its role's native class and
permission source, and that intake output retains no upstream concrete choices.
Apply [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) to retained and refreshed
observations; static success does not establish account access or enforcement.
Record support, access, invocation, effort/tools, fallback approval, failures
and not-run checks separately in the owning Task.

##### Limits

Native tool and sandbox fields project only their documented granularity and
do not enforce writable path ownership (Role classes and task profiles). A
catalog entry or static check proves neither access nor successful invocation
(Access and fallback), and static success does not establish account access or
enforcement (Verification). Missing model fields do not prove a particular
model or permission to use an account (Derived-project intake). No fallback
executor is adopted by this policy (Access and fallback).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. Under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), routine review follows
[Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md) and a protected Stage 00 policy
change needs human authorization before mutation. This policy names no other
reviewer or approver.

##### Review Triggers

A change to this policy follows the amendment basis under Authority.
The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Provider Support Matrix](./provider-support.md)
- [Role Routing](./role-routing.md)
- [Project Initialization Intake](../../docs/00.workspace/03.process/0005-project-initialization-intake.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Budget and Context](./budget-and-context.md)
- [Standards](../../docs/00.workspace/01.project/0001-standards.md)
