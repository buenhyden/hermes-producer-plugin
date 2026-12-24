---
title: "Provider Support Matrix"
version: "8.6.1"
type: "governance/provider"
status: "active"
owner: "Governance Architect"
updated: "2026-12-24"
scope: {"subject": "hermes-producer-plugin provider support", "layer": "provider"}
---
# Provider Support Matrix

## 내용 계약

### 본문과 규칙

#### Purpose

Separate product support, repository adoption and execution evidence for common
governance capabilities in Claude, Codex and Antigravity.

#### Runtime Surface

This matrix covers `.claude/**`, `.codex/**`, the two root routes, and common
validation through `bash scripts/ws.sh validate`.

The adopted Codex surface is `.codex/README.md`, the authored
`.codex/role-projections.json`, generated `.codex/agents/*.toml` and
`.codex/config.toml`. That config contains only `[memories]` with
`generate_memories = false` and `use_memories = false`, so native Codex memory
never becomes a second, provider-private context store; any other key fails
`scripts/validation/runtime_contracts.py`. It declares no main-session model,
reasoning effort, sandbox or other native feature through repository settings.
Codex applies a project config only in a trusted project, and user or managed
configuration can still override it; the static check does not prove the
effective session setting. User and external runtime
configuration remains outside this surface and must be preserved.

#### Provider Mapping

| Capability | Claude | Codex/GPT | Common authority |
| --- | --- | --- | --- |
| Root instruction | native `CLAUDE.md` imports the common `AGENTS.md` | native `AGENTS.md` hierarchy | Stage 00 bootstrap and policies |
| Folder instruction | each folder `CLAUDE.md` imports its sibling `AGENTS.md`; the root closest-folder rule is the fallback | the native hierarchy loads root to working directory; the advisory PreToolUse hook delivers routers below it | upstream ADR-0015 folder routers; links only to owners |
| Role adapter | generated native `.claude/agents/*.md`; static contract checked | generated native `.codex/agents/*.toml`; static contract checked | common role/class manifest, native sources, canonical roles and model policy |
| Role permission | `tools` allowlist on every role; `code-reviewer` has Read, Grep and Glob | inherits the parent session sandbox and approvals; role files declare no session permissions | canonical `Allowed Changes`, projected through native sources |
| Hooks | adopted advisory SessionStart, Git delivery guard, session capture and separate native request intake on UserPromptSubmit; folder routers arrive through folder `CLAUDE.md` imports | adopted folder router, session capture, SessionStart analysis notice and separate native request intake on UserPromptSubmit in `.codex/hooks.json`; project and exact hook trust still apply | native events route to the common [handoff procedure](../prompts/agent-handoff.md#native-request-intake); context delivery is not user display or authorization |
| Skills | generated `.claude/skills/*/SKILL.md` routes; explicit invocation requested | common `.agents/skills/*/SKILL.md`; implicit invocation disabled in generated metadata | common body and provenance under `.agents/skills/`; native loading and enforcement require separate evidence |
| Provider context | transient and non-authoritative | transient and non-authoritative | no provider context ownership |
| Common validation | `bash scripts/ws.sh validate` | `bash scripts/ws.sh validate` | `scripts/validation/**` |
| MCP | explicit approved opt-in | explicit approved opt-in | no tracked default server |

##### Native File Support

Product support below comes from the official
[Claude Code](https://code.claude.com/docs/en/) and
[Codex](https://learn.chatgpt.com/docs/) documentation read on 2026-12-22,
and the Antigravity rows from its [documentation](https://antigravity.google/docs/)
read the same day.
A listed path proves neither loading nor enforcement; those need the native
evidence named in Gaps and Fallbacks.

| Provider | Path | Product support | Repository adoption |
| --- | --- | --- | --- |
| Claude | `CLAUDE.md` with `@path` imports | managed, user and project files concatenated from broadest to closest | adopted as the thin root shim importing `AGENTS.md`, and as a folder `CLAUDE.md` holding only a heading and `@AGENTS.md` beside each upstream ADR-0015 router (upstream ADR-0018) |
| Claude | `.claude/settings.json` | shared project settings: permissions, hooks, env | adopted |
| Claude | `.claude/settings.local.json` | personal local overrides above project and user settings | ignored by Git; never authored here |
| Claude | `.claude/rules/*.md` | modular instructions; only the `paths` frontmatter key is read | not adopted |
| Claude | `.claude/skills/*/SKILL.md` | Skills; managed beats user beats project on a name clash | generated routes to `.agents/skills/` |
| Claude | `.claude/agents/*.md` | subagents; `name` and `description` required | generated role adapters |
| Claude | `.claude/commands/*.md` | legacy commands merged into Skills; a Skill wins on a name clash | not adopted |
| Claude | hooks in settings | events merge across levels with no strict override order | advisory `SessionStart` (`.claude/hooks/session-start.sh`), the `PreToolUse` shell guard `.claude/hooks/git-delivery-guard.py` on `Bash\|PowerShell`, `scripts/harness/session-capture.py` on `SessionStart`, `UserPromptSubmit`, `Stop`, `StopFailure`, `PostToolUseFailure` (failed tool calls only), `SubagentStop`, `PreCompact` and `SessionEnd`, plus separate `native-request-brief.py hook --provider claude` on `UserPromptSubmit` |
| Claude | `.claude/output-styles/` | custom response styles chosen by `outputStyle` | not adopted |
| Claude | `.claude/agent-memory/`, `.claude/agent-memory-local/` | per-subagent memory selected by the `memory` field | not adopted; the shared memory store is the only memory |
| Codex | `AGENTS.md` hierarchy | `AGENTS.override.md`, then `AGENTS.md`, per directory from root to working directory | adopted as the common entrypoint and the upstream ADR-0015 folder routers; `AGENTS.override.md` not adopted |
| Codex | `.codex/config.toml` | project config, loaded only in a trusted project | adopted with `[memories]` off only |
| Codex | `.codex/agents/*.toml` | one subagent per file; `name`, `description`, `developer_instructions` required | generated role adapters |
| Codex | `.codex/rules/*.rules` | experimental Starlark command rules; most restrictive decision wins | not adopted |
| Codex | `.codex/hooks.json` or `[hooks]` | hooks need review and trust; all matching hooks load | `.codex/hooks.json` adopted with the folder-router `PreToolUse` and `PostCompact`, `scripts/harness/session-capture.py` on `SessionStart`, `UserPromptSubmit`, `Stop`, `SubagentStop`, `PreCompact`, `PostCompact` and `SessionEnd`, the `SessionStart` analysis notice, plus separate `native-request-brief.py hook --provider codex` on `UserPromptSubmit`; `[hooks]` in config not adopted |
| Codex | `hooks/*.py` | not documented as a hook location | not adopted |
| Codex | `.agents/skills/*/SKILL.md` | Skills read from `.agents/skills` up to the repository root | adopted as the common Skill source |
| Codex | `agents/openai.yaml` in a Skill | display and `allow_implicit_invocation` metadata | generated; implicit invocation off |
| Antigravity | `AGENTS.md` (workspace root) | workspace root instructions loaded up to repository root; nested `docs/**/AGENTS.md` are not auto-rediscovered on file access | adopted as the common entrypoint; nested folder routing requires explicit root routing |
| Antigravity | native `hooks.json` under `.agents/` | official events `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop` | adapter implemented (`scripts/harness/antigravity-hook-adapter.py`, `A06-HOOKS`); it takes the two delivery limits from the Claude guard, in the stricter of the POSIX and PowerShell readings and in the directory that the command names, and it denies a terminal call whose command it cannot read; `.agents/hooks.json` registers it for `PreToolUse` on `run_command` only. By the [hook documentation](https://antigravity.google/docs/hooks), Antigravity ignores a hook that fails, times out or is not trusted, so the guard fails open there, and the native pre-push guard stays the backstop. The documentation does not name the directory in which a hook runs; the relative command needs the workspace root, so open the repository root, not a subfolder, as the workspace. Live runtime `NOT_RUN` |
| Antigravity | `.agents/rules/*.md` and `.agents/agents/*.md` | provider-native rules (explicit `trigger`) and subagent definitions | planned (`A06-HOOKS`); native-asset syntax preserved without common Markdown envelope |
| Antigravity | `.agents/skills/*/SKILL.md` | Skills discovered under `.agents/skills/` | shared common Skill source; live Antigravity loading requires separate observation |

Antigravity (`provider_id: antigravity`) is distinct from legacy `gemini-cli`:
a model name containing `gemini` does not establish a runtime provider ID, and
legacy `.gemini/settings.json` or `BeforeAgent`/`BeforeTool` events are
non-targets. File presence never proves live loading, sandbox isolation, or
hook enforcement (`officially-documented` != `installed` != `loaded` !=
`observed` != `accepted`).

Each native adapter routes to one canonical `roles/<id>.md` file. A Claude agent
must read and follow that role file, and its adapter tells it to. The closed
[common manifest](../roles/role-projections.json) assigns descriptions and abstract
model classes to the canonical role filenames. Each provider owns its native
source: [Claude](../../.claude/role-projections.json) and
[Codex](../../.codex/role-projections.json). Those sources own concrete models,
effort, permissions, Skill metadata and eligibility restrictions. The renderer
combines them through registered Stage 99 forms. Common model policy owns
selection intent; validation compares source sets and deterministic bytes
without treating either provider's generated adapter as the other's source.

This repository's Claude and Codex sources are `configured`. Claude uses family
aliases, so its adapters follow the newest model the account serves; Codex uses
exact model identifiers, which a scoped change must update. Generated release and derived intake
retain native discovery and permission metadata with `model_selection: intake`,
four empty class mappings and an empty native model policy. Actual runtime
inheritance and destination account/model selection require separate intake
evidence; an absent model field proves no concrete model or account access.

Antigravity takes its model from the session, not from a repository file, so
this table is its class mapping. The identifiers are the ones `agy models`
listed for the maintainer's account on 2026-12-22:

| Class | Tier | Effort | Antigravity model | Session command |
| --- | --- | --- | --- | --- |
| reasoning | 1 | high | Gemini Carbon (High) | `agy --model gemini-4-carbon-high` |
| operations | 2 | medium | Gemini Neon (Medium) | `agy --model gemini-4-neon-medium` |
| implementation | 2 | high | Gemini Neon (High) | `agy --model gemini-4-neon-high` |
| bounded | 3 | medium | Gemini Helium (Medium) | `agy --model gemini-helium-medium` |

The tier and effort columns hold for all three providers, as
[Model Policy](./model-policy.md#role-classes-and-task-profiles) requires:

| Tier | Claude | Codex | Antigravity |
| --- | --- | --- | --- |
| 1 | `fable` | `gpt-6.3-astra` | Gemini Carbon |
| 2 | `opus` | `gpt-6.2-sol` | Gemini Neon |
| 3 | `sonnet` | `gpt-6.1-terra` | Gemini Helium |

For planning and implementation in one session, use Orchestrator (Carbon):
`agy --model gemini-pro-orchestrator`. Gemini Carbon, Gemini Neon and Orchestrator
need a paid Google AI Pro or Ultra plan; Gemini Helium is on every plan
([models](https://antigravity.google/docs/models/)). The App selects the same
models in its model menu. Run `agy models` again before changing the table.
Antigravity [subagent files](https://antigravity.google/docs/subagents) cannot
name a concrete model, so none is generated here.

#### Gaps and Fallbacks

**Restricted review routes.**

Environment Readiness owns the common boundary and resource contract. The
[Codex](../../.codex/README.md#restricted-native-review-invocation) and
[Claude](../../.claude/README.md#restricted-native-review-invocation) notes provide
supported invocation mechanics. Select a restricted native parent and a new
review context, not another role label inside a writable implementation parent.
CLI model authentication may use the current account's backend while task tools
remain unable to read its stores or perform arbitrary network operations.

Observe source reads, actual denied writes and the necessary separate review on
isolated dummy/source snapshots. Record enforced/failed/unobserved/unsupported,
source-write outcome and actual tool/shell/MCP/hook surface separately. The
existing Tool and Config markers owned by Quality Standards reject explicit
contradictions but authenticate neither identity nor OS enforcement. Historical
unannotated evidence remains scoped to its original observation. A successful
CLI route does not repair or prove Desktop/SSH/Cloud routes. Representative
provider capability observations are reused while their relevant inputs match;
no multiple-provider review is added to ordinary changes or CI events.


- Repository checks establish syntax, routing and generated bytes. Report
  product support, repository adoption, account access, native invocation and
  observed enforcement separately in the owning Task. A static pass cannot
  establish the latter three. Historical runtime/account readings remain in
  their evidence records and Git history, not current authority in this matrix.
- Claude's advisory SessionStart script reports branch and changed-path count
  on each invocation. It performs no quality suite or authorization decision
  and ignores stdin. Direct tests cover root/error, repeated invocation and
  caller deadline behavior; they do not prove native event delivery or that a
  provider invokes it exactly once. The configured hook timeout requires
  separate runtime evidence of enforcement.
- Neither provider loads a folder `AGENTS.md` below its working directory by
  itself in this repository: Codex reads the root-to-working-directory chain,
  and a headless Claude session with default settings did not receive a
  folder router after a Read. Claude therefore reads each router through a
  folder `CLAUDE.md` holding only a heading and `@AGENTS.md`; nested memory loads on a
  Read, Write, Edit or single-file Bash read in that folder and again after
  compaction (upstream ADR-0018). Codex runs one advisory `PreToolUse` hook,
  `scripts/harness/folder-router-context.py`, that returns the nearest tracked
  folder `AGENTS.md` of each touched path as `additionalContext` when first
  seen or when its contents change. Path discovery includes bounded literal
  `bash` and `sh` command strings and uses the reported working directory.
  The hook performs no shell expansion or permission decision. It keeps
  its delivery record under ignored
  `.workspace/diagnostics/hooks/folder-routers/`; a `PostCompact` entry clears
  that record so routers arrive again after compaction (upstream ADR-0017). Codex runs
  these hooks only in a trusted project after the operator trusts them with
  `/hooks`; otherwise the root `AGENTS.md` closest-folder rule is its only
  route. Apart from these, the guards above and the session hooks below
  (the event table under Native File Support is the one list), the project adopts
  no other hook in either provider and adds no duplicate hook store.
- Codex's adopted Skill source is `.agents/skills/`; the Claude Skill routes
  are generated from it. Explicit-only invocation is the repository policy.
  Metadata or a discovered package alone proves neither activation nor native
  enforcement. The adapters preload no Skill; read its common body before use.
- Confirm repository trust, loaded configuration layers and installed runtime
  behavior when observing native delegation. Codex delegation names the
  canonical `agent_type` with `fork_turns="none"` as the
  [Codex surface](../../.codex/README.md) states; the common `AGENTS.md` carries
  no provider syntax. Avoid call-level model overrides that replace the
  approved adapter route. A full-history fork is not evidence of that route.
  User-level roles, overrides and account settings remain outside repository
  ownership; do not modify them to make a check pass.
- Each native source declares role model classes and effort. Claude also
  projects its role tool allowlists. Codex role files carry no session
  permission settings. Subagents inherit the parent's actual sandbox and
  approvals. Preserve configured role policy and mappings unless the approved
  operation prepares intake output under Model Policy. Read the resolved
  main-session values, configuration layers and feature activation from an
  authorized runtime observation before claiming that they applied.
  The [model policy](./model-policy.md) owns prospective Task profiles and
  approved fallback conditions. An unavailable route stays unavailable without
  that approval; a static alternative is not automatic substitution.
- Role write paths remain a contract and review boundary. Claude's
  `code-reviewer` receives Read, Grep and Glob. The caller supplies the diff,
  changed-path inventory and verification evidence from the current candidate.
  If required evidence is missing, return to the caller for that input. The
  role allowlist constrains provider tools and grants no OS isolation or file
  path confinement. Other roles can have a different tool set. When a Codex
  review requires enforced read-only access, select and verify a restrictive
  parent session before delegating. Its effective restrictions must include
  any sensitive paths the reviewer cannot read. A role label neither changes
  the parent's sandbox nor enforces a named file scope.
  A Claude subagent `permissionMode` is ignored while the parent session runs
  in auto, acceptEdits or bypass mode, and plan mode does not make Bash
  read-only, so the projection sets none. The project `deny` and `ask` rules
  below also bind subagents. Claude's enforcing PreToolUse hook remains the
  Git delivery guard. The Codex folder-router PreToolUse hook stays advisory. When
  a Codex reviewer session cannot confirm an effective read-only sandbox, its
  native permission outcome stays unverified. A handoff or role label does not
  supply that permission. Record native enforcement separately from projection.
- `.claude/settings.json` denies destructive commands and reading or editing
  secret files (the gitignored `.env` files and `secrets/`, key files, SSH,
  cloud and CLI credentials; the tracked `.env.example` stays readable),
  allows the Git delivery actions on the user's list in
  [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) (commit, push, PR create,
  view, checks, list, status, diff, review and merge, workflow, run and
  `versioned-release.py`), asks before a direct tag or release, remote changes,
  hard reset, clean and repository edit, and denies only
  the two actions the user excluded: an `--admin` merge and a push to `main`
  or `dev`. It disables bypass-permissions mode and sets
  `autoMemoryEnabled: false`, so native auto memory never becomes a second,
  provider-private context store; `scripts/validation/runtime_contracts.py`
  checks those declarations. Read and Edit rules cover Claude's file tools,
  the file commands Claude Code recognizes in Bash and redirection targets,
  not a script that opens files itself; Bash rules match command text, so a
  reworded command is not caught; only the sandbox enforces at the OS level.
  For the two exclusions [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
  R10 names, `.claude/hooks/git-delivery-guard.py`, a PreToolUse hook on the Bash and
  PowerShell tools, enforces only those two limits. A Windows host without Git
  Bash has only the PowerShell tool. The permission rules name Bash alone, and
  while Git Bash is installed a Bash deny rule keeps the PowerShell tool off, as
  the Claude Code documentation states. A
  scoped `PowerShell(...)` rule would turn that tool on, so none is added. In
  a session that has the PowerShell tool, only the guard applies: the secret-read and
  destructive-command denies and the ask rules do not. It rewrites a PowerShell
  line to POSIX spelling first (backtick continuation, backslash paths,
  `{ }` blocks, `<# #>` comments and a `$x =` prefix), and a push without an explicit destination after
  `Set-Location` and its like asks, as does a push or merge line with `<#` or a
  backtick before a quote when nothing else decided. It strips comments, continuation lines and heredoc
  bodies, splits each command into simple commands, drops redirects, looks
  past variable prefixes and the wrappers `env`, `sudo`, `nice`, `timeout`,
  `stdbuf`, `rtk` and the like (with their option values), into `bash -c`
  (and `-lc`, `-ic`), and follows a literal `cd`, `env -C`, `-C`,
  `--git-dir`, `--work-tree` and `GIT_DIR`. It reads `git.exe` and `gh.exe` as `git` and `gh`. It denies `gh pr merge` with
  `--admin` (flags and `-R` anywhere) and a `git push` (or `git send-pack`,
  or a `-c alias.*` push or send-pack) that reaches `main` or `dev`: a destination, a
  deletion, a glob that can match either, the matching refspec `:`,
  `--all`, `--branches` or `--mirror` (or a prefix of them), and a bare push
  whose branch, upstream, `pushRemote`/`remote.pushDefault` refspecs or
  `push.default=matching` reaches either; a `git send-pack` with no ref,
  which sends the matching refs, with `--stdin`, whose refs it cannot read,
  or with `HEAD` or `@` on a protected branch is denied too. It asks on a push line when it
  cannot resolve the branch (an unfollowable `cd`, a `checkout` or `switch`
  earlier on the line, an unknown git global option, git failing or its
  10-second deadline), on an unparseable line holding `gh pr merge`,
  `git push` or `git send-pack`, and on a skipped heredoc body line holding
  one of them when no other line decided. Everything else gets no
  decision; a push of a tag ref (`refs/tags/…`, `--tags`) is among these, so asking
  first there is a conduct rule. It does not read, and so does not refuse: the dashed programs
  (`git-push`, `git-send-pack`), a branch that is a symbolic ref to `main`
  or `dev`, `eval`, `if`/`then`/`while` and `{ }` bodies, variable,
  expansion and substitution forms (`$x`, `$'…'`, `{a,b}`, `$(…)`), shell
  aliases (`gp`, `gpf!`), git config file aliases and `!` shell aliases
  (`-c alias.x='!…'`), `nocorrect`/`noglob`, commands in a script run by
  file or in another interpreter's string (`cmd /c`, `pwsh -Command`,
  `Start-Process`), a `Set-Location` inside `( )`, commands run through another
  program's option (`sort --compress-program`, `--receive-pack`),
  unlisted or shell-acting wrappers (`doas`, `su -c`, `script -c`,
  `env -S`) and abbreviated wrapper long options, `git` reached under
  another name (`hash`, `PATH`), a numeric word before a separated
  redirect, a redirect glued to a control operator, HEAD moves other than
  `checkout` and `switch`, an unknown global option in front of a
  `checkout`, clients other than Claude and Antigravity, and the GitHub web interface and
  API. The guard reads plain forms only, so this list is not exhaustive. `git send-pack` runs no
  pre-push hook, so its unread forms have no backstop. For pushes the native
  pre-push guard is the backstop once each clone runs
  `bash scripts/harness/install-push-guard.sh`. Check the effective hook chain
  for the actual checkout before claiming it protects a push. Merges have no backstop: a forced merge in a form the guard does
  not read is a conduct rule only. Server-side protection alone covers a
  client that skips hooks, the web interface and the API. The Read denies cover Claude's
  file tools, not a file another command reads: `gh release upload` of a key
  file or a commit message taken from a secret path with `-F` is not refused
  by them; Data Handling's scanning and review stay the control for that. Deny and ask rules outrank any allow, so a user or local allow cannot
  override these project deny and ask rules, but managed settings can;
  the static check does not prove the effective session setting. This is
  a safety permission surface, separate from resource budgets and the advisory
  SessionStart hook. Static checks do not prove native refusal or Codex parity.
  An approved document describing a command does not execute it or change a
  deny setting. Classify the actual operation under
  [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md); preserve native sandbox and
  deny decisions without command variants or wrapper evasion.
- Native hook evidence includes the installed version, event, effective trust
  and the follow-up tool result. A process exit or hook response marked
  successful does not establish a decision. Verify that the intended action
  was denied using the provider's decision fields and the resulting tool
  behavior. Treat a malformed hook response as an error and check whether
  the provider continued the tool.
- Native request briefing enters through one separate `UserPromptSubmit`
  intake per provider, registered alongside unchanged session capture. It supplies a private
  current-request reference and the common handoff route, not an automatic
  interpretation, display receipt or approval. The assistant compares the
  actual request and source, displays its understanding before mutation, and
  uses the same explicit Task-backed checker for start/resume/delegation.
  Hook trust, actual invocation/context, user-visible message and first change
  are separate observations. A representative local CLI observation never
  proves Desktop, SSH or Cloud. Unobserved/unsupported routes use the explicit
  current-request handoff fallback; they do not inherit CLI automation success.
  The private intake state named by the common handoff owner is excluded
  by existing release projection and is neither a history database nor a new
  authority store. Raw prompt content remains with the separately governed
  capture path; no second briefing archive is created.
  Memory access enters through the governed shared store. Session capture
  enters through the provider hooks that call `scripts/harness/session-capture.py`
  under [Memory and Context](./memory-and-context.md) Requirements item 11; it
  takes the visible text from the hook input and never parses a transcript. A
  missing, delayed or private transcript provides no completeness evidence.
  Scheduled analysis of that archive runs from a systemd user timer that calls
  `scripts/harness/session-analysis.py` under Requirements item 12; its one
  model path is headless Claude Code with no tools, and both providers' session
  start only reads its one-line notice.
- On native Windows, `session-capture.py`, `native-request-brief.py`,
  `session-analysis.py`, `correction-loop.py` and `parallel-dispatch.py` cannot
  run: they import `fcntl`, which Windows Python lacks. `memory-store.py` starts
  but refuses store operations with `MEMORY_UNAVAILABLE`. The capture and brief
  hooks end without blocking, so a native
  Windows session records no capture and receives no request brief; use the
  explicit handoff fallback there. The Git delivery guard and the SessionStart
  report do run on native Windows.
- Unsupported or unobserved behavior remains a named gap with owner and resume
  condition. A script approximation is not native parity. Enabling an
  executable integration requires approval and a rollback route; return
  failures, not-run checks and required decisions even in a concise output.

Product format references: [Codex Skills](https://learn.chatgpt.com/docs/build-skills),
[Codex Hooks](https://learn.chatgpt.com/docs/hooks),
[Codex Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[Codex Plugins](https://learn.chatgpt.com/docs/build-plugins),
[Claude Subagents](https://code.claude.com/docs/en/sub-agents), and
[Claude Hooks](https://code.claude.com/docs/en/hooks). Product documentation is
not repository activation or execution evidence.

##### Native Brief Observation

The selected representative routes below were observed on 2026-11-20 in fresh
derived public instances with independent Git directories. The owning
Task, SPEC-0130, is not in this repository; it retains actual inputs,
failures, source hashes, message/order evidence and acceptance. These capability observations are not repeated on each CI event.

| Provider / surface / host / installed version / worktree form | Configuration and trust | Event, intake and context | User display and mutation | Permission boundary and failure disposition |
| --- | --- | --- | --- | --- |
| Codex / local CLI exec / Linux / 0.169.0 / fresh derived independent checkout | observed: project hooks and exact two prompt definitions trusted through normal review; sessionFlags selects restricted public writer profile | observed: actual active request digest/session binding and current ref consumed by assistant; persisted hook-run detail unobserved | observed: complete assistant text at81.9546s before selected note mutation84.3739s; other files preserved | profile selection observed; previous P06 scoped capability retained; new writer-profile denied-read/network probes unobserved; startup option conflicts repaired |
| Claude / local CLI print, initial text brief / Linux / 2.1.328 / fresh derived independent checkout | observed: explicitly reviewed project settings, restricted Read/Write, empty MCP configuration; CLI print's separate trust-dialog step not-applicable | observed: exactly two prompt hook calls, current request and actual hook ref in the initial response; sonnet/medium resolved claude-sonnet-5-5 | observed: complete provenance-qualified brief9.9405s, existing strict admission10.5225s, native note mutation14.8638s; other files preserved | restricted capability retained from P06; no new denied-operation probe; common current facts and pending receiver checks remain distinct |
| Claude / local CLI print, implicit post-discovery text or candidate brief-tool mode / Linux / 2.1.328 / isolated derived checkout | settings discovered; help does not establish account entitlement to SendUserMessage | prompt intake observed | failed: missing complete preceding brief or absent note change; superseded by the selected initial-text route above | failed attempts remain evidence; no feature-cache, trust or entitlement bypass; tool invocation alone is not display |
| Codex / Desktop / host-version-worktree unobserved | unobserved | unobserved | unobserved | explicit current-request intake; local CLI success does not transfer |
| Claude / Desktop / host-version-worktree unobserved | unobserved | unobserved | unobserved | explicit current-request intake; local CLI success does not transfer |
| Codex / SSH / host-version-worktree unobserved | unobserved | unobserved | unobserved | explicit current-request intake; local CLI success does not transfer |
| Claude / SSH / host-version-worktree unobserved | unobserved | unobserved | unobserved | explicit current-request intake; local CLI success does not transfer |
| Codex / Cloud / host-version-worktree unobserved | unobserved | unobserved | unobserved | explicit current-request intake; local CLI success does not transfer |
| Claude / Cloud / host-version-worktree unobserved | unobserved | unobserved | unobserved | explicit current-request intake; local CLI success does not transfer |

The Claude selected route passes the current common Native Request Intake
procedure through supported `--append-system-prompt`, then supplies genuinely
verified current Task/source facts to the initial response. The receiver
labels its pending checks and compares actual inputs before its own Write.
The observation's presentation-pending marker was temporary instrumentation;
it is not a production user-approval or screenshot gate. Native context,
readiness, actual display and human acceptance remain different facts.

#### Related Documents

- [Claude](../../.claude/README.md)
- [Codex/GPT](../../.codex/README.md)
- [Common role manifest](../roles/role-projections.json)
- [Role routing](./role-routing.md)
- [Model policy](./model-policy.md)
- [Harness governance](./harness-library.md)
- Projection manifest schema (`docs/99.templates/01.contracts/provider-role-projections.schema.json`)
