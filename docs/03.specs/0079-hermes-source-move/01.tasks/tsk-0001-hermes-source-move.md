---
title: "Execute the Hermes source move"
version: "1.2.4"
type: "sdlc/task"
status: "in-progress"
owner: "System Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0079-TSK-0001"
parent_ids: ["SPEC-0079-PLAN-0001"]
initial_authorization: "SPEC-0079-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute the Hermes source move

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU4 of [SPEC-0079-PLAN-0001](../plan.md).

##### Inputs and Authority

WU1 runs on branch `docs/canonical-hermes-source` from `main` (`7b86687`).

###### Ownership

User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec.

Earlier that day the user decided that this repository becomes the source, that the Attester moves with it, that the unused Publisher moves unchanged, that the newer prompt of A replaces the one here, and that the Attester, the Publisher and the prompt are licensed under MIT.

The approval of the Spec and Plan rests on two instructions of that day. The user approved the package of A after its text said that the approval opens a Spec here and the pull request that moves the files ([Package Approval](https://github.com/buenhyden/hy-home.docker/blob/a25cc96/docs/03.specs/0005-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md#package-approval)), and then ordered this pull request. It covers the pull requests of WU1 and WU3, not WU2, WU4 or the policy, form and dependency changes that the Plan marks. The user is asked before each merge, tag, installation and removal, which is narrower than the standing delegation in [Approval Boundaries](../../../00.workspace/04.quality/0001-approval-boundaries.md).

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The write scope of each work unit | [SPEC-0079-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0079 | draft -> approved | User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0079-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md |
| SPEC-0079-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0079-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md |
| SPEC-0079-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0079-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md |

#### Execution Log

##### Work Performed

1. **WU1:** Added ADR-0031 as a proposal, and this package. REQ-0002 now asks for one authoritative copy of each shared module and keeps the Attester apart from the plugin. The architecture description names the new owner and its disposition. ADR-0030 states that it describes the pin only until the files arrive.
2. **WU1, result:** Pull request 55 merged on 2026-12-23 as `0388b4d`.
3. **WU2, first step:** REQ-0002 moves from `draft` to `in-review`. REQ-0002 and AD-0001 no longer say that a draft authorizes no change of the source of truth; ADR-0031 alone states the handover. After the review, AC-0002, AC-0003 and the two quality requirements of REQ-0002 state what holds after the handover too. The user sees this wording before the approval.

User instruction received on 2026-12-23, after the user was shown the three points: approve REQ-0002, extend MIT to the candidate validator and the contract fixtures, and align the handover text of A. The user answered, in Korean, to record these three as approved and to make the pull request that accepts REQ-0002 and ADR-0031. It approves the status moves of REQ-0002 and ADR-0031 and the pull requests that carry them. It approves no merge of them, tag, installation or removal.

4. **WU2, second step:** Pull request 56 merged as `984aea3`. REQ-0002 moves from `in-review` to `approved` and ADR-0031 from `proposed` to `accepted`, both at version `1.0.0`. The text that called the decision a proposal is corrected.

User instruction received on 2026-12-23: the user was shown the final wording of NFR-0001, AC-0002 and AC-0003 of REQ-0002, and answered in Korean. In English: "Merge #1819 and plugin #56 into main each, and the PR that approves REQ-0002 with the wording above and accepts ADR-0031." The review had also changed NFR-0002, which the user was not shown then; the user sees that line before the merge of this pull request. It approves no merge of that pull request, tag, installation or removal.

5. **WU2, result:** Pull request 57 merged on 2026-12-23 as `5cd007d`.
6. **WU3:** Copied the files from commit `8de84e1` of A on branch `feat/hermes-source-move`. The Attester, the Publisher and the shared modules are in `producer/publisher/`, the installer and its lock in `producer/attester/`, and the Linux tests with their fixtures in `tests/application/attester/`. The build takes its 20 members from a fixed list in this repository, and `source-lock.json` has schema 2 with their size and hash only. The fetch from A, its test and the patch folder are gone. A Linux job installs the locked packages and runs the moved tests; it has no secret and reads only.

User instruction received on 2026-12-23: the user was shown the version rule for a release that changes only the Attester, the removal of one form exception and the three packages `cryptography`, `cffi` and `pycparser`, and answered in Korean. In English: "Merge plugin #57 into main, record the version policy change, the form exception removal and the addition of three external packages as approved, and work on the code move, but stop and report before the commit." It approves no commit, merge, tag, installation or removal.

User instruction received on 2026-12-23, after the report before the commit, in Korean. In English: "Correct the wording of REQ-0002 as above, then commit this change, push the branch `feat/hermes-source-move` and create a pull request in `hermes-producer-plugin`." The report proposed 9 own files of the plugin and 11 shared modules in place of 12 Producer-owned files. It approves no merge, tag, installation or removal.

User instruction received on 2026-12-23, after the hosted checks of `831326c` passed, in Korean. In English: "Merge the latest main into the branch of #61, add the record above and push, then merge into main of `hermes-producer-plugin` if all remote checks pass." It approves that merge. It approves no tag, installation or removal.

7. **WU3, result:** Pull request 61 merged on 2026-12-23 as `ce698a0`. This repository is the source from that commit.
8. **After WU3, before the tag:** Limited the page encodings and added the weekly audit of the locked packages, on branch `fix/page-encodings-and-audit`.

User instruction received on 2026-12-23, in Korean. In English: "Work on the changes 1 to 3 in both repositories, and stop and report before the commit." The three were the encoding limit in both repositories, the statement in A that the source moved, and the weekly watch of the three packages. It approves no commit, merge, tag, installation or removal.

9. **After WU3, result:** Pull request 63 merged on 2026-12-23 as `cb498a3`. The weekly security workflow ran by hand on that commit and passed, with the new audit.
10. **CodeQL results:** The analysis had run without an upload, so nobody could read its result. The repository variable `CODE_SCANNING_REQUIRED` is now `true`. The first uploaded analysis has 8 open alerts, none in `producer/` or `tests/application/`. By reading they are false positives or low risk: a version constant and synthetic baselines taken for secrets, and one pattern that reads files of this repository only. They stay open.
11. **WU4, preparation:** The release producer publishes the plugin bundle and the Attester archive beside the source archive, on branch `feat/release-two-components`. It refuses a version that `plugin.yaml` does not carry. Both component suites run on the commit to be tagged before the job that can write starts. The approved Plan named a separate read-only route for them; two read-only jobs in the release workflow replace it, because the release job can then depend on their result directly. The write scope of WU4 in the Plan grows by the files this needs.

User instruction received on 2026-12-23, in Korean. In English: "Set the repository variable `CODE_SCANNING_REQUIRED=true` in `hermes-producer-plugin`, run the weekly security check again and look at the CodeQL alerts, then work on the release tool change up to the commit." It approves the variable and that run. It approves no commit, merge, version, tag, installation or removal, and it did not name the policy text or the wider write scope that this work needs.

User instruction received on 2026-12-23, in Korean. In English: "I approve the four policy and structure documents, the work scope and the next version 0.5.0." The user had been shown the change of each document, the files added to WU4 and the reason for the version. It approves no commit, merge, tag, installation or removal.

User instruction received on 2026-12-23, in Korean. In English: "Commit this change (17 files), push the branch `feat/release-two-components` and create a pull request in `hermes-producer-plugin`." It approves no merge, tag, installation or removal.

###### Differences from A

These files differ from `8de84e1`. The frozen copy in A keeps its own bytes, except for a defect that is fixed in both places.

| File | Reason |
| --- | --- |
| `producer/hermes-plugin/tools.py` | The version here is kept. It adds the profile checks of the Windows server |
| `producer/publisher/source_check.py` and its test | After WU3: the limit to web encodings. A gets the same change to its copy |
| `producer/publisher/winfs.py` | The patch for the local Administrator alias is part of the module now |
| `producer/publisher/candidates.py`, `producer/publisher/outbox.py` | One Bandit marker each, for `exec` of a digest-checked file and for a compared `/tmp` path, and the new path of the validator in a comment |
| `producer/attester/install.py` | It reads the modules and the lock from their new folders. Its checks are unchanged |
| `producer/attester/requirements.lock` | Two comments name `requirements.in` instead of `pyproject.toml`. Packages and hashes are the same |
| Nine files in `tests/application/producer/windows/` | The later versions here are kept. `_bundle.py` changes too: it reads the shared modules from `producer/publisher/` |
| 24 test modules, `producer.py` and `install-check.sh` in `tests/application/attester/` | New paths, scan markers on public test values, and the cases below |
| `test_submission_prompt.py` and `run_linux_tests.py` in `tests/application/attester/` | New. The first holds the prompt cases of `test_deploy_scripts.py` of A; the second fails on an unexpected skip |

Of the 615 test functions of A, 544 are here, and four are new: one for the bundle list and three for the archive reader of `install.py`. The other 71 test the n8n workflow, the routes, the systemd units, the mail model, the operator scripts and the alert rules, which stay in A, or the retired Linux update script. Two cases compared a client timeout with the workflow of A; they now compare it with the 30 seconds of that workflow. The README of the Publisher folder and `pyproject.toml` stay in A.

A must keep or replace these checks before it removes its copy, because they read its own files:

- the client timeout against the execution limit of the workflow
- the Gateway timeout below that limit, no response or write timeout in Traefik, no `retryOnFail`, and no schedule node, all from `test_dispatch.py`
- the alert rules with their promtool cases; `test_metric_text_passes_promtool` here keeps only the metric text

At the merge of WU3 the bundle differed from tag `v0.4.11` in `winfs.py` only. The encoding limit adds `source_check.py`, and version 0.5.0 adds `plugin.yaml`.

##### Blockers and Decisions

- **End of use, 2026-12-24.** GitHub shows the release `v0.5.0`, published on 2026-12-23. On 2026-12-24 the user reported that the Attester was stopped and that A removed its collection code and install scripts. The user then ordered the record of the end in the README, ADR-0031 and REQ-0002, and a stop of the scheduled workflows and the Dependabot pull requests. The release and its tag stay. The acceptance decisions below are unchanged.
- PROD-ADR-0026 of A kept a file canonical there until its removal. Pull request 1819 of A merged on 2026-12-23 as `8de84e1`, and both records state the same handover now.
- ADR-0030 was a proposal and was never accepted, so ADR-0031 does not supersede it. WU3 rejects it, because the pin it proposed produced the drift, and removes it with the pin.
- REQ-0001 keeps its intake statement that the Attester is outside the project. REQ-0002 states the narrower current boundary: its source is inside, its operation is not.
- The license decision names the Attester, the Publisher and the prompt. ADR-0031 extends it to the candidate validator and the contract fixtures, and the user approved that extension on 2026-12-23.
- The first commit used SPEC-0078. `main` (`99130de`) had issued that number to another package and removed SPEC-0043, so this package became SPEC-0079 and dropped SPEC-0043 from the move scope.
- Version judgment under Versioning R13: the version policy goes to 7.0.0, because its rule on who owns the product version changes meaning. The form contract goes to 1.0.1, because it only drops an exception whose target is gone.
- The weekly deep security job on `main` now audits the lock of the Attester with `pip-audit` 2.9.0. It also runs when an earlier check of that job failed. It watches advisories only; no tool proposes newer versions.
- The policies [CI/CD Workflow](../../../00.workspace/03.process/0001-ci-cd-workflow.md), [Git Workflow](../../../00.workspace/03.process/0003-git-workflow.md) and the control plane description list the conditional jobs without `linux-attester`. Nothing they state is wrong, and the approval of the user does not cover them.
- REQ-0002 named 12 Producer-owned files. The user approved the correction to 9 own files of the plugin and 11 shared modules. Its meaning does not change, so it goes to 1.0.1 and stays approved.
- Medium security finding on `_charset` in `source_check.py`: a page could name any text encoding, and `punycode` takes quadratic time, 5 seconds for 320 KB of at most 2 MB. A hostile page could hold up signing, and the collection of the plugin, but not forge a signature or read a key. The installed Attester and plugin keep the old code until a new release is installed. Only the encodings of the web are used now, and every other name is read as UTF-8. The frozen copy in A gets the same change.
- Residual: the HTML parser needs up to 11 seconds for a hostile page of 2 MB on the host of A. That time grows about linearly, so it is accepted. The review also named long runs of combining marks in `unicodedata.normalize`; one million of them take 0.1 seconds with the Python of that host, so nothing was changed. The Python of the Windows server was not measured.
- Four approved policy or architecture texts change with the release producer: the CI/CD policy, which limited `windows-2022` to pull request jobs, the release rows of the Git policy and of the control plane description, and the enforcement cell of R16 in Versioning. The user approved them and the wider scope of WU4 on 2026-12-23. The CI/CD policy goes to 5.4.0: every earlier release input stays valid, and the new jobs and assets are additions.
- WU4 is in preparation. The product version is 0.5.0, approved by the user on 2026-12-23: the release adds the Attester as a second component and breaks the lock form of the bundle tools, which raises MINOR in the 0.y.z range under Versioning section 3.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | review | The changed documents of WU1, compared with the package and the workload of A | Independent reviewer, read-only | review | n/a | PASS | The first verdict was request-changes, with two high findings. The reviewer then confirmed both closed and nothing that blocks the pull request, and named six smaller defects of the Plan. All six are corrected; the author alone checked those last corrections | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | The 128 contract modules that read a changed kind of document | Linux, Python 3.12 | `xargs -a modules.txt -P 4 -I{} python3 -m unittest {}` | 0 | PASS | 127 modules passed in one run. `test_docs_build` failed first and passed after the correction | true | EVD-0003 |
| EVD-0003 | AC-0001 | WU1 | automated | `test_docs_build`, first run | Linux, Python 3.12 | `python3 -m unittest tests.template_contract.workspace.test_docs_build` | 1 | FAIL | A subsection of this Task held no content | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | The staged WU1 change before this row was written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All 26 members passed | true | EVD-0003 |
| EVD-0005 | AC-0001 | WU1 | automated | WU1 merged with `main` (`99130de`), first run | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base origin/main --stage author` | 1 | FAIL | `lifecycle-transitions` refused five documents whose version was not raised | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | The same merged state with the five versions raised, before these two rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base origin/main --stage author` | 0 | PASS | All 26 members passed | true | EVD-0005 |
| EVD-0007 | AC-0001 | WU1 | automated | Six contract modules that read the merged documents, before the versions were raised | Linux, Python 3.12 | `python3 -m unittest <module>` | 0 | PASS | Architecture, Spec package, negative fixture, rename event, topology and docs build modules | true | none |
| EVD-0008 | AC-0001 | WU2 | automated | The first step of WU2, first text | Linux, Python 3.12 | `python3 scripts/validation/readiness.py doc-readiness` | 1 | FAIL | This Task quoted the user in Korean inside English prose | true | none |
| EVD-0009 | AC-0001 | WU2 | review | The first step of WU2, first text | Independent reviewer, read-only | review | n/a | PASS | Nothing false or beyond authority. Three criteria of REQ-0002 had to change before its approval, and five smaller points. All of those in this repository are corrected; only the author checked the corrections | true | none |
| EVD-0010 | AC-0001 | WU2 | automated | The corrected text, before these four rows were written | Linux, Python 3.12 | `python3 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Readiness validation passed | true | EVD-0008 |
| EVD-0011 | AC-0001 | WU2 | automated | The corrected text, before these four rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All six selected members passed. The architecture, Spec package and docs build contract modules also passed | true | none |
| EVD-0012 | AC-0001 | WU2 | automated | The second step of WU2, before its review | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All six selected members passed. Readiness and the architecture, Spec package and docs build contract modules also passed | true | none |
| EVD-0013 | AC-0001 | WU2 | review | The second step of WU2 | Independent reviewer, read-only | review | n/a | PASS | Nothing blocks the pull request, and all earlier points are closed. Five small points are corrected; only the author checked the corrections | true | none |
| EVD-0014 | AC-0003 | WU3 | automated | The first text of WU3, moved code of the Publisher | Bandit 1.9.4, Python 3.12 | `bandit -c bandit.yaml -r producer tests/application *.py -ll -ii` | 1 | FAIL | B102 in `candidates.py` and B108 in `outbox.py` | true | none |
| EVD-0015 | AC-0002 | WU3 | review | The first text of WU3 | Independent reviewer, read-only | review | n/a | FAIL | Verdict request-changes: the Bandit result, missing evidence and wrong statements in this Task, the README and the runbook. No logic defect in the changed code. All points are corrected except the statement on 12 files in REQ-0002, which needs the user | true | none |
| EVD-0016 | AC-0003 | WU3 | review | Security review of the first text of WU3 | Independent security reviewer, read-only | review | n/a | PASS | No critical or high finding and no real secret. The Bandit result, the form check of the Linux job, the tests of the archive reader and the markers are corrected. The advisory watch stays open, and `jsonschema` in the test job has a version but no hash | true | none |
| EVD-0017 | AC-0003 | WU3 | automated | The corrected code | Bandit 1.9.4, Python 3.12 | `bandit -c bandit.yaml -r producer scripts *.py -ll -ii` | 0 | PASS | No finding of medium or higher; no file skipped | true | EVD-0014 |
| EVD-0018 | AC-0003 | WU3 | automated | The corrected code, with a checkout of blog-data at `main` | Linux, Python 3.12, locked packages | `python scripts/qa/run-producer-tests.py --tier attester` | 0 | PASS | 548 tests, none skipped | true | none |
| EVD-0019 | AC-0002 | WU3 | automated | The corrected code | Linux, Python 3.12 | `python3 -m unittest test_build_review_bundle test_verify_review_bundle test_reuse_licensing` | 0 | PASS | 14 tests | true | none |
| EVD-0020 | AC-0003 | WU3 | automated | A disposable copy of the first text of WU3, which differs from the corrected one only in comments of `install.py`, `candidates.py` and `outbox.py` | Container `uv:python3.12-bookworm-slim` | `bash tests/application/attester/install-check.sh` | 0 | PASS | Both roles installed; every case passed | true | none |
| EVD-0021 | AC-0003 | WU3 | automated | Windows suites | Hosted `windows-2022` | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py` | n/a | NOT_RUN | They run in the hosted job of the pull request | true | none |
| EVD-0022 | AC-0002 | WU3 | review | The corrected WU3 change | The same independent reviewer, read-only | review | n/a | PASS | Every point of EVD-0015 is closed except the wording of REQ-0002, which the user decides. Five small new points and one missing record are corrected; only the author checked those | true | EVD-0015 |
| EVD-0023 | AC-0002 | WU3 | automated | The 87 files that came from `8de84e1` of A, compared by content | Linux, Python 3.12, script outside the repository | `python3 cmp.py` | 0 | PASS | 46 files are equal and 41 differ, all named under Differences from A. Of the 20 bundle members only `winfs.py` differs from tag `v0.4.11` | true | none |
| EVD-0024 | AC-0002 | WU3 | automated | Two builds of the corrected source | Linux, Python 3.12 | `python3 -B build_review_bundle.py --out <new file>` | 0 | PASS | Both ZIP files have the same SHA-256, which starts with `95e7cae5d1170845829f` | true | none |
| EVD-0025 | AC-0003 | WU3 | automated | The corrected WU3 change | Gitleaks, detect-secrets and Bandit 1.9.4 | `bash scripts/qa/validate-security.sh` | 0 | PASS | Secret scan and Bandit passed for all their targets | true | none |
| EVD-0026 | AC-0005 | WU3 | automated | The corrected WU3 change, with the checkout of A hidden | Linux, Python 3.12, bubblewrap with an empty folder in place of A | `python -B -m unittest discover -s tests/application/attester` | 0 | PASS | 548 tests, one skipped, because the sandbox maps no second group. EVD-0018 ran that test | true | none |
| EVD-0027 | AC-0005 | WU3 | automated | The same state, with the checkout of A hidden | Linux, Python 3.12, bubblewrap with an empty folder in place of A | `python3 -B build_review_bundle.py --out <new file>` | 0 | PASS | The same SHA-256 as EVD-0024 | true | none |
| EVD-0028 | AC-0002 | WU3 | automated | The 226 contract test modules on the corrected WU3 change, first full run | Linux, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 1 | FAIL | 224 modules passed. The shell linter did not cover `tests/application/attester/`, and a rename test needed a decision that is still proposed | true | none |
| EVD-0029 | AC-0002 | WU3 | automated | The 226 contract test modules after those two corrections, second full run beside the changed profile | Linux, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 1 | FAIL | 225 modules passed. `test_execution_resources` did not stop a real systemd unit in time in one cleanup. This change does not touch that code or its test, and the module passed in the first full run | true | none |
| EVD-0030 | AC-0002 | WU3 | automated | The three modules that failed in either full run, after the second run | Linux, Python 3.12 | `python3 -m unittest tests.template_contract.lifecycle.test_lifecycle_rename_events tests.template_contract.profiles.test_shell_lint_corpus tests.template_contract.runtime.test_execution_resources` | 0 | PASS | All passed. `test_execution_resources` alone also passed three times before. No single full run passed all 226 modules | true | EVD-0028; EVD-0029 |
| EVD-0031 | AC-0002 | WU3 | automated | The WU3 change before the last three rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All 26 members passed | true | none |
| EVD-0032 | AC-0003 | WU3 | automated | Commit `831326c`, pull request 61 | Hosted `windows-2022`, workflow run 51338840451 | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py` | 0 | PASS | `windows-producer` passed. `windows-portability` and `linux-attester` of the same run passed too | true | EVD-0021 |
| EVD-0033 | AC-0003 | WU3 | automated | `ce698a0` with the new encoding test only | Linux, Python 3.12 | `python -B -m unittest test_source_check` | 1 | FAIL | The test shows that a page can choose `punycode` | true | none |
| EVD-0034 | AC-0003 | WU3 | automated | The encoding limit | Linux, Python 3.12 | `python -B -m unittest test_source_check` | 0 | PASS | 26 tests | true | EVD-0033 |
| EVD-0035 | AC-0003 | WU3 | automated | `producer/attester/requirements.lock` | pip-audit 2.9.0, Python 3.12 | `pip-audit --strict --require-hashes --disable-pip -r producer/attester/requirements.lock` | 0 | PASS | No known vulnerability on 2026-12-23. The weekly job itself has not run yet | true | none |
| EVD-0036 | AC-0003 | WU3 | review | The encoding limit and the weekly audit | Independent security reviewer, read-only | review | n/a | PASS | The limit is correct. The points on this Task, on three missing encodings and on `--strict` are corrected; only the author checked those. The timing it asked for showed no second slow path on Linux | true | none |
| EVD-0037 | AC-0003 | WU3 | automated | The corrected encoding limit, with a checkout of blog-data at `main` | Linux, Python 3.12, locked packages | `python scripts/qa/run-producer-tests.py --tier attester` | 0 | PASS | 549 tests, none skipped | true | none |
| EVD-0038 | AC-0003 | WU3 | automated | The same change, before the last three rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All selected members passed. An earlier run failed on one missing lint mark | true | none |
| EVD-0039 | AC-0003 | WU3 | automated | `cb498a3`, workflow run 51350421968 | Hosted `ubuntu-24.04`, `ci-security.yml` by dispatch | `pip-audit --strict --require-hashes --disable-pip -r producer/attester/requirements.lock` | 0 | PASS | No known vulnerability; the other jobs of the run passed too | true | none |
| EVD-0040 | AC-0004 | WU4 | review | The first text of the release change | Independent security reviewer, read-only | review | n/a | PASS | No critical or high finding and no path that publishes without both suites. The points on the cache of the writing job, the call of the version check, the token of child tools, workflow-level settings and the texts are corrected; only the author checked those | true | none |
| EVD-0041 | AC-0004 | WU4 | automated | The corrected release change, before the last four rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All selected members passed. The first run failed on duplicate job names and the length limit of the script | true | none |
| EVD-0042 | AC-0004 | WU4 | automated | The same text, all 226 contract test modules in one run | Linux, Python 3.12 | `xargs -a modules.txt -P 4 -I{} python3 -m unittest {}` | 0 | PASS | All 226 modules passed | true | none |
| EVD-0043 | AC-0004 | WU4 | automated | A disposable clone with the change committed, version 0.4.11 | Linux, Python 3.12, script outside the repository | `python3 dry.py` | 0 | PASS | The checks before a publication passed, two builds of both components were equal and the tree stayed clean. Nothing was sent to GitHub | true | none |
| EVD-0044 | AC-0004 | WU4 | automated | A real publication | Hosted `release.yml` | `python3 scripts/setup/versioned-release.py publish` | n/a | NOT_RUN | It needs the approval of the tag | true | none |
| EVD-0045 | AC-0004 | WU4 | automated | The same change with version 0.5.0 | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All selected members passed. The Attester suite (549 tests), the security script and the tests of the bundle and the release producer passed too | true | none |

##### Resolution Links

EVD-0002 and EVD-0004 resolve EVD-0003, EVD-0006 resolves EVD-0005, EVD-0010 resolves EVD-0008, and EVD-0017 resolves EVD-0014. EVD-0022 resolves EVD-0015, and EVD-0030 resolves EVD-0028 and EVD-0029. EVD-0032 resolves EVD-0021, and EVD-0034 resolves EVD-0033. The other rows record no earlier failure.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0002; EVD-0004; EVD-0006; EVD-0007; EVD-0009; EVD-0010; EVD-0011; EVD-0012; EVD-0013 | Waits for the final approval of the user | none | System Architect | none |
| AC-0002 | undecided | pending | EVD-0015; EVD-0019; EVD-0022; EVD-0023; EVD-0024; EVD-0028; EVD-0029; EVD-0030; EVD-0031 | Waits for the final approval of the user | none | Developer | none |
| AC-0003 | undecided | pending | EVD-0014; EVD-0016; EVD-0017; EVD-0018; EVD-0020; EVD-0021; EVD-0025; EVD-0032; EVD-0033; EVD-0034; EVD-0035; EVD-0036; EVD-0037; EVD-0038; EVD-0039 | Waits for WU4 | none | Developer | none |
| AC-0004 | undecided | pending | EVD-0040; EVD-0041; EVD-0042; EVD-0043; EVD-0044; EVD-0045 | Waits for the tag | none | Platform Engineer | none |
| AC-0005 | undecided | pending | EVD-0026; EVD-0027 | Waits for the final approval of the user | none | Developer | none |

##### Remaining Conditions

WU4 and the final approval of the user.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | This repository becomes the canonical Hermes source at the handover | `docs/02.architecture/02.decisions/0031-canonical-hermes-source.md` | Decision | `5cd007d` | none | Pending | none | none |
| PROM-0002 | This repository judges the product version | `docs/00.workspace/03.process/0009-versioning.md` | Section 6 | `ce698a0` | yes | Pending | none | none |

##### Next Owner

The user decides on the merge of the release change after the hosted checks pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Hermes source move plan](../plan.md) | Direct parent Plan. |
