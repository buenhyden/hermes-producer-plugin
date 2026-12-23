---
title: "Hermes source move plan"
version: "1.3.0"
type: "sdlc/plan"
status: "approved"
owner: "System Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0079-PLAN-0001"
parent_ids: ["SPEC-0079"]
initial_authorization: "SPEC-0079-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Hermes source move plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

The decision is proposed first and accepted next, the files arrive in one change, and a tag follows after its own approval.

##### Constraints

- The handover of [ADR-0031](../../02.architecture/02.decisions/0031-canonical-hermes-source.md) is the merge of WU3.
- The submission contract, the signature and the 20 bundle members do not change.
- No operational key, token or real report enters this repository. The published synthetic vectors may.
- The hosted Linux job gets no secret and only `contents: read`.

###### Risks and Mitigations

| Risk | Mitigation |
| --- | --- |
| A change in A during the copy is lost | WU3 names one commit of A, and A freezes the workload until its removal |
| The Attester code widens the authority of the plugin | WU3 replaces the count check of the bundle with a fixed list of names and a negative test, and gets a security review |
| A moved test needs a file that stays in A | WU3 copies the fixture with its hash or adapts the test, and records which |
| A installs a release as root | WU4 publishes the SHA-256 of both archives, and A pins commit and hash |

###### Escalation

Stop and report an unexplained difference, a failing moved test or a need to change the submission contract or the signature.

#### Dependencies

##### Prerequisites

WU1 runs on branch `docs/canonical-hermes-source` from `main` (`7b86687`).

User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec.

The user approved the matching package in A, SPEC-0005, on the same day. Its Task records that the approval covers a Spec here and the pull request that moves the files, and asks for each merge, tag, installation and removal separately.

##### Shared Resources

`source-lock.json`, `build_review_bundle.py`, `tests/application/producer/**`, `REUSE.toml` and the hosted workflow. WU3 is their only writer.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Record the decision and this package | none | System Architect | `docs/01.requirements/0002-producer-local-adoption.md`, `docs/02.architecture/**`, `docs/03.specs/**`, `docs/99.templates/registry.json` (issued numbers) | AC-0001 | V-001 |
| WU2 | Accept the decision with a current adopter | WU1 | System Architect | `docs/01.requirements/0002-producer-local-adoption.md`, `docs/01.requirements/README.md`, `docs/02.architecture/**`, this package | AC-0001 | V-001 |
| WU3 | Bring the files, end the pin and test on both systems | WU2 | Developer | The paths under Move scope | AC-0002; AC-0003; AC-0005 | V-002; V-003; V-005 |
| WU4 | Publish one tag with both components | WU3 | Platform Engineer | The product version, `scripts/setup/versioned-release.py`, `.github/workflows/**`, `scripts/validation/workflow_roles.py`, `scripts/validation/workflow_shape.py`, their tests, `.github/repository-surface.md`, `scripts/README.md`, `CHANGELOG.md`, and the release text of `0001-ci-cd-workflow.md`, `0003-git-workflow.md` and `0009-versioning.md` in `docs/00.workspace/03.process/` and of the control plane description | AC-0004 | V-004 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md) |
| WU2 | [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md) |
| WU3 | [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md) |
| WU4 | [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md) |

###### Move scope

Target layout: the shared, Attester and Publisher modules join `producer/publisher/`, without their README; `install.py` and `requirements.lock` go to `producer/attester/`, with a `requirements.in` that takes the dependency range of the `pyproject.toml` of A; the Linux tests, their fixtures and the candidate validator go to `tests/application/attester/`. The plugin and its Windows tests stay where they are. No `pyproject.toml` arrives, because `scripts/lib/stack_discovery.py` would read it as an active application and start that lane.

| Paths | Change |
| --- | --- |
| `producer/**`, `prompt/**`, `tests/application/**` | The files arrive. The newer prompt replaces the present one, and the `winfs` patch is folded into its module |
| `source-lock.json`, `build_review_bundle.py`, `verify_review_bundle.py`, `verify_installed_producer.py`, `install_producer_windows.py`, the root `test_*.py` | No source from A; a fixed list of the 20 members |
| `tests/application/producer/prepare_ci_shared.py`, `scripts/validation/workflow_phase.py`, `.github/workflows/**`, `scripts/qa/**` | The fetch from A and its fixed workflow step end. A Linux job joins `pr-scope`, and the `needs` and the result check of `ci-result` |
| `scripts/lib/detect_secrets_policy.py`, `.ruff.toml` | Pins that follow the changed lock; exceptions bound to the hash, line and value of five files, not to a path |
| `scripts/validation/workflow_shape.py`, `scripts/validation/validation_impact.py`, `scripts/validation/profiles.py`, `scripts/AGENTS.md`, `scripts/README.md`, `tests/README.md` | The new test folder and job, and the way to refresh the lock |
| `REUSE.toml`, `test_reuse_licensing.py` | MIT marks for what moves, and the end of the statement that the prompt is not MIT-licensed |
| `.github/CODEOWNERS`, `.github/labeler.yml`, `.github/PULL_REQUEST_TEMPLATE.md` | The new paths and the new rule for product files |
| `docs/00.workspace/03.process/0009-versioning.md`, `docs/99.templates/01.contracts/architecture-archive-contract.json`, `docs/99.templates/registry.json`, `scripts/lib/registry_role_graphs.py` | The version rule for two components in R15 to R17, the object table and section 6; edition 1.0.1 of the contract without the exception that names ADR-0030, its adoption record, the derived view in `docs/99.templates/README.md` and its pin in `scripts/lib/registry_role_graphs.py` |
| `README.md`, `CONTRIBUTING.md`, `.github/repository-surface.md`, `docs/02.architecture/**`, `docs/01.requirements/0002-producer-local-adoption.md`, `docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md`, `tests/template_contract/**` | Text and tests that name the pin, ADR-0030 or A as the source |

Changing the two files under `docs/00.workspace/` and `docs/99.templates/` and adding the dependencies need approval under [Approval Boundaries](../../00.workspace/04.quality/0001-approval-boundaries.md) R1 and R4. The user gave it on 2026-12-23; the Task holds the instruction.

##### Dependency Edges

- **WU2** moves REQ-0002 from `draft` through `in-review` to `approved`, or AD-0001 to `active`, and then ADR-0031 to `accepted`. It takes two pull requests, because each move is one registered step and this repository allows only squash merges: the first moves REQ-0002 to `in-review` and corrects the text of both documents, and the second moves REQ-0002 to `approved` and ADR-0031 to `accepted`. The second waits until A states the same handover as ADR-0031 on its `main`. It also sets the version `1.0.0` of both, points ADR-0031 at the corrected text of A, and changes the words in ADR-0031, AD-0001 and the Task that call the decision a proposal.
- **WU3** starts only after WU2.
  - The candidate validator is copied byte for byte, because `candidates.py` fixes its hash.
  - These tests of A read files that stay there and are adapted: `test_dispatch` (also the Traefik files), `test_research_report_plugin`, the prompt cases of `test_deploy_scripts`, `test_plugin_bundle`, `test_release_roles`, `test_evidence`, `test_staging` and `install-check.sh`.
  - `install.py` accepts only an uncompressed `git archive` with the commit in its header, strips the workload path of A and expects the modules and the lock below one folder. WU3 adapts it, `install-check.sh` and `test_release_roles` to the new layout and keeps the commit check.
  - ADR-0030 gets its rejection reason and leaves the folder.
- **WU4** starts only after the user approves the tag. The release producer builds one gzip archive and refuses other assets, so WU4 extends it to the plugin bundle, the Attester archive that `install.py` accepts and their SHA-256. `workflow_roles.py` allows one release job, which can write, so both suites run in two read-only jobs of the same workflow, and the release job starts only after they pass. Nothing else merges into `main` between the merge of the release notes and the publication, because the producer requires `main` to stay at that commit.

###### Change and Rollback

Revert each work unit through a new PR. A keeps its frozen copy until it removes the files, so a revert before that changes nothing on a server and makes A canonical again.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | One copy of each file | Git trees of both repositories | Bytes, not behavior | WU3 | V-002 |
| CHK-003 | Every moved test runs on its system | Hosted jobs | No real submission or signature | WU3, WU4 | V-003 |
| CHK-004 | The tag is reproducible and explained | Release files | No installation | WU4 | V-004 |
| CHK-005 | The build and the tests need no file of A | Offline build and test run | Local and hosted | WU3 | V-005 |

##### Selected Checks

Every member of `bash scripts/ws.sh validate --profile changed --base HEAD`. For WU3 also every moved test on its system and `bash scripts/qa/validate-security.sh`. For WU4 also a deep security scan of `main` before the tag, and both test suites on the commit to be tagged, because a published tag is never moved.

##### Evidence Plan

Record commands and results in [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md). WU1 and WU2 get an independent review. WU3 and WU4 also get a security review, because they bring and release a signing program.

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | System Architect | [Keep the canonical Hermes source here](../../02.architecture/02.decisions/0031-canonical-hermes-source.md) | none | V-001 | [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md) |
| PROM-0002 | AC-0002 | Governance Architect | [Versioning](../../00.workspace/03.process/0009-versioning.md) | yes | V-002 | [SPEC-0079-TSK-0001](01.tasks/tsk-0001-hermes-source-move.md) |

###### Durable Meaning

ADR-0031 owns where the source lives, and Versioning owns who judges the product version. This package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Move the Hermes source here](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Move the Hermes source here](spec.md) | Direct parent Spec. |

### 외부 근거

- [Hermes Source Move Plan of hy-home.docker](https://github.com/buenhyden/hy-home.docker/blob/a25cc96/docs/03.specs/0005-hermes-source-move/plan.md)
- Stage 99 Document Registry (`docs/99.templates/registry.json`)
