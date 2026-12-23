# AGENTS.md

> Agent route for repository scripts.

## Scope

### Allowed Scope

`scripts/` holds the validators, harness, setup, docs and QA scripts that make
declared policy enforceable. `bash scripts/ws.sh` is the canonical entry.
Agents change or add checks here. The owning role is named under Instruction
Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owner: [Platform Engineer](../.agents/roles/platform-engineer.md)
- Procedure: [CI Quality Check](../.agents/skills/ci-quality-check/SKILL.md),
  [Quality Standards](../docs/00.workspace/04.quality/0005-quality-standards.md) and
  [Harness Library](../.agents/governance/harness-library.md)
- Claude: [agent](../.claude/agents/platform-engineer.md) and
  [Skill](../.claude/skills/ci-quality-check/SKILL.md)
- Codex: [agent](../.codex/agents/platform-engineer.toml)

## Workflow

### Intake

- A new check needs a policy owner and a test under `tests/`; a validator
  never mutates documents or work state.
- List every script in `scripts/README.md`; the script inventory check
  enforces it.
- A script that scans or copies repository directories, or reads files named
  by data, declares `SOURCE_TREES` (a
  `# SOURCE_TREES:` line in shell), the `scripts/` and `tests/` trees whose
  file contents it reads (`scripts/lib/test_impact.py`); omit it when unsure.

### Execution

- Shared code lives in `scripts/lib/`; reuse it before adding a helper.
- A non-trivial cleanup, merge or helper change runs under an approved Plan
  with the [Governance Audit](../.agents/skills/governance-audit/SKILL.md)
  Skill: start from `scripts/README.md`, `scripts/ws.sh`, workflow references
  and `.claude/**` hook consumers, and search active references before removing,
  moving or merging a tracked script.
- On Windows, `ws.sh validate` needs `shellcheck` on PATH and can take over 10
  minutes; run it in the background.
- Do not export `MSYS_NO_PATHCONV=1` in a shell that runs Windows Python tests;
  set it only on a `wsl.exe` call.
- Scripts that need `fcntl`, such as session capture, run on Linux or WSL only.
- When a bundle member changes, run `python build_review_bundle.py --refresh-lock`,
  then refresh the changed pins in `scripts/lib/detect_secrets_policy.py`.

## Boundaries

### Authority

The Hard Stops and Handoffs of [Platform
Engineer](../.agents/roles/platform-engineer.md#hard-stops) state when work in
this folder stops and where it escalates; [Approval
Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../docs/00.workspace/04.quality/0004-postflight.md) states what blocks completion.

### Secrets and External Effects

[Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md) names the
protected actions and the approval each needs.

## Verification

### Checks

- `bash scripts/ws.sh validate --profile fast`
- `ruff format --check scripts`
- `python3 scripts/validation/workspace.py script-inventory`
- `python3 scripts/validation/runtime.py contracts`
- `python3 -m unittest discover -s tests/template_contract -t .`

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../docs/00.workspace/04.quality/0004-postflight.md).

#### Handoff

Hand work off through the owning Spec Task, as the root router requires.
