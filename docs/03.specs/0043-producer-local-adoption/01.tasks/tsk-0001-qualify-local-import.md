---
title: "Qualify the pinned Producer local import"
version: "0.2.7"
type: "sdlc/task"
status: "draft"
owner: "Developer"
updated: "2026-12-11"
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
| EVD-0013 | AC-0001 | WU2 | automated | PR #4 head `52f90384a8b5704b64dda35f38d7cc578a9fbfb1` | GitHub-hosted Windows Server 2022, Python 3.12, assigned SACL and backup/restore privileges, `HERMES_REQUIRE_PRIVILEGED_NTFS=1` | `python -m unittest test_install_producer_windows.PrivilegedSaclCopyTests` | 0 | PASS | [Windows job](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48685178708/job/149645934636) | true | none |
| EVD-0014 | AC-0001 | WU2 | review | PR #4 head `32b98b8ebb332c4b70ebf87d21be344eadb40ddc`, including product commit `52f9038` | buenhyden; solo_owner_review=performed | review | n/a | PASS | Owner confirmed completion of the review required for merging [PR #4](https://github.com/buenhyden/hermes-producer-plugin/pull/4) | true | none |

##### Resolution Links

EVD-0005 covers the isolated flat package. EVD-0002 and EVD-0005 do not establish production loading, durable writes to the live Gateway, delivery or rollback of a production installation. Keep EVD-0003 as the historical run record.
EVD-0006 records the original Python 3.12 failure: `os.fchmod` is unavailable
and the metrics textfile was not written. EVD-0008 verifies the local fix on
Python 3.12. The lock retains the original `tools.py` hash and size alongside
the separate hash and size for the local compatibility change.
EVD-0013 covers the real backup and restore through separate NTFS locations,
including SACLs and alternate data streams. It also covers installation and
rollback through the confirmed journal in the hosted fixture. Live host access,
process loading and the next scheduled execution remain separate acceptance
conditions.
The [hosted checks on `32b98b8`](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48686314737)
passed for the reviewed change. EVD-0014 records the owner's merge review for
that input. This entry records the review and leaves operational acceptance
pending.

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

The migration brief is being continued as WU2 from `origin/main` at
`eb439692a23cbf5d9c4b1f9222d718c90dba06f0`; the previously merged local intake
and eleven completed tasks are not repeated. This WU corrects the product
identity and records the verified source layout and current shared-input
disposition in ADR-0030. Its review and hosted results must be recorded against
the new head, not inferred from earlier reviews.

Current independent work remains: define and implement a product-specific
Windows install, verify and rollback path that consumes the existing lock;
exercise it with isolated NTFS fixtures; and prepare an exact artifact and
rollback candidate. Before writing those outputs, record their exact paths,
failure semantics and evidence in this Task and update the Plan scope. The
existing `build_review_bundle.py` is only a local review assembler. Do not
claim its success as product installation.

Proposed implementation boundary: a Windows-native product installer and
separate tests under `tests/application/producer/` must consume an exact
candidate built from `source-lock.json`, not download current Docker main. It
must reject a missing or unexpected member, digest mismatch, reparse point,
hard link, conflicting writer, ambiguous target or unverifiable backup before
modifying the target. A private staging area and verified backup precede any
replacement; an interrupted or failed replacement must either restore the
verified prior files and their access controls or stop with a precise recovery
record without overwriting an independently changed target. Verification of the
disk files, running process and natural execution are three distinct results.
The installed version, actual plugin layout and account remain target inputs.
The planned mutation entry point is `install_producer_windows.py` with
`test_install_producer_windows.py`; they currently provide review staging only,
not install or rollback. The completed transaction must use the
selected home's actual `plugins/research-report` directory and the same lock,
take a single-writer lock, refuse linked or redirected inputs, inventory and
securely preserve the previous tree and security descriptors, and verify that
the candidate, backup and target do not change before any switch. Stage and
backup must stay on the target volume for atomic renames. Persist a recovery
journal before each destructive transition; recovery must verify target and
backup identities and ACLs, and refuse to overwrite an independently changed
target. A failed or interrupted switch must remain recoverable without
replaying a research submission. Only the installed bytes may be checked by
the separate verifier; a live process reload and natural run need their own
evidence. The local-review lock is not a production release authorization.

Recovery design uses the initially verified directory identities and complete
tree and security-descriptor fingerprints, not path existence alone. The
following table specifies the required transaction behavior; only the read-only
classification below is implemented:

| Observed target | Observed backup | Observed stage | Recovery disposition |
| --- | --- | --- | --- |
| original | absent | candidate | Leave the original in place; remove staging only after its identity is verified. |
| absent | original | candidate or absent | Restore the verified original only if the target remains absent. |
| candidate | original | absent | Keep the verified backup; rollback may replace the candidate only after both trees and identities match their recorded values. |
| unexpected identity, tree or permissions | any | any | Stop without overwriting and retain the journal and backup for inspection. |

`producer_transaction_recovery.py` and its root-level test now provide a
read-only decision for these observations. Six focused tests passed on Windows
Python 3.12 and 3.13 and Linux Python 3.12; they cover interrupted states,
changed target, backup and ACL fingerprints, duplicate evidence and invalid
identities. The function does not obtain or persist evidence, create a journal,
or execute installation or rollback. A caller must never turn an inspection
failure into the verified-absence value used by this decision. The canonical
tree and security fingerprint acquisition subsequently described below provides
bounded observations; constructed evidence alone does not verify a real tree.
Durable journal storage remains unimplemented.

The journal must be durably created before changing the original tree or its
security and must retain enough independent evidence to detect a tampered or
partial record. Tests must inject interruption before and after each rename,
an independent target replacement, modified backup, changed ACL, lock conflict,
reparse points and child creation during inspection. Microsoft documents
[directory oplock breaks](https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_request_oplock)
as advisory for content changes; an oplock alone cannot prove quiescence.

An isolated native Windows Python 3.12 NTFS experiment opened the parent and
source directories by handle and called `SetFileInformationByHandle` for a
same-parent rename. The relative-name call with a non-null parent handle
failed with WinError 87. A separate run with a pinned parent, null
`RootDirectory` and an absolute destination succeeded and preserved the
synthetic file bytes. Both fixtures were disposable and removed by the test.
The result does not identify which argument caused error 87 or prove crash
recovery, ACL preservation, concurrent-writer safety or behavior on other
Windows versions. A separate synthetic NTFS trial compared the owner, group
and DACL descriptors of a directory and its file before and after the
successful same-parent rename; both descriptors were byte-identical. That does
not establish preservation for the actual installation, SACLs or every ACL
shape. No installer was implemented by these experiments.

`windows_producer_filesystem.py` now implements the bounded same-parent
directory-rename primitive. It pins the NTFS parent chain and source handle,
refuses a destination collision, reparse-point source and a source identity
different from the caller's recorded identity, and checks identity again after
the handle-based rename. A read-only preflight function now returns the pinned
directory identity for that comparison. Nine synthetic NTFS tests passed on
Windows Python 3.12 and 3.13, including a conflicting directory handle,
existing destination, source and parent junctions, path traversal, and
owner/group/DACL preservation for a directory and its file, plus a non-ASCII
parent path. Bandit at
medium-or-higher severity reported no findings. This primitive does not pin
all descendants, establish quiescence, journal the switch, stage a release,
or implement install or rollback; callers must not treat it as an installer.

The 2026-12-11 request selects Windows Python 3.12 as the single current CI
validation version. The earlier 3.13 results remain historical evidence, not
a continuing second required run. `capture_tree` now fingerprints an explicit
bounded NTFS layout, including nested files and each directory's and file's
owner, group and DACL. It pins opened entries and rejects unexpected entries,
hard links and existing writers. Its returned evidence is a point-in-time
observation: the handles close on return and it does not include SACLs or prove
subsequent quiescence. The observed installation contains a `__pycache__`
directory, so the earlier flat-only fingerprint is not sufficient for its
complete backup inventory. No installed cache was changed.
The combined recovery-classification, builder, verifier and directory-primitive
suite passed all 30 tests on each Windows Python version. Linux ran the same
suite with 13 native Windows tests skipped and the other 17 tests passing.
That is historical evidence. The current Windows Python 3.12 run passed 44
tests including the journal codec, replacement of a file with identical bytes,
and the CI contract. The first sandboxed attempt could not open the temporary
directory's parent (WinError 5); the same suite passed with native NTFS access.
Linux Python 3.12 ran the 42-test product subset: 21 passed and 21 native
Windows tests were skipped. Bandit reported no medium-or-higher findings in
the five new product modules; the four new transaction and filesystem files
passed Ruff formatting. A broader Ruff lint invocation reported 41 findings
across the selected files and is not a passing check.
At that point `producer_transaction_journal.py` encoded and validated canonical
intent only. Its digest must come from an independent trusted source. The
later bounded write primitive and its remaining limits are recorded below;
staging, backup, writer fencing, install and rollback remain required.
In a separate disposable native Windows fixture, another handle could create a
child file while the parent directory was pinned without write sharing. The
pin therefore must not be used as proof that descendants or the directory
listing are quiescent. A complete transaction needs a stronger, tested
quiescence and recovery boundary before it can change an installed tree.

Two additional disposable NTFS ACL experiments used the current non-elevated
account. A deny ACE for directory create and delete-child access refused a new
child, and removing that ACE restored the original directory security
descriptor in this fixture. A file handle opened before that deny ACE could
still write to its existing file; the descriptor was again restored in the
fixture. Consequently, temporary directory ACL restriction alone is not a
writer fence. Any proposed freeze must journal the original security before
changing it, account for every descendant and already-open writer, and restore
each affected descriptor after interruption. These experiments do not prove a
complete or safe freeze algorithm and did not change the real installation.

On the subsequent continuation, `pinned_tree` was added as a bounded context
that retains the opened directory and file handles after fingerprinting. Native
Windows Python 3.12 passed 30 filesystem, journal-codec and recovery tests,
including refusal of an already-open file writer, refusal of a new writer while
the context remains open, and handle release after an exception. A separate
test confirms a new child can still be created during the context; the next
inspection detects it. Thus these handles alone do not fence the tree or make
the transaction safe, and the existing rename primitive cannot run while the
directory pins are held. Durable journal storage and an independent trust
anchor, safe staging and backup, and integrated install and rollback remain
open. No installed tree was mutated.

On a later continuation `write_journal` gained a limited NTFS write primitive:
it checks an independently supplied digest and directory identity, creates a
new intent without replacement, requests write-through, flushes and reads back
the file. Windows Python 3.12 passed 27 journal and filesystem tests, including
wrong digest, replaced directory, existing journal, and injected flush failure;
the failed record is retained and a retry refuses to overwrite it. This does
not create or protect the independent digest, establish trusted directory ACLs,
or establish crash durability of the directory entry. It is not connected to
installation or rollback and must not authorize target mutation by itself.

The next continuation added `read_journal`: it pins the expected journal
directory, reads a single-link regular file, and checks both the independently
supplied journal digest and the separately supplied source-lock digest. Native
Windows tests cover content tampering, directory replacement and a different
lock. The function still relies on external protection and retention of those
trust inputs; at that point no trusted anchor store or install/rollback executor existed.
Microsoft documents file flushing but does not establish, through that call
alone, the required persistence of every directory name after power loss.
The directory-entry durability, writer fencing, staging and backup conditions
therefore remain open; no live target was changed.

A subsequent continuation implemented `stage_review_bundle` for an existing,
caller-trusted, empty staging directory: verify the full locked ZIP before
writing, create each file without replacement, flush it, and compare the staged
bytes and tree evidence. Windows Python 3.12 passed 55 combined tests,
including corrupted bundle, pre-existing entry, replaced directory and injected
flush failure; the original target remained untouched. This is review staging,
not a complete transaction: at that point it did not establish the stage ACL,
fence new entries or guarantee post-return immutability. Partial staging is
retained on failure. Safe staging for a transaction, backup, durable trust
anchor, directory-entry durability and install/rollback remain open.

The next continuation added protected-DACL stage creation for the current user,
SYSTEM and Administrators. A native Windows fixture checked the actual owner,
three allowed trustees, the protected-DACL flag, collision refusal and staging
of the 19-member review bundle. These permissions do not fence processes using
the same SID or administrators, and parent security and recovery are not yet
established. The live target was not changed.

The user requested explicit choices before completing the transaction. Pending
decisions are: (1) cooperative single-user maintenance with Hermes stopped and
contention checks, versus a separate-account isolation design; (2) an externally
retained recovery verification value with manual resolution of ambiguous power
loss, versus separately protected storage and a tested automatic recovery
design; and (3) a same-volume preserved original plus an independently
verified copy elsewhere, versus only the same-volume original. These options
have different trust and operational assumptions. A same-user process is not
isolated by a DACL allowing that user, directory oplocks are advisory, and a
file flush alone is not evidence of complete power-loss namespace durability.
At that point no option had been selected. Record the chosen assumptions and
applicable tests before integrating the mutating installer and rollback executor.

The user subsequently selected A1, B1, C1 and D1: cooperative single-user
maintenance with Hermes stopped; the preserved same-volume original plus an
independently verified copy; an externally retained recovery confirmation value
with manual resolution of ambiguous power-loss states; and explicit install,
verify and rollback commands. These selections authorize implementation and
isolated testing. The separate backup location and its effective rights are
still runtime inputs, not established facts. Cooperative maintenance is an
operational assumption, not a defense against a malicious same-SID process.

Implementation order under the selected options: (1) compare the explicitly
inventoried original and separate copy using content and owner/group/DACL
evidence independent of file IDs; (2) establish the external copy, protected
intent and operator-retained confirmation before any target switch; (3) connect
explicit install, verify and rollback commands with conflict refusal and
same-volume original retention; (4) test interruptions before and after each
transition, existing writers, changed target and backup, and missing or altered
confirmation. Verify the actual backup location and Hermes quiescence at use.
`capture_copy_tree` initially implemented the first comparison primitive without
alternate streams or SACLs. Its evidence has a distinct type that the identity-based recovery
classifier rejects; it cannot authorize a rename by itself.

The user requested a further choice of implementation details while retaining
A1, B1, C1 and D1. Open choices are: explicit preservation and verification of
alternate data streams versus refusing trees containing them; the SACL evidence
and privilege boundary; manual external retention of the independent recovery
value versus a separately protected account; and a backup root supplied at
execution versus a specified fixed root. Windows SACL inspection requires
ACCESS_SYSTEM_SECURITY and its corresponding privilege; a non-elevated runtime
must not silently treat unavailable SACL evidence as a successful full backup.
Those choices were pending at that point and were not inferred from the earlier
selection.

The user subsequently selected the recommended details: include and verify
alternate data streams; verify SACLs using the necessary separately available
privilege, stopping when evidence is unavailable; have the operator retain the
recovery confirmation independently and enter it for recovery; and accept an
explicit separate NTFS backup root at execution with an access preflight.
Implementation and isolated testing are authorized. A real backup root,
privileged SACL capability and their effective access are not yet established.

The next implementation added bounded named NTFS data-stream enumeration and
content hashing to both tree evidence types, including streams on directories.
A pre-fix test reproduced an undetected named-stream change. Windows Python
3.12 then passed 63 combined tests, including file and directory streams,
changed copy streams and an already-open stream writer. The inspection still
requires cooperative quiescence, does not verify SACLs, and is not itself a
backup, a restore test or a guarantee of post-inspection immutability. Backup
creation, independent confirmation, interrupted-state handling and the actual
install/verify/rollback command remain open. No live target was changed.

The next continuation added an explicit `require_sacl` mode for separate-copy
evidence. It opens each already-pinned entry with `ACCESS_SYSTEM_SECURITY`,
checks identity and full security descriptors again before returning, and
marks the resulting evidence as SACL-verified only if every read succeeds.
It does not enable privileges, create or restore a backup, or authorize a
switch. On a disposable NTFS fixture, the current test account received Windows
error 1314 (required privilege not held). Mocked tests cover denial and a
descriptor change during inspection; a successful privileged SACL read and
its restoration have not been verified. The separate backup location, working
SACL privilege and operating account remain runtime prerequisites, not passes.
The current Windows Python 3.12 combined product and CI-contract suite passed
68 tests; Bandit medium-or-higher and `git diff --check` passed. The full
workspace validation encountered `workspace-paths` findings for the supplied
reference package, including unregistered topology and secret-inspection
diagnostics. Those diagnostics do not by themselves establish a credential;
the input was not removed or changed. The aggregate exited 1; YAML lint also
reported an indentation error in the separate Docker checkout under
`.workspace-env`, and template-distribution was not applicable. The separate
checkout was preserved. The updated Task passed its focused document-contract
check after the aggregate began.

The following continuation added `verify_backup_copy`, which requires distinct
NTFS directory identities, matching content, alternate streams and SACL-inclusive
security evidence, then repeats both inspections and refuses changed trees.
It returns only point-in-time evidence and does not create or restore a backup,
bind the evidence to the journal, or authorize installation. Windows Python
3.12 passed 71 product and CI-contract tests; SACL success was simulated in the
backup comparison tests because the current account lacks the privilege. The
tests also verify refusal of changed copies, identical directories and denied
SACL access. Bandit medium-or-higher and `git diff --check` passed. The actual
backup location and privileged restore test remain open. A subsequent full
`bash scripts/ws.sh validate` run exited 1 with the same supplied-package
workspace-path findings and separate Docker checkout YAML indentation error;
template-distribution was not applicable. The supplied inputs and separate
checkout were not modified.

The next continuation added a schema-2 prepared intent that binds the target
parent, external backup location and identity, explicit tree layout, backup
comparison evidence and source lock to the operator-retained digest. Reading
requires that digest, and prepared-intent classification refuses a missing or
different external-backup observation. The NTFS fixture wrote and read this
intent, refused an incorrect confirmation, and exercised an interrupted-state
classification. The evidence used for the fixture is synthetic: the codec does
not independently authenticate its origin, create a backup, prove directory
entry durability, or execute recovery. Actual backup creation and restoration,
the live privilege boundary, and install/verify/rollback remain open.
Windows Python 3.12 passed 74 combined tests after this change. Linux Python
3.12 ran 17 journal and recovery tests, with 12 passing and five native-Windows
tests skipped. Bandit medium-or-higher, the focused Task document contract and
`git diff --check` passed. Full Windows workspace validation exited 1 with the
same reference-package classification/inspection findings and the YAML error
in the separate Docker checkout; template-distribution remained not applicable.
The reference package and separate checkout were preserved.

The next continuation added `copy_verified_tree`, a low-level copy into an
existing, empty, caller-trusted NTFS directory. It requires the recorded source
and destination identities, verifies source SACL access before launching the
Windows system Robocopy with `/copyall`, refuses non-success exit codes and
rechecks the complete source and copy evidence. A failure retains partial data.
An isolated data-copy and restore fixture exercised actual Robocopy and named
streams with `/copy:DAT` substituted and SACL inspection mocked; it is not a
successful `/copyall` or SACL restore test. In a separate disposable fixture,
the real `/copyall` run with SACL reads mocked exited 16 under the current
account. A second disposable `/copyall` probe reported that the account lacks
the Manage Auditing user right. The caller must establish destination trust, cooperative quiescence
and external confirmation; this helper is not connected to an installer or
rollback executor and does not establish backup durability.
The current Windows Python 3.12 combined product and CI-contract suite passed
78 tests; Bandit medium-or-higher, the focused Task document contract and
`git diff --check` passed. These results do not resolve the SACL privilege or
the missing real install and rollback transaction. The subsequent full Windows
workspace validation exited 1 with the existing reference-package path and
inspection diagnostics and the YAML indentation error in the separate Docker
checkout; template-distribution was not applicable. Neither input was removed.

The subsequent continuation revised the unshipped prepared-intent format to
schema 3, adding a required SACL-inclusive candidate observation. A read-only
`inspect_prepared_transaction` now reads the independently confirmed journal,
checks the exact lock and candidate bytes and security, observes target, backup
and stage identities, and re-verifies the separate original copy before
classifying the state. The isolated NTFS test exercised original, intermediate
and candidate states, wrong confirmation, wrong lock, an open writer and a
changed external copy. SACL reads were mocked; the current process privilege
list contained only `SeChangeNotifyPrivilege`, so successful privileged SACL
copy and restore remain unverified. Windows Python 3.12 passed 79 combined
tests; Bandit medium-or-higher and `git diff --check` passed.
Schema 3 rejects the earlier schema-2 draft, which did not bind candidate SACL
evidence. Preserve any existing schema-2 record for manual investigation;
do not rewrite or discard it automatically.

A separate disposable nested-tree experiment attempted to rename a directory
using its own delete-capable handle while keeping all descendant handles pinned
without delete sharing. Windows returned error 5, so the experimental rename
implementation was removed. This observation does not establish the precise
failing handle or prove all Windows configurations behave identically. It does
show that the existing point-in-time inspection cannot simply be combined with
the current rename primitive while retaining those handles. No live target was
changed. At that point install, rollback, and interruption recovery executors
and a privileged SACL restore test remained open.

The next continuation connected explicit `install`, `rollback`, `recover` and
read-only `verify` operations for an already prepared schema-3 intent. Mutation
requires an explicit maintenance assertion and an exclusive operation lock;
each transition checks the operator confirmation, lock, candidate files and
security, original and external copy before proceeding. It uses the existing
same-parent no-replace rename and rechecks state after each transition; it
retains the trees and intent on failure. Isolated Windows tests with simulated
SACL evidence exercised install, rollback, recovery after the first and second
move, a conflicting target, writer and operation-lock contention. The current
account still cannot verify SACLs and no privileged full-security copy or
restore has passed. The CLI does not yet prepare the external copy or journal;
cooperative quiescence, backup durability, release authorization, hosted
checks and real execution remain open. This is not operational acceptance.
The initial executor created `operation.lock` before checking an incorrect
confirmation; a focused test reproduced that mutation. The executor now reads
and validates the intent before creating the lock and re-reads it after locking.
The corrected isolated test passed, including an already-open original writer,
an independently created target, nested cache files, and failures after each
rename. It also exercises explicit recovery and rollback. Candidate SACL
evidence is bound to schema 3 and candidate bytes are checked against the lock.
The SACL success path in these tests remains simulated, and the separate copy
and prepared journal still lack an integrated operator-facing preparation
command. No privileged full-security backup/restore or live cutover was run.
The final focused Windows Python 3.12 product and CI-contract suite passed 80
tests, including a simulated interruption during rollback; Bandit at medium or
higher, Ruff E/F and `git diff --check` passed. Linux ran 17 journal/recovery
tests with 12 passing and five Windows-only tests skipped; invoking the Windows
CLI on Linux failed explicitly with `native_windows_required`. The workspace
aggregate was rerun and exited 1 for the already recorded reference-package and
nested Docker YAML findings; template-distribution was not applicable. Some
focused edits were made during its run and rechecked separately. The aggregate
is not a passing final-input result.

The next continuation researched a privileged isolated test route. This host
reported Windows `EditionID=Core` and no `System32\\WindowsSandbox.exe`; the
feature-state query itself required elevation and did not establish its state.
Microsoft documents [Windows Sandbox availability](https://learn.microsoft.com/en-us/windows/security/threat-protection/windows-sandbox/windows-sandbox-overview)
as excluding Home. The existing `windows-2022` GitHub-hosted job is the
proposed isolated route: GitHub documents its Windows VMs as administrator
sessions, but that alone does not establish the privileges actually assigned
or enabled in this job. In its own process, the dedicated test attempts to
enable already-assigned `SeSecurityPrivilege`, `SeBackupPrivilege`, and
`SeRestorePrivilege`, checks `ERROR_NOT_ALL_ASSIGNED`, and restores previous
states on exit. It changes no machine privilege policy. It creates disposable
NTFS files, nested directories, named streams and explicit audit ACEs; runs
real `/copyall` backup and restore; and compares SACL-inclusive evidence.
The separate required CI step sets `HERMES_REQUIRE_PRIVILEGED_NTFS=1`; missing
privileges or a failed copy must fail that step, not skip it. The regular
portability suite skips this dedicated test when the flag is absent.

Forced execution in the current non-elevated environment failed explicitly at
`SeSecurityPrivilege` with Windows error 1300; it did not reach the copy. The
workflow shape contract and a real parse of the synthetic audit descriptor
passed locally. The Windows Python 3.12 combined suite ran 82 tests: 81 passed
and the privileged test was skipped in the ordinary suite. Linux ran 18 journal,
recovery and privileged-fixture tests: 12 passed and six Windows tests were
skipped. A hosted run at the new commit does not
yet exist, so privileged copy, restore and hosted acceptance are NOT RUN, not
passes. This route requires an authorized reviewable candidate and an actual
hosted run; it neither deploys nor changes the real Hermes installation.
The subsequent full Windows `bash scripts/ws.sh validate` exited 1 on the
previously recorded supplied-package inspection/topology findings and nested
Docker YAML indentation error; template-distribution was not applicable.
The audit-descriptor parse and Task edits were refreshed separately after the
aggregate began. The supplied input and the other checkout remain unchanged.

The next continuation connected `prepare` to bundle and original-inventory
checks, SACL access, a private journal directory below the explicit backup
root, full-security copy verification, staging, and journal write/readback.
The operator retains the printed journal identity and confirmation
independently. Preparation leaves the installed tree in place. Transactions
for the same target now share an exclusive lock. A Windows sharing violation
during rename was resolved by allowing write sharing on the pinned parent
while disallowing deletion. The CLI temporarily enables assigned maintenance
privileges and restores them on exit. The preparation test exercised actual
Robocopy data transfer and no-replace moves with simulated SACL evidence.
Windows Python 3.12 ran 84 tests. 83 passed, and the dedicated privileged test
was skipped in the ordinary suite. Privileged copy remains a hosted validation
obligation. The release runbook records the operator sequence.

For a suitable disposable native Windows runner, run the dedicated test with
Python 3.12 from the checkout:

```powershell
$env:HERMES_REQUIRE_PRIVILEGED_NTFS = '1'
python -m unittest -v test_install_producer_windows.PrivilegedSaclCopyTests
```

The test must report a pass with no skipped case; missing token privileges,
`/copyall` failure or any SACL, ADS, identity or data mismatch is a failure.
Record the actual runner, exact commit, command and verdict before considering
it evidence. A hosted fixture cannot establish the live host's effective
rights, backup destination, shutdown, process load or operational handover.

On [PR #4, first Windows run](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48679420814/job/149626017307),
head `7cc4289` passed the Windows portability suite. The privileged fixture
obtained all required rights and Robocopy returned success. The strict NTFS
backup comparison then rejected the result with
`backup_content_or_security_mismatch`. The final Windows steps did not run.
The next hosted attempt runs the privileged fixture immediately after Python
setup and reports which metadata categories disagree in the synthetic fixture.
In a separate native Windows fixture with simulated SACL reads, a child
process exited immediately after moving the original NTFS directory. A fresh
inspection recognized `restore_original`, and explicit recovery restored the
original before the subsequent install and rollback completed.

The [hosted diagnostic](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48681677266/job/149633881935)
on `a1162d5` identified only the destination root's SACL as different.
The copy now rejects an existing destination and pins the private parent
before invoking Robocopy with `/e /b /copyall` to create the root.
The independent comparison still requires the exact security and data
evidence. The privileged fixture now prepares a transaction under a separate
backup root, restores into a rehearsal directory, then exercises install
and rollback using the prepared journal. Microsoft describes the
[new-root requirement for exact Robocopy pre-seeding](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/preseed-dfsr-with-robocopy).

On [Windows head `2257c50`](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48682520720/job/149636775195),
the backup's owner, group, DACL, SACL and file attributes matched the source
in the diagnostic. The aggregate comparison still failed. The full security
fingerprint now hashes exact SIDs, ordered ACE bytes, ACL revisions and control
flags, disregarding where Windows stores those components and unused buffer
space. Copy validation distinguishes data or stream mismatches from security
mismatches. Prepared journal schema 4 identifies the new fingerprint format.
An earlier journal requires manual inspection with its original tooling.
[Microsoft security descriptor format](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/7d4dac05-9cef-4563-a058-f108abecce1d)

The [next hosted run](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48683516417/job/149640244162)
on `acd9f4d` narrowed the mismatch to the binary security fingerprint.
The data and alternate streams matched. The per-component Windows SDDL
descriptions and control flags also matched. Schema 4 now uses the Windows
SDDL conversion for owner, group, DACL and SACL and also binds ACL presence
and control values other than storage layout and default provenance.
This keeps the effective ACEs, audit rules and inheritance protection in
the comparison. [Windows security descriptor string format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format)

On [Windows head `f659fd7`](https://github.com/buenhyden/hermes-producer-plugin/actions/runs/48684426062/job/149643345605),
the full path-based descriptor also matched under the same normalization.
The handle-based comparison still failed. The full security read now uses
`GetFileSecurityW` with the leaf and each ancestor pinned in the inspection,
checks the pinned identity before and after the read, and repeats the
full observation before accepting a tree fingerprint. An unavailable or
changed descriptor remains a failure.

Planned independent output: `verify_review_bundle.py` and its root-level
`test_verify_review_bundle.py` verify a supplied review ZIP against the
existing `source-lock.json`. They reject unknown, duplicate, missing or
modified members and use assembled shared-patch and local Producer pins where
present. They neither install nor contact a service. This completes an offline
artifact check only; it is not a product installer or operational receipt.

`verify_installed_producer.py` and `test_verify_installed_producer.py`
independently check all 19 pinned files below an explicitly selected Windows
Hermes home using the same lock and pinned NTFS handles. It performs no writes,
does not inspect credentials and does not claim to identify the loaded process,
the runtime configuration or unlisted files.

The installed-file verifier is implemented. On native Windows Python 3.12 and
3.13, four NTFS fixture tests passed for matching files, modified or missing
files, hard links and junctions; the combined builder and verifier suite passed
15 tests on each. Linux ran the same suite with the four Windows-only tests
skipped. A
read-only run against the observed Hermes home correctly returned exit 1 because
the installed tree lacks `source_transport.py`. This is a failed match against
the candidate, not an installed-release or process-load verification.

The verifier and its tests were implemented. Six verifier tests and five
builder tests passed on Windows Python 3.12 and 3.13 and Linux Python 3.12.
The verifier CLI also accepted a newly assembled 19-member locked review ZIP
with SHA-256 `fc919bf88f35d39f8a5ec90aa3b1995ebebbf84d193338588814cb299d87e68d`.
Bandit at medium-or-higher severity reported no findings in the verifier.
Native Windows Python 3.12 and 3.13 each passed the 111-test flat-package regression
using pinned shared inputs and an isolated temporary home, with no skips; it
used synthetic transport and loopback TLS rather than production services. The
first invocation did not start the suite because this session omitted
`USERPROFILE`; the successful rerun supplied the actual profile to the parent,
and the child used the runner's isolated profile.

The Docker owner must implement the canonical shared `winfs.py` correction,
validate its consumers, and supply a new verifiable pin before retiring the
local review patch. This is not a request to repeat the already confirmed MIT
permission or reported handover. At the initial observation, actual host identity,
execution account, `HERMES_HOME`, installed and loaded versions, target backup
and release-specific natural-run and promotion receipts were unverified. An attempted local
`hermes --version` was denied access to the installation lock, so it provides
no installed version evidence. No live install, schedule change or submission
was attempted.

The user subsequently requested the Docker correction explicitly. A separate
Docker checkout based on `af952b6371097805ad676f500241573e47f43126` now has a
local `fix/winfs-local-administrator` change and focused Windows tests. The
producer pin remains unchanged until the Docker change is reviewed, merged and
its final commit and consumer regressions are verified. Python 3.12's broad
Docker Windows suite exposed the older Producer metrics failure, while 3.13
reported six skips; the direct SID/ACL/private-record suite passed 63 tests on
each of 3.12 and 3.13. Docker document lifecycle, changed-document metadata
and both link checks passed after obtaining its full Git history. The scoped
infrastructure check remains blocked by an external absolute input-graph path
and fixture cleanup on the mounted filesystem. The pinned YAML linter was
installed in the isolated Docker environment and is no longer missing. These
results are not evidence of a merged Docker fix. A value-redacted diagnostic
localized the blocked input to an existing Restic Compose absolute bind; the
temporary diagnostic and its fixture were removed without relaxing the rule.

An isolated integration fixture then combined the existing Producer files with
the unmerged Docker `winfs.py` candidate (SHA-256
`b6662e54b54613d3dd15268a08adfe39c9aa2c406f9f956bb8486113aecab8de`). Its
temporary lock used a synthetic source commit and an empty append patch solely
to exercise the candidate bytes; no repository lock or canonical input was
changed. The initial 111-test run on each Windows Python version exposed one
test coupled to the old append patch's private wrapper. The test now checks
the same ACL outcome for either implementation. Both isolated reruns passed
111 tests with no skips on Python 3.12 and 3.13, and the current locked patch
also passed the focused regression. This does not establish a merged source
commit, release or production pin.

Subsequent read-only host inspection found the designated Windows host and an
existing plugin directory. Its `plugin.yaml` reports version `0.4.6`; comparison
with the 19 locked candidate members found 13 matching, five different and one
missing. The missing candidate member is `source_transport.py`. The remaining
differences are `plugin.yaml`, `tools.py`, `source_collection.py`,
`source_fetch.py` and `winfs.py`. This observes disk files, not the version
loaded by a running process. The research account exists and is enabled, while
the observed Hermes desktop processes and related scheduled tasks run as the
existing interactive account. The user-level `HERMES_HOME` variable was unset;
the existing directory is consistent with the documented Windows default, but
the effective environment of the actual research process remains unverified.
The plugin directory's recorded owner is the local Administrators group and
its DACL inherits entries. That observation alone does not establish effective
write access for either account or a valid recovery copy. No credentials or
process command lines were inspected.
On a later read-only access-open check, the observed interactive account was
not elevated. Windows allowed opening the parent with add-subdirectory access
and the target with DELETE and WRITE_DAC access. No directory or ACL was
changed. This does not establish rights for the distinct research account,
quiescence, or successful backup and restoration.
Later read-only process and scheduler metadata showed Hermes-directory Python
processes under the existing interactive account and a successful prior gateway
task invocation. Some short-lived process owner lookups raced with process exit.
Neither observation identifies the loaded plugin bytes or a natural research
run, and no process was restarted.

WU2 local evidence: native Windows Python 3.12 passed the five review-bundle
unit tests, six changed-document contracts, cross-links, lifecycle corpus and
transitions. In-memory assembly using the existing eight pinned shared files
produced 19 members and two identical ZIP byte streams with SHA-256
`fc919bf88f35d39f8a5ec90aa3b1995ebebbf84d193338588814cb299d87e68d`;
this is a review artifact, not a production release. The initial README readiness failure was corrected and its focused
check passed. The full Windows `bash scripts/ws.sh validate` initially could not
find Prettier; adding the existing repository-local Node tool directory resolved
that prerequisite. Its `workspace-paths` member then failed because
`is_input_package_root` used POSIX-only `os.O_DIRECTORY` on Windows. A focused
native Windows regression reproduced that exception, then passed with the
existing NTFS handle-based regular-file checks and pinned parent directories.
Both marker handles remain open for the complete read; a native Windows test
confirms a conflicting writer is rejected. The focused classifier test also
rejects a hard-linked marker and duplicate manifest keys; it passed on native
Windows and WSL Linux, together with the existing Linux inspection regression.
The supplied package's `MANIFEST.json`
uses `revision` and `files`, while the workspace's input classifier expects
`package` and `version`; its contents also produced secret-inspection
diagnostics. Those findings require classification and do not prove a real
credential. No supplied input was deleted or edited. Complete validation and a
new hosted result remain open. Windows changed-profile author validation also
returned exit 1 on `workspace-paths`; its template-distribution and
contract-tests members were reported not applicable to the derived workspace,
not as passes. Its other completed members do not erase that failure.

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
