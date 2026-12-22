# AGENTS.md

> Agent route for repository tests.

## Scope

### Allowed Scope

`tests/` holds the template contract tests that verify scripts and governed
documents, grouped by area under `tests/template_contract/`. Agents add and
maintain them. The owning role is named under Instruction Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owner: [QA Inspector](../.agents/roles/qa-inspector.md)
- Procedure: [CI Quality Check](../.agents/skills/ci-quality-check/SKILL.md) and
  [Quality Standards](../docs/00.workspace/04.quality/0005-quality-standards.md)
- Claude: [agent](../.claude/agents/qa-inspector.md) and
  [Skill](../.claude/skills/ci-quality-check/SKILL.md)
- Codex: [agent](../.codex/agents/qa-inspector.toml)

## Workflow

### Intake

- Observe a failing test before the fix that makes it pass; never weaken an
  assertion to pass.
- Fixtures are synthetic and bounded; never read a live Spec Package or freeze
  counts, hook bodies, branches or SHAs.
- A module that scans or copies repository directories, or reads files named
  by data such as the Registry, declares `SOURCE_TREES`, the
  `scripts/` and `tests/` trees whose file contents it reads, so the author
  route can select it (`scripts/lib/test_impact.py`); omit it when unsure.
- A module that writes, renames or deletes a tracked file while it runs
  declares `MUTATES_LIVE_TREE = True`, so the parallel contract runner
  (`scripts/qa/contract-shards.py`) runs it alone.

### Execution

Put a test beside its area as `tests/template_contract/<area>/test_*.py`.

- On Windows, run the contract suite in WSL from a clone on the Linux file
  system; `python3 scripts/qa/contract-shards.py --jobs 4` runs it in parallel.
- Run `test_parallel_dispatch` alone on an idle machine: its timing cases fail
  under load without a defect.

## Boundaries

### Authority

The Hard Stops and Handoffs of [QA
Inspector](../.agents/roles/qa-inspector.md#hard-stops) state when work in this
folder stops and where it escalates; [Approval
Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../docs/00.workspace/04.quality/0004-postflight.md) states what blocks completion.

### Secrets and External Effects

[Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md) names the
protected actions and the approval each needs.

## Verification

### Checks

- `python3 -m unittest tests.template_contract.<area>.<module>`
- `python3 -m unittest discover -s tests/template_contract -t .`

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../docs/00.workspace/04.quality/0004-postflight.md).

#### Handoff

Before handoff, run the selected checks and record the commands, results and
any check not run, with its reason, in the owning Task.
