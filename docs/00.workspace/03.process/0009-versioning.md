---
title: "Versioning"
version: "6.1.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
artifact_id: "WS-PRC-0009"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Versioning

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

Give every versioned object in this workspace one version field, one owner and
one rule for when its version changes, so a version value always states which
public contract a consumer can rely on.

###### Authority

The Governance Architect owns this policy, as its front matter records.
Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md). It is the Policy Owner of the
SemVer terms in [Repository Vocabulary](../../../.agents/knowledge/glossary.md), which keeps
their meaning.

##### Applies To

The Producer plugin that this repository releases, the Registry data structure, the common contract
editions this workspace adopts, each governed document's own revision, the
document identity space and the input packages this workspace reads.

###### Exclusions

The product version of the upstream template belongs to the template
repository. Who may create a tag or publish a release is
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) and
[CI/CD Workflow](0001-ci-cd-workflow.md); this policy states only what the version
value means. Document status, Task completion and a merged PR are not version
values.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Each versioned object | Has one version field written in one place; every other mention is derived from it or refers to it, as the Version objects table records field, rule and producer (section 1) | manual review (the review its Review risk requires) | The Version objects table |
| R2 | Status, approval, execution, acceptance, completion and integration | None of them is a version value, and none changes a version by itself (section 1) | manual review (the review its Review risk requires) | none |
| R3 | A document or contract `version` value | The `version` pattern of `document-frontmatter.schema.json` owns the grammar: three dot-separated ASCII integers, no leading zero except for zero itself; whitespace, line terminators, prerelease and build suffixes, and a `v` prefix are rejected; the Python reader and JSON Schema use the same pattern; parts compare as integers (section 2) | The front matter schema and every reader of it (`scripts/lib/document_content.py`) | Schema and reader result |
| R4 | A product release tag | Is `v` followed by MAJOR.MINOR.PATCH and an optional prerelease, with SemVer 2.0.0 precedence and no build metadata; the product parser owns that grammar; existing tags and published versions keep their original spelling (section 2) | The product parser | none |
| R5 | Each versioned object | First declares its public contract; compatibility is whether every earlier valid producer and consumer still works without breaking that contract; an object with no such surface is not given one (section 3) | manual review (the review its Review risk requires) | The owning Task records the judgment |
| R6 | A version change | Takes MAJOR, MINOR, PATCH or NO_CHANGE by the increment table, with its listed limits: fixing every consumer in the same change does not make a breaking change compatible; an added key a strict reader rejects is not MINOR; a checker fix is PATCH only when it rejects no earlier valid input; another object's change never raises this object's version; changes not yet adopted in one release unit take the highest increment of that unit; MAJOR resets MINOR and PATCH to 0 and MINOR resets PATCH; adopting the deprecation of an API in a contract is at least MINOR; in the 0.y.z range a breaking change or a feature raises MINOR and a compatible fix raises PATCH; `1.0.0` is an explicit act, never reached by renumbering (section 3) | manual review (the review its Review risk requires) | The owning Task records the judgment and the checks run |
| R7 | A form generation adopted on a working branch while earlier-generation documents stay frozen and readable | Each adopted generation takes its own MAJOR even before the next `main` release; that release then publishes the latest adopted generation (section 3) | manual review (the review its Review risk requires) | The value `main` carries, read from Git |
| R8 | A released or adopted contract ID and version | Never silently overwrite it; changing a common contract's content makes a new edition, and each workspace records its own adoption after checking its actual producers and consumers; the adoption record pins the edition's content digest (section 4) | The Registry contract-adoption check, which pins each edition's digest | The adoption record and its pinned digest |
| R9 | Existing editions such as `v14.5`, `v14.6` and the integer schema versions | Are not mass-converted to `1.0.0`; a meaning-preserving mapping comes from the actual release history; such mapping material is not kept as a history table in the current documents after the final cutover (section 4) | manual review (the review its Review risk requires) | none |
| R10 | A published tag or release | Is never reused or rewound (section 4) | `scripts/setup/versioned-release.py`, which refuses an older version, an existing tag and a version already in the source CHANGELOG | none |
| R11 | A Conventional Commit type | Is an input to the version decision, never the decision; the actual contract difference is judged; a tag is not created per commit, and the sole producer writes the tag and the CHANGELOG entry; a hand-made tag needs the approval that Approval Boundaries R7 states (section 5) | The Commitizen grammar in `.cz.toml` for breaking markers; `scripts/setup/versioned-release.py`, the sole producer | none |
| R12 | The final cutover or a version change | The cutover resets no version of any object, and no version change reissues an identifier (section 5) | manual review (the review its Review risk requires) | none |
| R13 | A candidate with a version change | Review each version change against the increment table and the object's declared public contract, and record the judgment and the checks run in the owning Task; the owning Task records which checks ran on its candidate, and a missing check is never reported as a pass (Verification; Mechanisms) | manual review (the review its Review risk requires) | The owning Task records the judgment and the checks run |
| R14 | A version that cannot follow this policy | Is a blocker recorded in the owning Task, not a local variant (Exceptions) | manual review | The owning Task |
| R15 | The Producer product version | Is the `version` value of `producer/hermes-plugin/plugin.yaml`; the canonical source repository that `source-lock.json` names raises it, and this repository imports it with the pinned files and never edits it alone, until an approved handover makes this repository the canonical source (section 6) | manual review (the review its Review risk requires); `source-lock.json` pins the file's bytes | The import commit and `source-lock.json` |
| R16 | A Producer release tag | Is `v` followed by exactly the imported product version, on a `main` commit whose `plugin.yaml` carries that value, and the sole producer creates it, or a person under the approval that Approval Boundaries R7 states (section 6) | manual review (the review its Review risk requires) | The tag and its CHANGELOG entry |
| R17 | A change made only here to a product file | Keeps the imported product version and gets no new release tag; `source-lock.json` records its local digest, and a candidate or tag that contains it is identified by its commit and those digests as well (section 6) | manual review (the review its Review risk requires) | The `local_sha256` and patch digests in `source-lock.json` |

The rule text below is canonical; this table is its index.

###### 1. Version objects

Each object has one version field written in one place; every other mention is
derived from it or refers to it.

| Object | Version field | Rule | Producer |
| --- | --- | --- | --- |
| Producer product | `version` in `producer/hermes-plugin/plugin.yaml` | SemVer with the 0.y.z rule in section 3, and section 6 | The canonical source repository that `source-lock.json` names; this repository imports the value |
| Producer product release | Git tag `v<product version>` and its CHANGELOG entry, both derived from the product version | Section 6 | `scripts/setup/versioned-release.py`, the sole producer |
| Registry data structure | `schema_version` in `docs/99.templates/registry.json` | Registry Schema Version: MAJOR when a reader of the earlier structure breaks | The Registry change under its Spec |
| Common contract edition | `contract_adoptions[].version` | Contract Version is X.Y.Z (Q03). The contract ID and external package label have their own fields | The common contract snapshot |
| Per-profile form binding | `template_definition.contract_version` | The bound common edition, or the local template's own numeric edition when no shared form is bound | The Registry |
| Adoption reader | `contract_adoptions[].consumer_version` | The `schema_version` the adoption was checked against | The Registry |
| Governed document | front matter `version` and `updated` | Document Revision: the Registry template seed, `1.0.0` at first stable approval, then section 3 | The document's owner |
| Identity space | `identity_controls.numbering_generations[].generation` | Baseline Namespace; not SemVer | The final cutover |
| Input package | the package name, such as `v14.7` revision `20261113_r1` | Kept as named; not SemVer | The user |

Status, approval, execution, acceptance, completion and integration are
separate axes under [SDLC](0006-sdlc.md#status-axes); none of them is a version
value, and none changes a version by itself.

###### 2. Grammar and precedence

The `version` pattern of
`docs/99.templates/01.contracts/document-frontmatter.schema.json` owns the
document and contract grammar. The whole value consists of three
dot-separated ASCII integers, with no leading zero except for zero itself.
Whitespace, line terminators, prerelease and build suffixes, and a `v` prefix
are rejected. The Python reader and JSON Schema use the same pattern. Parts
compare as integers, so `1.9.0 < 1.10.0`. A transition reader can still compare
a previous revision carrying a historical SemVer suffix.

A product release tag is `v` followed by MAJOR.MINOR.PATCH and an optional
prerelease, with SemVer 2.0.0 precedence and no build metadata. The product
parser owns that grammar. Existing tags and published versions keep their
original spelling.

###### 3. Compatibility and increments

Each versioned object first declares its public contract: what its consumers
depend on. For a development document or the Registry that is the keys, types,
requiredness, H2 and H3, table columns, link direction, statuses, diagnostics
and generated output its readers use. Compatibility is whether every earlier
valid producer and consumer still works without breaking that contract. An
object with no such surface is not given one.

| Change | Increment |
| --- | --- |
| An earlier valid input or consumer breaks: a required key, heading or column, a removed status, a changed meaning, a stronger obligation or a changed known output | MAJOR |
| An addition that every earlier producer and consumer still accepts | MINOR |
| A compatible fix that enforces an already declared contract, or an edit that changes no meaning | PATCH |
| The object's own content and compatibility do not change | NO_CHANGE |

- Fixing every consumer in the same change does not make a breaking change
  compatible.
- An added key that a strict reader rejects is not a MINOR change.
- A checker fix is PATCH only when it rejects no earlier valid input; its name
  alone settles nothing.
- Another object's change never raises this object's version.
- Several changes not yet adopted in one release unit take the highest
  increment of that unit. A MAJOR increment resets MINOR and PATCH to 0, and a
  MINOR resets PATCH.
- Adopting the deprecation of an API in a contract is at least a MINOR
  change. Removing this workspace's own earlier operating scheme is not such a
  deprecation, and it leaves no permanent deprecated layer behind.
- In the 0.y.z range, which the Producer product is in, a breaking change or a
  feature raises MINOR and a compatible fix raises PATCH.
- `1.0.0` is an explicit act that declares a contract stable. It is never
  reached by renumbering and is independent of a baseline cutover.

The release unit of the Registry data structure is a `main` release. A form
generation adopted on a working branch while documents of the earlier generation stay
frozen and readable is an adopted edition, which section 4 forbids overwriting,
so each adopted generation takes its own MAJOR even before the next `main`
release; that release then publishes the latest adopted generation. The
highest-increment rule above covers only changes not yet adopted. The value
`main` carries is read from Git, not restated here.

###### 4. Immutability and adoption

Never silently overwrite a released or adopted contract ID and version.
Changing a common contract's content makes a new edition, and each workspace
records its own adoption after checking its actual producers and consumers.
The adoption record pins the edition's content digest, so a changed body under
the same ID and version fails the Registry check. A local binding, such as an
owner or path, is kept apart from the common projection and is not drift of
the common body.

`repository-vocabulary 3.0.1` is the current edition, adopted from the 3.0.1
workspace governance package by the user-confirmed decisions Q09 (seven common
columns, Korean included) and Q03 (a bare X.Y.Z version, the contract ID in its
own field). Its adoption record carries the one-line derivation from the
locally named `v14.7`; `v14.7` itself is never renamed, and its snapshot stays
in Git until the final cutover removes past material.

Existing editions such as `v14.5`, `v14.6` and the integer schema versions are
not mass-converted to `1.0.0`. A mapping that preserves their meaning comes
from the actual release history, and the current edition is chosen from it.
Such mapping material is a temporary verification input; it is not kept as a
history table in the current documents after the final cutover.

Approval is not adoption: an `approved` record does not mean every parser,
validator and generator reads the edition. A published tag or release is never
reused or rewound.

###### 5. Commit intent and numbering

A Conventional Commit type is an input to the version decision, never the
decision: `docs:` or `chore:` alone does not settle NO_CHANGE, and the actual
contract difference is judged. Any type may carry a breaking marker, read as
[Git Workflow](0003-git-workflow.md) states. A tag is not created per commit. The
sole producer writes the tag and the CHANGELOG entry; a hand-made tag needs the
per-action approval that [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
R7 states.

Document identifiers live in the Baseline Namespace. The final cutover may start
a new namespace and issue `SPEC-0001` again, but it resets no version of any
object, and no version change reissues an identifier.

The Q07 path and owner-ID conversions were integrated through upstream template PR270 and PR271;
that partial conversion did not reset the Spec namespace. Allocation continues
from the current Registry and verified issuance floor until the separately
scoped final transition. The remaining Spec namespace reset and disposition of
superseded trial material belong to the final transition, P17 in the current
remediation sequence, after required work and acceptance are complete and durable
meaning has current owners. This distinction changes neither an object's version
nor the publication spelling of retained product releases.

###### 6. Producer product version

The product is the Producer plugin. Its public contract is what Hermes, the
operator and the receiving webhook depend on: the tool names and their input
schemas, the submitted payload and its receipt handling, the configuration and
credential inputs, the supported platform, and the member list of the bundle.

- The canonical source repository judges the increment and writes `version` in
  `plugin.yaml`. Importing it here is one change: the product files,
  `source-lock.json` and the tests that show the difference.
- The review of an import compares the new files with the public contract above.
  An increment that does not fit the actual difference is a blocker recorded in
  the owning Task and is corrected in the canonical source, not here.
- A release tag is the product version with a `v` prefix. One product version has
  at most one release tag.
- A change to documents, tests, CI or governance raises no product version.
- A change made only here to a product file keeps the imported version and gets
  no new release tag. The version alone does not identify a candidate or tag
  that contains such a change, so name the commit and the local digests in
  `source-lock.json` with it.
- When an approved handover makes this repository the canonical source, it judges
  the increment and writes the value itself. The decision that records the
  handover changes this section.
- An imported version, a tag and a GitHub Release do not show that Hermes loaded
  that version. The release runbook owns that observation.

The tags `v0.4.8-843`, `v0.4.9`, `v0.4.10` and `v0.4.11` were made before this
section and have no CHANGELOG entry. The commits of the first two carry the
product version `0.4.8`. All four keep their spelling and target, and they are
not a pattern for a new tag.

##### Exceptions

This policy records no exception. A version that cannot follow it is a
blocker recorded in the owning Task, not a local variant.

###### Approval and Review

Because this policy records no exception, it names no exception approver and
no review or withdrawal step.

#### Enforcement

##### Mechanisms

| Rule | Realized by |
| --- | --- |
| Grammar | The front matter schema and every reader of it (`scripts/lib/document_content.py`) |
| Adoption immutability | The Registry contract-adoption check, which pins each edition's digest |
| Release order and tag reuse | `scripts/setup/versioned-release.py`, which refuses an older version, an existing tag and a version already in the source CHANGELOG |
| Commit breaking markers | The Commitizen grammar in `.cz.toml` |
| Document version and `updated` moving together | [Documentation Protocol](0002-documentation-protocol.md) section 4 and the review its Review risk requires |

A rule this table does not list is confirmed by the review its Review risk requires until a
check realizes it. The owning Task records which checks ran on its candidate,
and a missing check is never reported as a pass.

###### Verification

Review each version change in a candidate against the increment table and the
object's declared public contract, and record the judgment and the checks run
in the owning Task.

##### Limits

A rule the Mechanisms table does not list has no automated check until one
realizes it (Mechanisms).

#### Ownership

##### Owner

The Governance Architect writes this policy. Each object's producer in the
Version objects table writes its version value. The review its Review risk requires
confirms the increment of each change.

##### Review Triggers

A change to this policy is governance maintenance under [SDLC](0006-sdlc.md).
The front matter `version` and `updated` fields identify the current revision.

###### Related Documents

- [SDLC](0006-sdlc.md)
- [Documentation Protocol](0002-documentation-protocol.md)
- [Git Workflow](0003-git-workflow.md)
- [CI/CD Workflow](0001-ci-cd-workflow.md)
- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)
