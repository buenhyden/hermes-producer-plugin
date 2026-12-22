---
title: "Formatting and Linting Ownership"
version: "3.1.2"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Formatting and Linting Ownership

## 문서 개요

### 목적과 독자

Document: Formatting and Linting Ownership. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

State which tool owns the shape of each tracked file type, what happens to a
type no tool claims, and how a declaration that cannot take effect is
recognized.

###### Authority

Governance Architect owns this policy, as its front matter records. This policy
cites no separate basis for amending it. Any Stage 00 policy change still
falls under the first row of the [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
Surface or action table.

##### Applies To

Applies to `.pre-commit-config.yaml`, the tool configurations it and the
validation profiles read, and any file that declares formatting or linting
behavior for this workspace. It governs ownership and boundaries.

###### Exclusions

It does not govern the rule sets inside a linter's own configuration, which each
tool owns.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Formatter and linter execution | `.pre-commit-config.yaml` owns formatter and linter versions and file scopes; local final-index hooks provide read-only feedback; formatting/fixing is an explicitly invoked writer followed by review, restaging and checks of changed inputs, and hooks do not silently correct the candidate; canonical worktree and server checks consume the same tool contracts read-only, and server checks report violations without rewriting the candidate; a tool configuration outside the adopted consumers binds only its explicit invocations; every current declaration agrees with its consumer or is corrected (section 1) | The local final-index hooks, the canonical worktree and server checks | Check results |
| R2 | Hosted check blocking and local hook results | Record the observed server setting and its date in the Stage 90 Data family; use a local hook result as evidence for its own invocation and input (section 1) | `bash scripts/ws.sh setup` reports hook configuration | The Stage 90 Data record; the local hook result |
| R3 | Commit-stage evidence | The always-run hook executes `bash scripts/ws.sh validate --profile changed --base HEAD --stage commit` against the final index and its staged configuration, enforcing `final-index-style` (whitespace, `ruff format --check`, `ruff check`, `prettier --check`) without duplicating `.pre-commit-config.yaml`'s staged `markdownlint-cli2`, `yamllint`, or `shellcheck` hooks; unstaged bytes or configuration cannot stand in for final-index evidence; a formatter's changed bytes invalidate earlier evidence, and the affected checks are rerun against the resulting tree before claiming completion (section 1) | The always-run commit hook | The selected plan's reported input scope and check results |
| R4 | Hook file filters and exclusions | A formatter that must not rewrite a generated adapter names that path in its own hook; each provider path still needs an owner for the observation a staged hook cannot make; a global exclusion must not match a path that a stage itself supplies (section 1) | The staged secret scanners, `secret-scan`, the hosted Gitleaks job, the runtime contract check and `shell-lint` | none |
| R5 | Hook stages and installation | Every stage the configuration uses is named in its install list, and `bash scripts/ws.sh setup` states a disposition for each of those types (section 1) | `bash scripts/ws.sh setup` | The setup report |
| R6 | `shell-lint` roots | The roots stay explicit, and the list is bound to the shell files the repository tracks so a script added outside it is reported instead of silently unchecked (section 1) | `shell-lint` | The reported unchecked script |
| R7 | Each tracked file type | Is claimed by at most one formatter and by any number of linters; an unformatted type is linted or left alone by decision; adopting a formatter for a type that has none is a change of its own, not a side effect of another change (section 2) | manual review | none |
| R8 | A formatter supports a type the enforcement point does not give it | It must be refused in that formatter's own ignore or exclude file; the refused set is the complement of the claimed set, computed from the enforcement point's own declaration (section 3) | Verification formatter scope checks | none |
| R9 | A configuration file that only excludes | Is a refusal, not an activation, and the intake boundary does not treat it as adding a linter, formatter, or stack manifest; a file that both refuses and activates is an activation (section 4) | manual review | none |
| R10 | A configuration file naming a tool with no hook, no dependency, and no job | Is removed rather than kept as a statement of intent, unless it would take effect after an intake activates its profile; a kept dormant declaration says what would activate it (section 5) | manual review | none |
| R11 | A tool runs through both the enforcement point and a validation profile, or a list restates another declaration | Its version is pinned once or a check requires the two pins to agree; the list is derived from that declaration, or a check binds it to the declaration (section 6) | A pin-agreement or binding check | none |
| R12 | A check did not run | It is recorded as skipped, unavailable, or not-applicable, never as a pass; a selected required tool that is unavailable or has the wrong required version fails its check; where a missing optional tool downgrades a check, the run names what it did not execute (section 7) | manual review | The run's report |
| R13 | Verifying this policy | Run `python3 scripts/validation/delivery.py workflows` and `bash scripts/ws.sh validate`; check each formatter against its declared scope; confirm claimed types reach a formatting fixed point and fixture exclusions resolve to current files; a run missing an optional linter names it rather than reporting an unqualified pass (Verification) | `python3 scripts/validation/delivery.py workflows`; `bash scripts/ws.sh validate`; `bash scripts/ws.sh format` | The command results |
| R14 | A tool's two declarations use different numbering schemes and no promised relation joins them | The tool may be excluded from a pin-agreement check, and the exclusion states which schemes and why (Exceptions) | manual review | The exclusion's statement |

The rule text below is canonical; this table is its index.

###### 1. One tool contract, distinct execution boundaries

`.pre-commit-config.yaml` owns formatter and linter versions and file scopes.
Local final-index hooks provide read-only lint and format feedback on staged
bytes and staged configuration. Formatting/fixing is an explicitly invoked
writer, followed by review, restaging and checks of changed inputs. Hooks do
not silently correct the candidate. Canonical worktree and server checks consume the same
tool contracts for their selected corpus in read-only mode.
[Git Workflow](../../docs/00.workspace/03.process/0003-git-workflow.md) owns when PR, build, deployment and publication
checks run; the profile registry owns their applicable leaves. Server checks
provide a final defense on their actual candidate and report violations without
rewriting it. Ordinary-document PRs retain common style and document-content
checks; they do not activate application tests or coverage. A tool configuration
outside these adopted consumers binds only its explicit invocations. Every
current declaration agrees with its consumer or is corrected.

CI configuration selects checks for eligible events. An actual hosted run
records which checks executed. Server settings determine whether a failing
hosted check blocks integration. Record the observed setting and its date
in the Stage 90 Data family (`docs/90.references/03.data/README.md`).

A failing active Git hook can reject its local operation. A developer's
`core.hooksPath` may divert hooks away from this repository, and an expected
hook may be absent or reference a missing script. The report-only
`bash scripts/ws.sh setup` describes that user-owned configuration. Use a
local hook result as evidence for its own invocation and input.

A local hook can also be emptied by the configuration's own file filters, which
is a different failure from a diverted hook and was reproduced rather than
reasoned about. The hook configuration used to exclude the two provider-native
roots globally, and a hook that passes no filenames receives an empty file list
when a commit stages only those paths. Observed on 2026-09-06 in an isolated
clone: a commit staging only a provider adapter path skipped every hook,
including the document and governance check and both secret scanners, and exited
0. A control commit that added one ordinary tracked file ran them.

Two changes answered that, and they answer different halves of it. The document
and governance check runs regardless of the filtered file set, because the
profile it invokes observes the whole workspace rather than the staged files.
The global exclusion of the provider roots was then removed, so the
filename-passing hooks reach a provider-only commit instead of matching nothing.
The always-run hook executes
`bash scripts/ws.sh validate --profile changed --base HEAD --stage commit`
(routing through the managed Windows Python toolset on native Windows and
`python3` on POSIX). It selects and checks the final index candidate with its
staged configuration, enforcing `final-index-style` (staged whitespace,
`ruff format --check`, `ruff check`, and `prettier --check`) without duplicating
the staged `markdownlint-cli2`, `yamllint`, and `shellcheck` hooks already run
by `.pre-commit-config.yaml`. The standalone `ruff-format` and `ruff-check`
hooks stay in `stages: [manual]` so `ruff check` runs once per Python commit.
The canonical `fast`, `full`, `lint-format`, and
`release` profiles also include read-only `python-lint-check` (`ruff check`).
Authoring worktree observation is a separate explicit stage. Unstaged bytes or
configuration cannot stand in for final-index evidence. General current
Markdown uses document profiles, relations, links and status; authority,
implementation or unknown scope expands within the commit stage. It consumes no
prior local verdict. Its exact input scope is reported by the selected plan. Evidence
validity follows [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md). A formatter's
changed bytes invalidate earlier evidence; rerun the affected checks against
the resulting tree before claiming completion.

Removing it was checked before it was decided. Every hook was run against the
whole provider corpus in an isolated copy on 2026-09-10: none reported a defect
and none rewrote a file. The exclusion was therefore protecting nothing and
hiding two roots from the secret scanners, which is the opposite of what a
global exclusion is for. A formatter that must not rewrite a generated adapter
names that path in its own hook, where the reason is visible next to the tool it
constrains.

Each provider path still needs an owner for the observation a staged hook cannot
make, because a hook only ever reads the files one commit touches. Secrets are
covered at the commit by the staged scanners and repository-wide by the
`secret-scan` member and the hosted Gitleaks job, which is not a `pre-commit`
hook and so was never affected by the exclusion. Provider TOML is parsed by the
runtime contract check for the adopted `.codex/agents/*.toml` role adapters.
[Provider Support](./provider-support.md) owns that adoption boundary. Shell
files are owned by `shell-lint`.

The same failure returned on 2026-09-10 in a form the provider fix did not
cover, so the rule is stated generally: a global exclusion must not match a path
that a stage itself supplies. Git hands the commit message to its hook as
`.git/COMMIT_EDITMSG`, the global exclusion matched `.git/`, and the message
check therefore received an empty file list and reported `Skipped` with a zero
exit on every commit, while the grammar, the hook, and its stage were all
declared correctly. Reproduced by committing an over-limit subject on a clean
tree and by invoking the same hook on the same text at two paths, where only the
path differed. The entry was removed rather than narrowed, because
`pre-commit` takes its files from `git ls-files` and so never reaches that
directory at any other stage.

Installation is part of the same question. A bare `pre-commit install` installs
only the hook types the configuration names, so a stage declared here with no
hook type installing it is a check that cannot run on any clone that followed
the documented step. Every stage the configuration uses is named in its install
list, and `bash scripts/ws.sh setup` states a disposition for each of those
types rather than for the first one.

A member that owns a path only while a hand-kept list names it will drift from
the paths that exist. `.codex/` was absent from the `shell-lint` roots while the
exclusion also kept it from the hook, so a script stored there would have been
checked by nothing. The roots stay explicit, because a whole-tree walk would
also reach vendored and generated scripts this
repository does not own, and the list is bound to the shell files the
repository tracks so a script added outside it is reported instead of silently
unchecked.

###### 2. A type is formatted, linted, or neither

Each tracked file type is claimed by at most one formatter and by any number of
linters. A type that no formatter claims is not unformatted by oversight; it is
linted or left alone by decision. Adopting a formatter for a type that has none
reformats the existing corpus and is a change of its own, not a side effect of
another change.

###### 3. An unclaimed type is refused, not left open

A formatter that supports a type the enforcement point does not give it must be
refused in that formatter's own ignore or exclude file, so an invocation from an
editor, a hook, or an agent tool is a no-op rather than a silent rewrite. The
refused set is the complement of the claimed set, computed from the enforcement
point's own declaration.

###### 4. Refusing a tool is not adopting it

A configuration file that only excludes is a refusal, not an activation, and the
intake boundary in [Environment Readiness](../../docs/00.workspace/05.environment/0001-environment-readiness.md) does not
treat it as adding a linter, formatter, or stack manifest. A refusal declares no
rule, enables no check, and installs no dependency; removing it would let an
external tool rewrite files this repository never claimed. An activation is the
opposite in every respect: it declares rules, runs in the enforcement point, and
obliges the corpus to conform. A file that does both is an activation.

###### 5. A declaration that cannot take effect is removed

A configuration file naming a tool with no hook, no dependency, and no job here
is removed rather than kept as a statement of intent, unless it would take
effect after an intake activates its profile. A dormant declaration that an
intake would activate is kept and says what would activate it.

###### 6. Two declarations of one tool answer to one check

When a tool runs through both the enforcement point and a validation profile,
its version is pinned once or a check requires the two pins to agree. The same
holds for a list that restates another declaration's contents: it is derived
from that declaration, or a check binds it to the declaration.

###### 7. A skip is not a pass

A check that did not run is recorded as skipped, unavailable, or not-applicable,
never as a pass. A selected required tool that is unavailable or has the wrong
required version fails its check; a declared installation recipe supplies no
execution evidence. Where [Environment Readiness](../../docs/00.workspace/05.environment/0001-environment-readiness.md)
allows a missing optional tool to downgrade a check, the run names what it did
not execute; the downgrade governs the exit status, not the report.

##### Exceptions

A tool may be excluded from a pin-agreement check when its two declarations use
different numbering schemes and no promised relation joins them. The exclusion
states which schemes and why.

###### Approval and Review

This policy records no separate approver or review step for that exclusion.

#### Enforcement

##### Mechanisms

###### Verification

Run `python3 scripts/validation/delivery.py workflows` and
`bash scripts/ws.sh validate`. Check each formatter against its declared scope:
Prettier preserves its refused Markdown and YAML inputs and protected fixtures,
while read-only Ruff checks the Python files its hook claims and explicit
manual formatting writes only requested inputs. Confirm that claimed
types reach a formatting fixed point and that fixture exclusions resolve to
current files. `bash scripts/ws.sh format` attempts every selected hook and
returns nonzero when any hook reports a change or failure. A run missing an
optional linter names it rather than reporting an unqualified pass.

##### Limits

A local hook result is evidence only for its own invocation and input: a
developer's `core.hooksPath` may divert hooks, and an expected hook may be
absent or reference a missing script (section 1). Whether a failing hosted
check blocks integration is determined by server settings (section 1). A
declared installation recipe supplies no execution evidence, and a check that
did not run is never a pass (section 7).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. This
policy records no separate reviewer or approver.

##### Review Triggers

The front matter `version` and `updated` fields identify this
policy's current revision. This policy records no separate migration or adoption step.

###### Related Documents

- [Quality Standards](../../docs/00.workspace/04.quality/0005-quality-standards.md)
- [Environment Readiness](../../docs/00.workspace/05.environment/0001-environment-readiness.md)
- [CI/CD Workflow](../../docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- [Standards](../../docs/00.workspace/01.project/0001-standards.md)
- [CI Quality Check](../skills/ci-quality-check/SKILL.md)

## 적용과 확인

### 적용 방법

Application: [Rules](#rules).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
