---
title: "Environment Readiness"
version: "4.3.3"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-10"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Environment Readiness

## 문서 개요

### 목적과 독자

Document: Environment Readiness. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Defines the reusable workspace assets, local prerequisite classes, conditional stack profiles, and report-only checks needed before humans or agents execute repository workflows.

Define the workspace assets and local prerequisites required for humans and AI agents to run this project template safely. This rule keeps environment checks report-only: agents may identify missing tools, but must not install tools, mutate local configuration, or assume stack-specific dependencies before project intake declares them.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
follows the Stage 00 policy control in [Approval Boundaries](../04.quality/approval-boundaries.md).

##### Applies To

Applies to local shells and tools, provider runtimes, repository scripts, project-declared package/runtime stacks, `_workspace/**` staging data, and personal configuration that must remain outside governed source.

###### Exclusions

This policy records no exclusion: its scope statement names only where it
applies.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Agents checking the environment | Environment checks stay report-only: agents may identify missing tools, but must not install tools, mutate local configuration, or assume stack-specific dependencies before project intake declares them; the one exception is the workspace validation toolset of R16, installed only with `--apply` under the user's instruction (Objective) | `bash scripts/ws.sh setup` (report-only) | The retained setup report |
| R2 | Provider runtime surfaces | Local overrides, logs, auth state, and unapproved executable integrations are excluded from reusable runtime surfaces (Built-In Workspace Assets) | manual review | none |
| R3 | A prerequisite class is missing | Apply the class's failure semantics: missing core governance tools block reliable local validation and must be reported before closure; a missing selected-profile command blocks only a profile whose registered leaves require it; a missing or mismatched `jsonschema` blocks that selected leaf; a missing `pre-commit` blocks that explicit workflow; missing `gh` blocks local GitHub workflow actions only; missing documentation and lint tools downgrade to skip/warn unless the task explicitly requires that check; missing security tools may warn locally, but CI must fail closed when an active declared stack requires the scanner; missing derived stack tools block only stack-specific tasks and must be tied to declared intake or manifests (Local Prerequisite Classes) | `ws validate` prerequisite diagnosis for the selected profile | The setup report or prerequisite check result |
| R4 | `bash scripts/ws.sh setup` | Must remain non-mutating and must not install packages, write dotfiles, create environments, or change repository content (Local Prerequisite Classes) | manual review | The retained setup report |
| R5 | A GitHub Actions job | Each job must install the pinned prerequisites required by the profile or explicit workflow it invokes (`detect-secrets==1.5.0` for `task`, `full` or `release`; `pre-commit==4.6.2` for pre-commit; `jsonschema==4.10.3` for template-mode `regression`); installation in a separate job does not satisfy another job's prerequisite; active Python audit consumers install pip-audit in their own job; local setup remains report-only and the CI stack installer requires `CI=true` (Local Prerequisite Classes) | The CI jobs that invoke each profile | The consuming job's result |
| R6 | A tool found in a local path | Do not encode machine-specific paths as portable template requirements; do not mutate `.zshrc`, shell profiles, or global PATH from repository tasks; before automation depends on a local tool, verify it with `command -v <tool>` or invoke it through an explicit, task-local PATH prefix; prefer `bash scripts/ws.sh validate` for canonical repository validation (Local Tool Location Evidence) | manual review | none |
| R7 | A derived project activates a stack profile | Only after product/software and stack intake records the selection: intake must name the profile and concrete tool choices before stack manifests, package manager files, framework directories, or stack-specific CI jobs; detection does not replace the intake record; `ws setup` must not install optional profile tools or fail the base template because they are missing; derived projects must update root `README.md`, stage READMEs, `.env.example`, `DESIGN.md` when UI is in scope, and GitHub metadata; CI/CD must remain governance-only in the base template and become stack-specific only in a derived project or a reviewed template extension (Conditional Technology Stack Profiles) | manual review | The intake record |
| R8 | Local-only surfaces | Must not be copied into reusable template policy or committed as portable defaults; delete scratch/comparison/backup artifacts before closure; agents must not read credentials or promote local state into governance documents without explicit user approval and a clear task need (Local-Only Surfaces) | manual review | none |
| R9 | Choosing a readiness check | Use the smallest applicable check; `bash scripts/ws.sh format` runs mutating hooks only with explicit intent and the resulting diff is reviewed before handoff; `bash scripts/ws.sh validate-distribution` must pass on the prepared `main` release skeleton (Readiness Checks) | The commands in the Readiness Checks table | The command result |
| R10 | A provider-native change | Record it as covered by the staged secret scanners plus the always-run document and governance check; a hook that must not rewrite a generated adapter names that path itself (Enforcement Coverage of Provider-Native Paths) | The staged secret scanners and `validate-docs-schema` | The recorded coverage |
| R11 | Before closing a task | Stop and resolve when any listed condition applies: a missing core prerequisite the task depends on; a missing binary the selected profile requires when its evidence is required; a selected validation or explicit pre-commit invocation lacking a required tool or version in the consuming job; a tool installed or configuration mutated from `ws setup`, or outside `.workspace-env/` by `ws env`; `ws validate` mutating repository files; a formatter/fixer hook mutating files without explicit intent or with an unreviewed diff; a stack-specific tool treated as required before intake declares the stack; a profile-specific directory, manifest, CI job or tool added before intake activates the profile; local-only surfaces committed, copied into reusable policy, or used as canonical runtime authority; optional missing tools presented as proof that the base template is invalid without a declared task or stack (Hard Stops) | manual review | none |
| R12 | A task touches setup, validation, local tooling, runtime readiness, bootstrap, CI portability, or agent-environment consistency | Load this rule; run `bash scripts/ws.sh setup` when tool availability is unknown or relevant; classify missing tools by the Local Prerequisite Classes table before deciding whether the task is blocked; inspect prerequisites directly with `python3 scripts/validation/profiles.py check-prerequisites <profile>` only when needed, not solely for handoff; select affected checks under Git Workflow and Quality Standards; missing required tools or versions leave the selected validation failed or incomplete; check `pre-commit` separately before an explicit pre-commit workflow; in final handoff record final-input evidence and the review its Review risk requires, and label skipped or non-applicable checks `skipped` or `N/A`, neither being a pass (Procedure) | `bash scripts/ws.sh setup`; `python3 scripts/validation/profiles.py check-prerequisites <profile>`; `bash scripts/ws.sh validate` | Final-input evidence in handoff |
| R13 | Maintaining setup and reusable files | Keep setup commands report-only and non-mutating, with `ws env` as the only install path; do not add default application stack requirements to the base template; do not encode personal paths, local usernames, host-specific paths, secrets, or private endpoints in reusable files; keep each common policy in its one owner, workspace (W) policies under `docs/00.workspace/**` and agent-execution (A) and enforcement (I) policies, roles and Skills under `.agents/**`, with each provider's native runtime folder routing to them without copying them; update this rule, `scripts/setup/setup-environment.sh`, and `scripts/README.md` together when the prerequisite classes change (Constraints) | manual review | none |
| R14 | Environment availability needs inspection, or a prerequisite or workflow contract changes | Use `bash scripts/ws.sh setup` and retain its report without installing or reconfiguring tools; exercise the affected prerequisite or workflow checks; preserve local commit and server candidate checks at their required stages; missing required tools or versions remain failures or incomplete evidence (Verification) | `bash scripts/ws.sh setup`; the affected checks | The retained report and check results |
| R16 | Installing, updating or removing the workspace validation toolset | Linux `env install\|update\|remove --apply` manages only `.workspace-env/venv`; native Windows `env install --apply` supports first installation only under `.workspace-env/windows-managed/venv`. Both use the committed hash lock without dependency resolution, user pip configuration or cache, refuse foreign toolsets, and require the user's instruction for `--apply`; Windows update and removal remain unsupported (Workspace Validation Environment) | `scripts/setup/validation-env.py`; validation environment tests | The command result |
| R17 | Validating a commit in isolation | `bash scripts/ws.sh env run` clones the commit's tracked files into an owner-marked run directory and runs the selected profile inside bubblewrap with a read-only `/usr` and `/etc`, empty `/home` and `/tmp`, no `/run`, new network, process and user namespaces, a cleared environment and only the workspace toolset, under mandatory user systemd resource limits; a finished, failed or stopped run removes its own directory, and `cleanup --apply` removes only this workspace's orphaned runs; no container runtime is used (Workspace Validation Environment) | `scripts/setup/validation-env.py`; validation environment tests | The run result |
| R18 | Claiming the isolated run's boundary | `bash scripts/ws.sh env selftest` must show its positive controls working and every denial holding; a host that cannot start the sandbox leaves isolated-run acceptance blocked, not passed; a sandboxed local run is not GitHub-hosted PR check evidence (Workspace Validation Environment) | `bash scripts/ws.sh env selftest` | The selftest result |
| R15 | An optional tool is unavailable | It may be classified unavailable when the task records the affected checks and a safe fallback; missing required tools, credentials, or runtime evidence must remain blockers rather than simulated readiness (Exceptions) | manual review | The task's record of affected checks and fallback |

The rule text below is canonical; this table is its index.

###### Built-In Workspace Assets

The base template provides these reusable assets:

- Root routers: `AGENTS.md`, `CLAUDE.md`, `README.md`, and `DESIGN.md`.
- Canonical governance surface: workspace (W) policies under
  `docs/00.workspace/**`; agent-execution and enforcement policies, roles,
  providers, and governed Skills under `.agents/**`.
- Provider runtime surfaces: `.codex/README.md` and `.codex/agents/*.toml`
  for Codex/GPT; `.claude/settings.json`, `.claude/agents/*.md`, and
  `.claude/hooks/**` for Claude. [Provider Support](../../../.agents/governance/provider-support.md)
  owns repository adoption and its runtime evidence boundary. Local overrides,
  logs, auth state, and unapproved executable integrations are excluded from
  reusable runtime surfaces.
- Canonical document templates under `docs/99.templates/**`.
- The Stage 98 Archive catalog; former bodies live in Git history. Release
  output keeps only the registered empty catalog router.
- Workspace commands, setup, bootstrap, validation, docs, CI, QA, harness, and generation helpers under `scripts/**`.
- Clean release-template skeleton README guides and folder `AGENTS.md` routers selected by the distribution validator on `main`.

###### Local Prerequisite Classes

| Class | Tools | Required When | Failure Semantics |
| --- | --- | --- | --- |
| Core governance runtime | `git`, `bash`, `python3`, `rg`, Python `yaml` module | Every maintained template workspace and normal agent session | Missing tools block reliable local validation and must be reported before closure. |
| Selected-profile validation runtime | `detect-secrets-hook` 1.5.0 | `task`, `full`, and `release` validation profiles, which include the governed secret scan | A missing command blocks only a profile whose registered leaves require it. `ws validate` diagnoses selected-profile prerequisites before starting validators. |
| Template maintenance contract-test runtime | Python `jsonschema` module 4.10.3 | Template-mode `regression` validation, whose `contract-tests` leaf checks JSON Schema semantics, and the direct command `python3 scripts/docs/project-template-definitions.py` | A missing or mismatched module blocks that selected leaf. `full`, `release`, and derived-mode `regression` do not inherit this maintenance-only prerequisite. |
| Explicit pre-commit workflow | `pre-commit` 4.6.2 | `pre-commit run --all-files` or another command that invokes pre-commit directly | A missing command blocks that explicit workflow; reading `.pre-commit-config.yaml` in a contract test does not make `pre-commit` a validation-profile prerequisite. |
| Workspace validation toolset | The tools and Python modules pinned in `scripts/setup/validation-env.lock`, at the repository's own pins | `bash scripts/ws.sh env run` and `selftest`, which see no host tool outside `/usr` | A missing or stale toolset blocks only `ws env run`; `ws env install --apply` provides it under R16. |
| Review and publishing | `gh` | Local PR creation, PR inspection, and CI status review | Missing `gh` blocks local GitHub workflow actions only; it does not make the template invalid. |
| Documentation and lint | `markdownlint-cli2`, `yamllint`, `shellcheck`, `mkdocs` with the theme `mkdocs.yml` declares | Optional local linting or docs-site build/serve | Missing tools downgrade to skip/warn unless the task explicitly requires that check. The site build needs both the command and the configured theme, so `ws setup` reports them separately; the command alone is not the prerequisite. |
| Security and dependency audit | `bandit`, `pip-audit`, `gitleaks`, `trivy` | Explicit local security validation or active stack manifests | Missing tools may warn locally, but CI must fail closed when an active declared stack requires the scanner. |
| Derived stack runtime | Any language, framework, package manager, emulator, SDK, database, or deployment tool declared by intake | Only after a derived project adopts the corresponding stack | Missing tools block only stack-specific tasks and must be tied to declared intake or manifests. |

`bash scripts/ws.sh setup` is the canonical local report command for these classes. It must remain non-mutating and must not install packages, write dotfiles, create environments, or change repository content.

GitHub Actions jobs are isolated consumers. Each job must install the pinned
prerequisites required by the profile or explicit workflow it invokes. A
`task`, `full`, or `release` profile consumer installs the repository-governed
`detect-secrets==1.5.0` pin; a job that invokes pre-commit installs
`pre-commit==4.6.2`. Installation in a separate job does not satisfy another
job's prerequisite. A job selecting template-mode `regression` also installs
`jsonschema==4.10.3` for its maintenance contract tests; `full` and `release`
do not require that module through profile selection.

The release profile retains reusable validation leaves on a prepared skeleton
and omits the maintenance contract-test corpus. Active Python audit consumers
install pip-audit in their own job. The separate security wrapper's consumers
install Bandit and declared JS dependencies when their manifests apply. Local
setup remains report-only; the CI stack installer requires `CI=true`.

###### Local Tool Location Evidence

Maintainers may have additional tools in local paths such as `~/.local/bin`,
but availability in one checkout or shell is not portable evidence that the
command is available to repository automation.

Treat such paths as local evidence only:

- do not encode machine-specific paths as portable template requirements
- do not mutate `.zshrc`, shell profiles, or global PATH from repository tasks
- before automation depends on a local tool, verify it with `command -v <tool>`
  or invoke it through an explicit, task-local PATH prefix
- prefer `bash scripts/ws.sh validate` for canonical repository validation

###### Restricted Review Execution

A high-risk agent review uses an actually restricted parent, not the writable
implementation session with a different role label. Select one supported native
route, expose only the required source snapshot read-only and a distinct owned
scratch path, and withhold operational credentials, runtime sockets and arbitrary
tool network access. Provider authentication/model transport belongs to the
execution layer; it does not grant task tools general external communication.

Resolve runtime binaries dynamically and grant only their required read-only
installation paths. Do not expose a home or authentication store to task tools
merely because a runtime binary is installed beneath the home. A restrictive
profile that cannot launch is failed preparation, not a completed review.
Nested runtime restrictions may require a separate approved host-launched parent
whose own restrictions still apply; never fix that by bypass flags or widening
source writes. The provider notes own exact supported invocation mechanics.

Observe normal source reads, denied writes to a writable dummy target, protected
dummy reads where required, and actual new-context review results. Never probe a
real secret to test a restriction. Distinguish the command sandbox, native file
tools, MCP/apps, hooks and provider backend. A tool allowlist alone proves no OS
boundary; a shell-only denial proves no file-tool or hook denial. Disable
unneeded surfaces through supported settings and report precisely what remains.

The owning Task binds observations to the actual executable/version, selected
configuration and surface, source and account availability, resource/cancellation
controls and output. Reuse equivalent success once. Native capability evidence
is not a per-commit paid check or a mandate for every change to use two providers.
Record enforced, failed, unobserved or unsupported separately from source-write
outcome and semantic verdict. Missing construction may defer only that actual
observation to its named environment owner; a known unsafe boundary stays a
repair, not an unobserved success. Current account/model limits and any narrower
execution cap remain in force; unobserved monetary use is not zero cost.

###### Conditional Technology Stack Profiles

The base template does not ship an application stack. Derived projects may
activate one or more of the profiles below only after product/software and
stack intake records the selection. These profiles define the environment,
structure, QA, and CI/CD expectations that must be made project-specific in the
derived repository.

| Profile | Intake Must Declare | Environment / Structure | QA / Testing | CI/CD Baseline |
| --- | --- | --- | --- | --- |
| Backend - Node.js / Express.js | Node version, package manager (`npm`, `pnpm`, or `yarn`), framework, API style, persistence, deployment target | `package.json` plus lockfile; source/test directories chosen by the derived project; `.env.example` placeholder names only after dependencies are known | ESLint or equivalent, Prettier or formatter, unit/integration tests, API contract tests when public endpoints exist | GitHub Actions with `actions/setup-node`, deterministic install from lockfile, lint, test, build/typecheck when present |
| Backend - Python / Django / FastAPI | Python version, package manager (`pip`, `uv`, `poetry`, or equivalent), framework, app/server entrypoint, database/migration strategy | `pyproject.toml` or `requirements.txt` plus lock strategy; framework-specific settings generated by the derived project, not this template | Ruff/flake8-equivalent lint, Black/Ruff format policy, pytest/unittest, type check when adopted, migration checks for Django | GitHub Actions with `actions/setup-python`, dependency install, lint, tests, coverage, security audit when manifests exist |
| Frontend - React / Next.js | Node version, package manager, React or Next.js, rendering mode, browser support, design-system owner | `package.json` plus lockfile; app/source routes generated by the derived project; `DESIGN.md` initialized before UI work | ESLint, Prettier, TypeScript check when used, unit/component tests, Playwright or equivalent for critical flows | GitHub Actions with setup-node, install, lint, test, build, browser tests when configured |
| Mobile - React Native / Flutter | Runtime (`react-native` or Flutter), target platforms, native build requirements, signing/secret strategy | React Native uses Node package manager plus native project files; Flutter uses `pubspec.yaml`; platform folders are created only in derived projects | Framework lint/format, unit/widget tests, emulator or device tests when required | GitHub Actions may run JS/Flutter checks; platform build/signing jobs require protected environments and secrets |
| Data Analysis - Python | Python version, package manager, notebook/script policy, data source classification, privacy constraints | `pyproject.toml`, `requirements.txt`, or notebook environment manifest; data folders and notebooks must follow the [Data Handling control](../04.quality/data-handling.md) | Ruff/format policy, pytest for reusable logic, notebook validation when notebooks are committed, data quality checks when pipelines exist | GitHub Actions with setup-python, dependency install, lint/test, data-quality jobs only with non-sensitive test fixtures |
| Testing / QA | Test frameworks, coverage targets, lint/format tools, fixture strategy, acceptance criteria | Tests live beside the adopted stack's structure; no template test tree is generated before stack intake | Project-declared coverage scope, risk, baseline, measurement environment and explicit threshold apply after active implementation stack manifests exist; RED-GREEN-REFACTOR evidence is required for `impl` tasks | CI must run stack-appropriate lint, format/check, tests, coverage, and artifact upload only when relevant |
| GitHub Actions CI/CD | CI target, deployment target, environments, approval requirements, secret storage | Base workflows remain governance-focused; derived workflows add stack jobs only after manifests and intake justify them | Workflow validation must pass; deployment jobs need rollback and operations docs | Protected environments and required reviewers are mandatory before real deployment pipelines promote to staging or production |

Profile activation rules:

1. Intake must name the profile and concrete tool choices before the project
   creates stack manifests, package manager files, framework directories, or
   stack-specific CI jobs.
2. `scripts/lib/stack-discovery.*` may detect manifests after they exist, but
   detection does not replace the intake record.
3. `ws setup` may report optional profile tools, but it must not install them
   or fail the base template because they are missing.
4. Derived projects must update root `README.md`, stage READMEs, `.env.example`,
   `DESIGN.md` when UI is in scope, and GitHub metadata to describe the selected
   profile as the project baseline.
5. CI/CD must remain governance-only in the base template and become
   stack-specific only in a derived project or a reviewed template extension.

###### Local-Only Surfaces

The following surfaces must not be copied into reusable template policy or committed as portable defaults:

- `.claude/settings.local.json`
- User-level Codex credentials or OAuth stores such as `~/.codex/.credentials.json`
- Unapproved provider hooks, MCP servers, and executable integrations
- `_workspace/**`
- `.agent-work/**`
- Repository files named with `temp_`, `_new`, `_old`, or `_backup`; delete
  scratch/comparison/backup artifacts before closure instead of committing or
  preserving them as local-only policy.
- `secrets/**`
- Credential files, auth databases, shell history, local logs, private keys, tokens, or machine-specific absolute paths

Agents may mention these paths as local-only examples, but must not read credentials or promote local state into governance documents without explicit user approval and a clear task need.

###### Workspace Validation Environment

On Linux, `scripts/setup/validation-env.py`, reached through
`bash scripts/ws.sh env`, gives this workspace an installable toolset and an
isolated validation run. The user approved it on 2026-11-18 with a hash-locked
toolset in the Git-ignored `.workspace-env/` of the main worktree.

On native Windows, `env install --apply` creates a first Python 3.12 toolset in
the main worktree at `.workspace-env/windows-managed/venv`. It pins existing
NTFS ancestors and the lock file, checks the protected owner, system and administrator ACL, holds an
exclusive byte-range lock and installs only hash-locked wheels. It verifies
tool versions before publishing an exclusive completion marker. Existing foreign
or incomplete directories are not overwritten; recoverable completed installs
are rechecked before their completion marker is published. Windows update and
remove verify the owner, protected ACL and exclusive lock. An update retains the
previous environment until the new locked toolset is verified; an interrupted
update rolls back or finishes cleanup according to its recorded state. Removal
rejects linked entries and resumes owned cleanup after interruption. The
private directory and ownership lock remain as a tombstone for safe reinstall.
`env cleanup`, `env run` and `env selftest` remain unsupported on Windows.

On Windows, `ws validate` requires an installed managed Python toolset and keeps
its directory and executable pinned and its lock held while checks run. An absent,
unsafe or incomplete toolset fails closed and never falls back to another Python.
The validation child must join an owned kill-on-close Job Object before executing;
on completion or cancellation its remaining processes are stopped before the
toolset lock is released. This provides process cleanup, not systemd resource limits.
The managed Python environment is not an
isolation boundary: external Node, ShellCheck and other executables still come
from the caller's PATH and need their own trusted installation and validation.
`env doctor` reports the managed toolset status and whether the parent grants
untrusted write access. A parent without such grants is still `unverified` by
that ACL diagnostic alone; it does not prove safe ancestry or race resistance.
Do not change an existing directory's ACL as an implicit side effect of validation.

The optional Bandit scanner has a separate hash lock, `scripts/setup/bandit.lock`.
After explicit authorization to install it, create a repository-local Python
3.12 virtual environment and install with `pip --isolated install --require-hashes
--no-deps --only-binary=:all: -r scripts/setup/bandit.lock`. For example, use
`.workspace-env/bandit312/Scripts/python.exe` on Windows or
`.workspace-env/bandit-linux/bin/python` on Linux, and put the corresponding
`Scripts` or `bin` directory on PATH when running `scripts/qa/validate-security.sh`.
These separate environments are not covered by the managed toolset's ACL or
lock; secure their location independently. Bandit is not installed by `ws setup`.

- `doctor` reports the host, whether bubblewrap can start an isolated child,
  the toolset and the owned runs. It changes nothing.
- `install`, `update` and `remove` act only with `--apply` and only on the venv
  this workspace owns, under an exclusive lock that a running validation also
  respects. Install requires the system interpreter under `/usr`, builds the
  venv in place from the hash lock with wheels only and user pip
  configuration and caches ignored, and restores the previous venv when it
  fails or is stopped; a later install recovers one that was killed.
- `run` resolves one commit where the caller stands, fetches that commit and
  its history into a run directory under a private, user-owned
  `<temp>/project-template-env-<uid>/`, holds the run's lock and marks it
  with this workspace, and runs `ws validate --profile <p>` inside bubblewrap.
  The clone holds no other branch, stash, remote, memory, capture, environment
  file or toolset. The sandbox root is read-only, with `/usr` and only the
  loader, user, time zone and Python entries of `/etc`; it sees no host home,
  no `/run` and therefore no container socket, no network, no inherited
  environment variable and no caller input. Bubblewrap older than 0.7 runs the
  same sandbox without the tmpfs size limits. The repository sits at
  `/work/repo`, below the writable bind, with the published `origin/main` ref
  and a synthetic Git identity in the sandbox home. `run` offers the `fast`
  and `task` profiles. `full`, `release` and `regression` need Node
  (prettier and Node-based contract tests), which the Python toolset does not
  hold, and `lint-format` needs a pinned base commit, so they are not
  offered. Admission and startup follow the shared resource rules below. The
  run removes its owned resources when it ends, fails, times out or is stopped;
  uncertain cleanup retains its reservation for recovery.
- `selftest` runs a probe in the same sandbox. Writing in the clone and `/tmp`
  and loopback networking must work, and with the toolset installed every tool
  must run inside; writing `/usr`, `/etc` or the toolset, reaching an external
  address or resolving a name must fail; the host home, credential
  directories, the original repository beyond the bound toolset, host-wide
  `/etc` configuration, runtime sockets, runtime archives, refs other than the
  published `origin/main`, remotes, secret-named variables and the caller's
  input must be absent, and the repository root must not be a mount point.
- `cleanup --apply` recovers this workspace's verified runs after checking
  process identity and the owned systemd scope. A free lock or expired lease
  alone proves no resource has stopped. It removes contents first and marker
  last, preserving unmarked, foreign or uncertain resources.

Both this command and `scripts/harness/parallel-dispatch.py` use the same
private host-user admission pool through `scripts/lib/execution_resources.py`.
Changing a run directory, dispatcher state directory or temporary-directory
environment variable does not create another resource allowance. Linked Git
worktrees share the main root's common-directory identity; independent clones
have separate workspace identities but still consume the same host pool.

The pool admits at most two executions, reserving CPU2, memory8GiB and owned
disk4GiB in aggregate. Each execution reserves CPU1, memory4GiB and owned
disk2GiB; a dispatcher unit may name a smaller `budget`, and a provider worker's prompt and event log count against its owned disk. Finite authoring commands are limited to3600 seconds. Each child
must enter a user systemd scope with actual CPUQuota and MemoryMax limits;
missing enforcement rejects startup instead of falling back to an unlimited
process. The supervisor checks its effective CPU and memory cgroup limits,
remaining deadline and measurable owned disk before launching the payload;
an unreadable owned subtree fails closed. Disk reservations and an owned-path/log watchdog police the recorded
trees; they are not a filesystem quota or protection against arbitrary writes
elsewhere by trusted dispatcher commands. Controller overhead is outside the
worker scopes, so these limits do not claim whole-host isolation.

The dispatcher's final patch is a durable caller-owned deliverable. Before
publication its bytes count against the execution's owned-disk allowance and
its temporary file stays inside a recorded owned path. Atomic transfer to the
reported output path ends temporary execution ownership; persistent caller
storage thereafter is not an execution reservation or an archive quota.

Before a child starts, atomic intent records bind its workspace, owner identity,
resource reservation and deterministic scope identity. A startup gate prevents
payload execution until the parent's started record is durable. A supervisor
inside the owned scope enforces the remaining deadline and disk budget even
if the initiating parent is killed. Recovery verifies scope ownership and
process start identity, including descendants whose original leader exited;
it releases capacity only after owned processes and paths are gone. Failed or
unknown cleanup keeps capacity reserved and reports the blocker. Dispatcher
worktrees separate Git changes; arbitrary dispatcher commands gain no file or
network sandbox merely from their role or worktree name.

Native capability evidence may be reused only with matching binary version,
permissions and execution boundary. P06 records actual Codex parent/child
read-only enforcement and the approved Claude file-tool observation separately
from shell isolation. P08 and P12 carry the selected existing account/model,
at most600 seconds, up to6 turns where supported, at most2 concurrent contexts
and the stricter account allowance into their representative native runs.
No new subscription, billing change or repeated per-commit paid probe follows
from an environment check. Provider hooks, MCP and file tools require their
own applicable boundary; a worktree or shell-only sandbox proves none of them.

The configured development workspace and the distributable template are
different inputs. Release preparation projects provider choices to the existing
`intake` state. A temporary independent instance must pass report-only setup,
bootstrap, representative common document creation and selected validation,
then be removed. This proof neither publishes nor resets `main`; the final
transition remains with P17 and human acceptance with P16.

The template profile has no container or cluster stack, so no service is
started and the host's Docker daemon, which may run the user's own services,
is never used. Docker and Kubernetes workspaces define their own selected
service environments.

###### Readiness Checks

Use the smallest applicable check:

| Scenario | Command | Expected Interpretation |
| --- | --- | --- |
| Local prerequisite report | `bash scripts/ws.sh setup` | Reports required, optional, and conditional tools without mutating the workspace. |
| Task-scoped validation | `bash scripts/ws.sh validate --profile task` | Requires `detect-secrets-hook` on `PATH` for the repository-wide secret read, and runs the work-unit read-only profile. |
| Changed worktree validation | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author --plan` | Reports selected leaves and tools without executing checks or installing prerequisites. General current Markdown selects document profiles, relations, links and lifecycle; authority, implementation or unknown scope expands within the selected stage. The commit hook selects `--stage commit` against the final index and staged configuration with read-only checks. Author-stage worktree evidence does not replace that input. |
| Full template validation | `bash scripts/ws.sh validate` | Requires the selected tools, including `detect-secrets-hook`; the maintenance contract tests and their Python `jsonschema` 4.10.3 prerequisite belong to `--profile regression`. Missing prerequisites fail before the registered read-only leaves run. The legacy `fast` profile remains available but is not the commit-path selector. |
| Explicit pre-commit validation | `pre-commit run --all-files` | Requires `pre-commit` on `PATH`; this workflow remains separate from profile prerequisite discovery. |
| Local Git hook activation report | `bash scripts/ws.sh setup` | Reports where hooks resolve, whether a `pre-commit` hook is installed, and whether a repository hook references a missing script. Report-only; it never changes user-owned hook or Git configuration. |
| Repository formatting | `bash scripts/ws.sh format` | Runs mutating formatter/fixer hooks only with explicit intent; review the resulting diff before handoff. |
| Parallel contract pre-check | `python3 scripts/qa/contract-shards.py [--jobs <n>]` | Runs the test set of the `regression` profile's `contract-tests` leaf in disjoint module groups, and runs alone after them every module that declares `MUTATES_LIVE_TREE = True`. A failing or killed group, a module that cannot be imported, an empty discovery or a count different from discovery fails it. Groups do not share one interpreter, so the leaf stays the authoritative gate. |
| Scoped security evidence | `bash scripts/qa/validate-security.sh` | Runs separately when security-sensitive scope requires it; it is not silently inserted into `ws validate`. |
| Derived project after bootstrap | `bash scripts/ws.sh validate-derived` | Adds strict derived-project placeholder and metadata validation. |
| Release-template skeleton | `bash scripts/ws.sh validate-distribution` | Must pass on prepared `main` release skeleton; branch-aware raw `dev` may report maintenance history as dev-only exclusions; the empty catalog router remains required. |
| Workspace validation environment | `bash scripts/ws.sh env doctor`, then `env selftest` and `env run --profile <p>` | `doctor` only reports. `selftest` must pass before a sandboxed run is trusted. `run` validates a clean clone of one commit and its history in isolation; tools outside `/usr` and the toolset, such as Node-based linters, are reported as not run. |
| Release-template reusable checks | `bash scripts/ws.sh validate --profile release` | Runs existing document, runtime, delivery, lint, and security leaves against the skeleton without maintenance contract tests. Requires complete Git history for issued-identity checks. |

###### Enforcement Coverage of Provider-Native Paths

The enforcement point no longer excludes `.claude/**` and `.codex/**` from its
file list, so the filename-passing hooks receive provider-native paths like any
other tracked file. A commit touching only those paths reaches the secret
scanners directly, which is what the exclusion previously prevented.

The exclusion existed to keep formatters away from generated adapters. It was
removed only after every hook was run against the whole provider corpus in an
isolated copy and none of them reported a defect or rewrote a file, so the two
roots were being hidden from the scanners without protecting anything. The
formatter boundary that still matters is declared per hook rather than globally,
so a hook that must not rewrite a generated adapter names that path itself.

`validate-docs-schema` keeps `always_run: true` and passes no filenames, so the
document and governance checks still observe the whole workspace on a
provider-only commit. What changed is that the whole-workspace secret read no
longer has to run there to give that commit any secret coverage at all. Record a
provider-native change as covered by the staged secret scanners plus the
always-run document and governance check.

###### Hard Stops

Stop and resolve before closing the task when any of these conditions apply:

- A core governance runtime prerequisite is missing and the task depends on repository inspection, docs validation, or script validation.
- A binary required by the selected validation profile is missing when that profile's evidence is required.
- A selected validation or explicit pre-commit invocation lacks a required tool or its required version in the consuming job. Installation recipes and setup-step order are not separate QA checks; actual availability and failure propagation follow CI/CD Workflow.
- A tool is installed or local configuration is mutated from `ws setup`.
- `ws validate` mutates repository files instead of failing read-only; formatting/fix behavior belongs in `ws format`.
- A formatter/fixer pre-commit hook mutates files without explicit intent or the resulting diff is not reviewed.
- A stack-specific tool is treated as required before `project-initialization-intake.md` declares the stack.
- A profile-specific directory, manifest, CI job, linter, formatter, test runner, emulator, SDK, database, or deployment target is added before intake activates the profile. A configuration file that only refuses a tool is not an activation; see [Formatting and Linting Ownership](../../../.agents/governance/formatting-and-linting.md) section 4.
- Local-only surfaces are committed, copied into reusable policy, or used as canonical runtime authority.
- Optional missing tools are presented as proof that the base template itself is invalid without tying them to a declared task or stack.

###### Role definition

- Applies to all AI agents and maintainers validating whether the template can be used or maintained locally.

###### Procedure

1. Load this rule when a task touches setup, validation, local tooling, runtime readiness, bootstrap, CI portability, or agent-environment consistency.
2. Run `bash scripts/ws.sh setup` before environment-sensitive work when tool availability is unknown or relevant to the requested change.
3. Classify missing tools using the Local Prerequisite Classes table before deciding whether the task is blocked.
4. Run `python3 scripts/validation/profiles.py check-prerequisites <profile>` when prerequisite status must be inspected directly; select the profile from the current registry. `ws validate` performs the same check for the selected profile, so do not repeat it solely for handoff or infer availability from a user-specific installation path.
5. Select affected checks under [Git Workflow](../03.process/git-workflow.md) and [Quality Standards](../04.quality/quality-standards.md); `bash scripts/ws.sh validate` remains the complete local route when impact requires that scope. Missing required tools or versions leave the selected validation failed or incomplete. Check `pre-commit` separately before invoking an explicit pre-commit workflow.
6. In final handoff, record applicable final-input evidence and the review its Review risk requires, retaining valid observations and refreshing affected checks. Unknown impact requires broader verification; handoff alone does not. Label skipped or non-applicable checks as `skipped` or `N/A`; neither is a pass.

###### Constraints

- Keep setup commands report-only and non-mutating.
- Do not add default application stack requirements to the base template.
- Do not encode personal paths, local usernames, host-specific paths, secrets, or private endpoints in reusable files.
- Keep each common policy in its one owner: workspace (W) policies under
  `docs/00.workspace/**`, and agent-execution (A) and enforcement (I)
  policies, roles and Skills under `.agents/**` (SDLC Responsibility Layers).
  Each provider's native runtime folder (`.claude/**`, `.codex/**`) must route
  to these owners without copying them.
- Update this rule, `scripts/setup/setup-environment.sh`, and `scripts/README.md` together when the prerequisite classes change.

##### Exceptions

Environment Readiness may classify an optional tool as unavailable when the
task records the affected checks and a safe fallback. Missing required tools,
credentials, or runtime evidence must remain blockers rather than simulated
readiness.

###### Approval and Review

This policy records no separate approver for that classification. The task
records the affected checks and the safe fallback, as the condition above
states.

#### Enforcement

##### Mechanisms

###### Verification

Use `bash scripts/ws.sh setup` when environment availability needs inspection and retain its report without installing or reconfiguring tools. Confirm that it distinguishes selected-profile tools from `pre-commit` for the explicit hook workflow. Exercise the affected prerequisite or workflow checks when their contracts change; a selected profile already performs its prerequisites. Final-input evidence and any broader profile selection follow Git Workflow, Quality Standards and [Postflight](../04.quality/postflight.md). Preserve local commit and server candidate checks at their required stages. Missing required tools or versions remain failures or incomplete evidence; installation declarations supply no substitute execution result.

##### Limits

Availability of a tool in one checkout or shell is not portable evidence that
the command is available to repository automation (Local Tool Location
Evidence). Stack discovery may detect manifests, but detection does not replace
the intake record (Conditional Technology Stack Profiles). Installation
declarations supply no substitute execution result, and a skipped or
non-applicable check is not a pass (Verification; Procedure). The isolated run
depends on bubblewrap and on the host allowing it to create user namespaces;
its boundary is the one `selftest` observes on that host, it shares the host
kernel, and it does not establish that a GitHub-hosted PR job ran (Workspace
Validation Environment).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records.
[Approval Boundaries](../04.quality/approval-boundaries.md) requires approval before a Stage 00
policy changes authority, lifecycle, form, runtime route, permission, hook, or
model selection. This policy records no separate reviewer.

##### Review Triggers

The front matter `version` and `updated` fields identify this
policy's current revision. An amendment updates its affected consumers under the same scope, as
[Approval Boundaries](../04.quality/approval-boundaries.md) requires.

###### Related Documents

- [Bootstrap Governance](../../../.agents/governance/bootstrap.md)
- [Preflight Checklist](../../../.agents/governance/preflight.md)
- [Harness Library](../../../.agents/governance/harness-library.md)
- [Template Document Lifecycle](../03.process/template-document-lifecycle.md)
- [Approval Boundaries](../04.quality/approval-boundaries.md)
- [Common Agent Governance](../../../.agents/README.md)
- [Scripts & Utilities](../../../scripts/README.md)
- [Workspace Router](../../../AGENTS.md)
- [Claude root adapter](../../../CLAUDE.md)

## 적용과 확인

### 적용 방법

Application: [Rules](#rules), [Procedure](#procedure).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
