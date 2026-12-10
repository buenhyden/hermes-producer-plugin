---
title: "Qualify the pinned Producer local import"
version: "0.1.25"
type: "sdlc/task"
status: "draft"
owner: "Developer"
updated: "2026-12-10"
layer: "specs"
artifact_id: "SPEC-0043-TSK-0001"
parent_ids: ["SPEC-0043-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "draft"
---

# Qualify the pinned Producer local import

## 문서 개요

### 목적과 독자

This document helps maintainers and reviewers distinguish evidence about the local Producer candidate from the approvals required for production.

### 책임과 적용 범위

The Developer owns the listed review scope for the local hermes-producer-plugin candidate. This document does not grant operational authority.

## 내용 계약

### 입력과 전제

Use the pinned Rev 16 inputs and existing evidence. Read the linked records alongside the execution evidence.

### 본문과 규칙

#### Scope

##### Objective and Parent

Bind the governing documents, bytes and verification for the pinned Producer local intake. Production execution is separate.

##### Inputs and Authority

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Pinned local intake and Producer regression verification | Rev 16 |
| Plan authority and execution scope | Import into the designated D: checkout; run tests from C: scratch. Publication, cutover and operation have separate requirements. | [Research Producer local adoption plan](../plan.md) |
| Fixed source | 15 intake files and eight build inputs | Attachments 634 and 632 |

###### Ownership

The Developer records isolated intake evidence. The owner checks scope and records the review required by Quality Standards; a one-person project may use its owner-review route. Production execution requires a separately authorized operator.

#### Execution Log

##### Work Performed

Applied the 57-path D: initialization (630), then imported the 32 pinned Rev 16 paths after creating a separate protected backup (668–669). Run 454 recorded three builder tests, two ZIPs with a 19-member comparison, 17 `source_fetch` tests and five synthetic ingest tests. Producer product tests now live in `tests/application/producer/`, apart from template contract tests.

##### Blockers and Decisions

The public Producer repository uses the standard GitHub-hosted `ubuntu-24.04` runner rather than requiring separately registered runners. The change preserves PR and protected-job triggers, references, timeouts and token permissions. Risk: a different VM image can expose an undeclared tool or runtime dependency; require actual CI on the reviewed PR head. This change does not grant permission to publish source or operate a production deployment.

The initial Windows `fcntl` import failure predates the portability fix. The pinned intake and the final inputs after test migration are separate records. The user confirmed that the existing Producer files may be included in the PR and merged. This confirmation does not establish redistribution rights for the eight external shared inputs, MIT licensing, or A/B operational handover.

The user identified this as a one-person project and requested removal of
excessive governance. The Governance Architect owns the bounded correction to
Role Activation and Quality Standards; Platform Engineer owns its completion
check and QA Inspector its tests. The completion check previously rejected the
documented owner-review alternative. The revised route accepts an explicit
owner-review record for medium and high risk without claiming a second person;
the owner still performs the review and owns acceptance. Revert the policy and
checker together if the route is withdrawn. No owner review was recorded at
that point.
After PR head `4310b38`, the user reported that owner review was complete. This records
the reported review completion only; the verdict and acceptance are not yet
specified by that statement. The later owner response reported the review PASS;
EVD-0010 records that response for the then-current head `236a424`. It is one
owner review, not a second-person review or a grant of shared-input rights.
After that review, the user confirmed that permission had been secured to
modify and redistribute all eight shared files identified in `source-lock.json`.
This is the owner's confirmation of the requested scope; it does not identify
a license, the rights holders, additional terms, or operational acceptance.
The follow-up governance audit found two conflicting descriptions: generated
release proof named a separate reviewer despite the solo-owner review route,
and environment readiness required GitHub environment reviewers despite the
CI/CD rule allowing equivalent explicit human approval. Git Workflow and
Environment Readiness now refer to their owning review and deployment rules;
the provenance check and deployment authorization remain required. Roll back
these document amendments together if the one-person route is withdrawn.
The user requested right-sized validation for this workspace. The previous
three-document governance commit selected 22 commit checks. Its Git workflow
and environment-readiness inputs now have an explicit derived-workspace commit
mapping retaining document, lifecycle, link, router, readiness, path, Markdown
and staged-style checks. Unknown policies, deleted mapped policies, code,
registry changes, authoring and PR stages keep their earlier conservative
routes. The regression first observed the old full fallback; revert the mapping,
its test and the Git Workflow amendment together if its consumers change.
The inventory records why the single impact selector exceeds 800 lines: its
candidate identity, Git inventory and stage selection share one boundary.
The mapped and conservative cases passed on Linux and Windows. A broader
Windows run exposed two test-only assumptions about WSL `bash` and `python3`;
using Git Bash path conversion and the active Python made both cases pass.
Linux reran the 23 impact and PR-guard tests successfully. The mapped commit
does not classify authority changes as ordinary or alter hosted PR selection.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU1 | automated | Pinned ZIP 634 and eight shared files | Native Windows Python, isolated C: | `python3 -B candidate/test_build_review_bundle.py` | 0 | PASS | t_62c01184 attachment 637 | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | Pinned ZIP 634 and synthetic doubles 638 | Native Windows Python, test audit hook | `python3 -I -B test_ingest_synthetic.py` | 0 | PASS | t_62c01184 attachments 637 and 638 (five synthetic cases only) | false | none |
| EVD-0003 | AC-0001 | WU1 | automated | Full v3 and NTFS restore scope for the run 454 candidate | Native Windows | Full regression not executed in that run | n/a | NOT_RUN | Run 454 record | true | none |
| EVD-0004 | AC-0003 | WU1 | review | 32 pinned paths: 10 replaced and 22 added | Native Windows NTFS; reviewed v5 file, Git and protected-backup evidence | review | n/a | PASS | t_62c01184 attachments 668 and 669 | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | Byte-exact copy of 30 D: product and test inputs, eight pinned shared files from A | Native Windows Python 3.14.9, isolated C: | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py --shared-dir "$shared" --scratch "$scratch" --git-usr-bin "$git_usr_bin"` | 0 | PASS | product-native-final.log: same 109 unique tests, no failures, errors or skips | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | Current checkout and eight SHA-256-verified shared files from locked source commit | Native Windows Python 3.12.10, isolated temporary directory | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py --shared-dir "$shared" --scratch "$scratch" --git-usr-bin "$git_usr_bin"` | 1 | FAIL | Current validation session: one of 109 tests failed | true | none |
| EVD-0007 | AC-0001 | WU1 | automated | Same checkout and verified shared files as EVD-0006 | Native Windows Python 3.13.12, isolated temporary directory | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py --shared-dir "$shared" --scratch "$scratch" --git-usr-bin "$git_usr_bin"` | 0 | PASS | Current validation session: 109 tests, no failures, errors or skips | true | none |
| EVD-0008 | AC-0001 | WU1 | automated | Pinned original inputs, separately pinned local metrics permission fix, and verified shared files | Native Windows Python 3.12.10, isolated temporary directory | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py --shared-dir "$shared" --scratch "$scratch" --git-usr-bin "$git_usr_bin"` | 0 | PASS | Current validation session: 109 tests, no failures, errors or skips | true | EVD-0006 |
| EVD-0009 | AC-0001 | WU1 | automated | Same local fix and verified shared files as EVD-0008 | Native Windows Python 3.13.12, isolated temporary directory | `python -I -B -X utf8 tests/application/producer/run_windows_bundle_tests.py --shared-dir "$shared" --scratch "$scratch" --git-usr-bin "$git_usr_bin"` | 0 | PASS | Current validation session: 109 tests, no failures, errors or skips | true | none |
| EVD-0010 | AC-0002 | WU1 | review | PR head `236a424` | buenhyden; solo_owner_review=performed | review | n/a | PASS | Owner response in the current session | true | none |
| EVD-0011 | AC-0002 | WU1 | review | PR head `afeba9d`, including subsequent changes since `236a424` and retirement of isolated validation commands | buenhyden; solo_owner_review=performed | review | n/a | PASS | Owner response in the current session | true | none |
| EVD-0012 | AC-0003 | WU1 | review | PR head `819c202`, MIT and operational handover documentation | buenhyden; solo_owner_review=performed | review | n/a | PASS | Owner response in the current session | true | none |

##### Resolution Links

EVD-0005 covers the isolated flat package. EVD-0002 and EVD-0005 do not establish production loading, durable writes to the live Gateway, delivery or rollback of a production installation. Keep EVD-0003 as the historical run record.
EVD-0006 records the original Python 3.12 failure: `os.fchmod` is unavailable
and the metrics textfile was not written. EVD-0008 verifies the local fix on
Python 3.12. The lock retains the original `tools.py` hash and size alongside
the separate hash and size for the local compatibility change.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0002; EVD-0003; EVD-0005 | Native product regression passed; final disposition pending | none | Developer | none |
| AC-0002 | undecided | pending | EVD-0001; EVD-0010; EVD-0011 | Owner review and hosted checks passed for `afeba9d`; this evidence-record update still requires its own checks | none | Developer | none |
| AC-0003 | undecided | pending | EVD-0004; EVD-0012 | Owner confirmed MIT and modification/redistribution permission for eight shared inputs, reported handover complete and reviewed the record; deployment evidence and final disposition remain pending | none | Delivery Lead | none |

##### Remaining Conditions

Final-input repository verification remains open. The owner confirmed the eight
shared inputs are MIT licensed and reported operational handover complete.
That response supplies neither a copyright notice nor evidence of an actual
installation, load, A/B ACK or rollback; no live rollback of D: was run.
The handover follow-up checked the pinned source commit's root `LICENSE`,
`LICENSE.md`, `LICENSE.txt`, and workload `LICENSE` paths; none was found.
The root, workload and publisher READMEs and first 25 lines of each shared file
showed no license notice. This limited search does not establish the absence
of other terms. After this search the owner confirmed MIT for the eight shared
files and reported handover complete. The runbook records these confirmations
without treating them as proof of production execution.

On 2026-12-10, native Windows Git Bash `bash scripts/ws.sh validate` exited 0;
the secret scan passed for 791 repository files. Template distribution was
not applicable in this derived workspace and was not run. The Windows managed
environment installation and process-job contract suite passed 21 tests. The
separately installed Node and ShellCheck tools are outside the managed Python
environment's protected boundary. Hosted PR checks and independent review
remain pending on the final committed input.
The first hosted PR validation rejected reused ADR-0029 and SPEC-0042 identities;
the new Producer records use ADR-0030 and SPEC-0043 instead. Hosted validation
must be rerun on the corrected commit.
The first hosted Windows Producer run on Python 3.12 failed with 39 errors and
6 failures, primarily `unsafe_directory`, although the local 109-test suite
passed. A focused private-directory ACL diagnostic was added; the expanded
110-test suite passed locally on Windows Python 3.12. The hosted ACL cause and
the corrected PR-head result remain open.
The second hosted PR run exposed a detached-HEAD identity-history defect and
an intermittent Windows toolset ACL verification failure. The history query now
includes HEAD and has a detached-HEAD regression; Windows ACL failure output
retains its boolean inspection result for diagnosis without relaxing policy.
The local Windows identity-history suite ran 27 tests with two test-environment
errors: deleting a read-only Git object and creating a merge without a configured
Git identity. The focused detached-HEAD and gap-reuse tests both passed.
On PR head `496fe87`, hosted Linux PR validation passed, while the Windows
Python 3.12 Producer suite failed with 39 errors and 7 failures. The added ACL
diagnostic reported `access granted to LA`: the pinned shared ACL policy does
not resolve the local Administrator SDDL alias to the runner's account SID.
The Windows job remains blocking until the final PR head passes. The local
review bundle now resolves `LA` with the Windows SID parser before applying
the existing ACL policy. The lock records the unmodified shared source, the
separate patch, and the assembled bytes independently. Local Windows Python
3.12 and 3.13 each passed the expanded 111-test suite. Hosted CI on PR head
`79269b1` passed, including Windows Python 3.12 and 3.13. Independent review
and rights for redistribution of shared inputs remain outstanding.
The Windows document-only commit-stage validation passed its selected checks
but failed twice while removing its temporary candidate directory with WinError
32. Investigate the remaining handle before committing this evidence update;
do not treat either run as a successful commit-stage validation. A bounded
retry handles transient sharing violations and fails if the handle persists.
The remaining handle belonged to the snapshot's cached `git cat-file` process;
closing that checker before cleanup made the actual one-document Windows
commit-stage validation pass. A regression checks that closing the root reaps
its checker and removes its cached reads.
The later local secret scan passed over 792 files. A separate Windows run of
the general security contract suite had 13 failures and two errors involving
tool setup and POSIX-only cases; that run does not establish a suite pass.
After portable tool fixtures and platform-appropriate unsafe-input coverage were
added, the Windows security contracts passed as part of 62 lifecycle, process,
CI and security tests. Linux ran 48 corresponding tests successfully, with 21
platform-specific skips. The Windows CI smoke job now includes the security
contracts. Bandit 1.9.4 was installed in separate repository-local Windows and
Linux environments from the same hash-locked input; Linux SAST passed.
Native Windows Git Bash SAST also passed using the repository-local Bandit.
The final Windows `bash scripts/ws.sh validate` exited 0 after excluding the
Linux tool environment before Windows file inspection; the secret scan covered
795 files. Template distribution remained not applicable and was not run.
Hosted CI for `49a56a6` passed its Linux and security jobs but failed during
Windows toolset installation with `ENV_UNAVAILABLE`; the error did not identify
the operation. A redacted error category and numeric OS codes are now reported
for diagnosis. Hosted Windows validation remains open until a later head passes.
Hosted head `226b84d` installed the toolset but its newly added security tests
failed because the job used the base Python without the managed dependencies and
compared Windows short paths with resolved paths. The workflow now selects the
managed toolset, and the test fixtures resolve paths. A separate intermittent
test cleanup error was traced to processes using the temporary directory as
their working directory; process-exit assertions remain in place with a stable
working directory. Final hosted verification remains pending.
On hosted head `f953868`, Windows installation again timed out before the
contract tests; the failure is intermittent and its operation was not identified
by the first diagnostic. The redacted diagnostic now retains the nearest known
operation and timeout duration. Do not treat either attempt as a Windows CI pass.
Hosted head `393dd19` identified the 30-second timeout in the protected-directory
ACL creation process. Its bounded timeout was raised to 120 seconds; timeout or
ACL verification failure still blocks installation. The exact-head hosted result
is required to establish whether this addresses the runner behavior.
Hosted head `9fcea01` advanced past directory creation but failed closed when
the separate ACL inspection returned unknown under its 15-second limit. Its
bounded limit was likewise raised to 120 seconds; an unknown or unsafe result
continues to block installation. Hosted verification remains pending.
Hosted head `c3153c6` installed the Windows toolset but its portability test
job was cancelled at the 15-minute limit. It is not a passing hosted result.
Hosted head `8da4223` also timed out in the Windows portability suite while
the update test was inspecting the fixture ACL. This remains unresolved; the
new commit-impact mapping does not replace that hosted test or its evidence.
Hosted head `4310b38` completed 73 Windows tests with one failure in the
provider-surface inventory fixture. The hosted runner uses short Windows temp
paths; the fixture now resolves its root before the security check, matching
the production caller. The corrected hosted result is still required.
Hosted head `236a424` passed Linux PR and security checks but its Windows job
was cancelled at the 15-minute limit during the portability tests. The
following shared-input and Producer regression steps did not run.
The Windows job limit was raised to 30 minutes so those required steps can
finish on the observed slow runner; no test or security check was removed.
The change needs its own review and an actual hosted result on the new head.
The cancelled hosted stack showed the update test waiting for PowerShell ACL
inspection. Recovery fixtures now use synthetic ACL responses, while the real
ACL update, protected-directory diagnostics and managed installation remain
in the Windows suite; update and removal both reject a simulated unsafe ACL.
The 19 native Windows installation tests passed before and after, taking
14.14 and 5.37 seconds locally. These local timings do not establish hosted
performance or identify why PowerShell was slow on that runner.
Hosted head `93b5f84` passed with the 30-minute job limit: its 73 portability
tests took 742.936 seconds, the eight shared inputs verified, and the Producer
regressions passed 111 tests each on Python 3.12 and 3.13. This observation
predates the synthetic-fixture optimization; its hosted timing is still pending.
Hosted head `3d02d96` subsequently passed the Windows portability, shared
input and both Producer regression steps, as well as the selected aggregate
and Security CI. This does not establish the result for later changes.
The workflow and focused Windows timeout contract passed locally; the CI
boundary suite passed 51 tests on Linux. A native Windows run of that broader
suite without UTF-8 mode failed with 27 failures and 31 errors, including
console decoding and shell invocation errors; it is not a Windows pass.
With UTF-8 mode and Git Bash, the broader Windows suite still failed 15 tests
and produced 20 errors, including Windows-to-shell path handling; it remains
an open portability defect and is not evidence of a Windows suite pass.
The next governance audit found that the PR template and its metadata checker
required a human approving review, while Git Workflow permits the owner's
per-PR instruction or standing delegation as integration authorization. The
template also omitted the one-person semantic review route. The template,
checker and CI/CD wording now follow those owning policies without bypassing
branch protection; revert them together if that policy changes. A focused
template regression failed before the correction and passed on native Windows
and Linux. Its adjacent coverage metadata test also passed on both after its
expected path was made platform-aware. These two tests do not resolve the
remaining broader Windows suite failures. The PR body generator and the two
focused tests passed together on Linux and native Windows (nine tests each).
The first Windows generator invocation failed to import `windows_regular_file`;
the successful rerun supplied `scripts/lib` on `PYTHONPATH`. The new changes
require their own semantic review and hosted result.
The Windows CI boundary suite subsequently passed 51 tests with Python 3.12,
Git Bash, UTF-8 mode, `scripts/lib` on `PYTHONPATH`, and repository-local rsync
3.5.2. Linux passed the same 51 tests. The initial Windows rerun had 12 failures
and 22 errors; using the resolved Git Bash executable, shell path conversion,
and platform-valid fixtures reduced this to two failures caused by missing
rsync. Both passed after installing the hash-verified MSYS2 tool and libraries
under `.workspace-env/rsync-validation/`: rsync 3.5.2-2, popt 1.19-1,
libxxhash 0.8.4-1 and libopenssl 4.1.1-2 from the MSYS2 package repository.
This manual test setup also uses the existing Git for Windows runtime; it is
not part of the managed Python lock or an automated installation route.
Windows does not run the mode-000
unreadable-file case; the POSIX case remains in the Linux suite, where it also
cannot run as root. The Windows release fixture uses a leading-dash filename;
the POSIX-only Git pathspec filename remains covered on Linux. These results do
not verify Windows sandbox isolation: this Windows Home host does not expose
Windows Sandbox, and the Windows Job Object alone does not isolate network or
the user's files. Windows `env run` and `selftest` remain unsupported. A later
fix changed Bash summary sinks from the Windows `nul` name to `/dev/null`; the
two affected aggregate and coverage tests passed again on Windows and Linux.
The user subsequently requested simplification and confirmed removing isolated
`env run` and `env selftest` on both platforms. Their implementation and
dedicated sandbox tests were retired; normal `ws validate`, managed toolset
operations and Linux cleanup of previously owned runs remain. Local validation
now runs in the workspace and does not claim filesystem or network isolation.
The shared resource and ownership helpers remain in use by the dispatcher and
legacy cleanup. The retired-command CLI contract failed before the change and
passed after it on both platforms. Native Windows toolset and process tests
passed 36 tests; Linux toolset and shared-resource tests passed 66 tests with
ten Windows-specific skips. EVD-0011 records the owner's subsequent PASS for
the changes through `afeba9d`. Hosted run 48538170573 passed its Windows
portability job, including Producer regression steps, and selected aggregate;
Security CI run 48538170575 also passed. These results predate this
evidence-record update and do not establish its hosted result.
Two staged validations failed script inventory because the helper description
first omitted the required direct-helper label and then joined it to Korean
text, which did not satisfy the word-boundary check. The corrected description
passed the focused script inventory check.
The solo-review checker regression failed before its correction and passed on
Windows and Linux after it; the owner review passed and final hosted CI remains open.
An isolated native Windows NTFS environment completed actual installation,
lock-change update, removal and reinstallation, with readiness verified after
each installation. Recovery and unsafe ownership, ACL, link and process-tree
cases are covered by the Windows tests. This does not establish a Windows
equivalent of the Linux isolated runtime; Windows `env run` and `selftest`
remain unsupported. The upstream public repository did not expose a license
for the pinned shared input. The owner later confirmed permission to modify
and redistribute the eight shared files, identified MIT as their license and
reported operational handover complete; details of any production execution
remain unverified.

#### Handoff

##### Promotion Receipt

The owner reported operational handover complete. No promotion receipt or
production execution evidence has been supplied; this record does not grant
production execution or establish product acceptance.

##### Next Owner

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer release and rollback](../../../05.operations/03.runbooks/0001-producer-release-and-rollback.md) | Review the prerequisites and rollback procedure before operations handover. |

## 적용과 확인

### 적용 방법

This is an internal review draft. Do not repeat a verified local import. Publication, cutover and production execution require separate authorization.

### 확인 기준

Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption plan](../plan.md) | Review the product boundary and supporting evidence together. |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
