# AGENTS.md

> Agent route for Stage 03 Spec Packages.

## Scope

### Allowed Scope

Stage 03 holds open Spec Packages; a completed one stays only while a reason
recorded in a Task keeps it, under Documentation Protocol section 5. Each
package is one bounded change: `spec.md` states the contract, `plan.md` the
work units, and `01.tasks/` the execution, evidence and acceptance. Agents open,
execute, verify and close packages here. The owning roles are named under
Instruction Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owners: [Governance Architect](../../.agents/roles/governance-architect.md)
  for this index; the role named in each Task for its work
- Procedure: [Spec-Driven SDLC](../../.agents/skills/spec-driven-sdlc/SKILL.md),
  [SDLC](../00.workspace/03.process/0006-sdlc.md) and
  [Approval Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md)
- Forms: `sdlc:spec`, `sdlc:plan` and `sdlc:task` in the
  [Registry](../99.templates/registry.json)
- Claude: [Skill](../../.claude/skills/spec-driven-sdlc/SKILL.md) and
  [agent](../../.claude/agents/governance-architect.md)
- Codex: [agent](../../.codex/agents/governance-architect.toml)

## Workflow

### Intake

Packages carry no `AGENTS.md` of their own.

### Execution

Take a new `SPEC-####` above the Registry issued high-water and raise it.

## Boundaries

### Authority

The Hard Stops and Handoffs of the role named in each Task, and of [Governance
Architect](../../.agents/roles/governance-architect.md#hard-stops) for this
index, state when work stops and where it escalates; [Approval
Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../00.workspace/04.quality/0004-postflight.md) states what blocks
completion.

### Secrets and External Effects

A completed package leaves the tree for Git history under its own removal
authorization, once its durable contracts are promoted and no recorded
reason keeps it.

## Verification

### Checks

- `python3 scripts/validation/documents.py lifecycle`
- `python3 scripts/validation/transitions.py`
- `python3 scripts/validation/readiness.py doc-readiness`

### Reporting

Append evidence rows; never edit a committed row. A later passing row
resolves an earlier failure, and the review explains the mapping.

#### Handoff

Work only inside an owning Task; it alone records status, blockers,
approvals, evidence and acceptance.
