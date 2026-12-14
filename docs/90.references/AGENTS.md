# AGENTS.md

> Agent route for Stage 90 References.

## Scope

### Allowed Scope

Stage 90 holds audit, research and data packages: evidence that informs a
decision. Agents gather sources and publish packages here; a reference never
becomes current authority. The owning roles are named under Instruction Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owners: [Technical Writer](../../.agents/roles/technical-writer.md) authors;
  [Researcher](../../.agents/roles/researcher.md) gathers evidence read-only
- Procedure: [Research Brief](../../.agents/skills/research-brief/SKILL.md) and
  [Governance Audit](../../.agents/skills/governance-audit/SKILL.md)
- Forms: the reference profiles in the [Registry](../99.templates/registry.json)
- Claude: [Technical Writer](../../.claude/agents/technical-writer.md),
  [Researcher](../../.claude/agents/researcher.md) and
  [Skill](../../.claude/skills/research-brief/SKILL.md)
- Codex: [Technical Writer](../../.codex/agents/technical-writer.toml) and
  [Researcher](../../.codex/agents/researcher.toml)

## Workflow

### Intake

An audit owns its criteria and observed evidence, research its question and
sourced claims, and data its schema and provenance.

### Execution

A research refresh updates source identity, access date, evidence grade,
limits and inventory in one change.

## Boundaries

### Authority

The Hard Stops and Handoffs of
[Researcher](../../.agents/roles/researcher.md#hard-stops) and [Technical
Writer](../../.agents/roles/technical-writer.md#hard-stops) state when work in
this folder stops and where it escalates; [Approval
Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../00.workspace/04.quality/0004-postflight.md) states what blocks
completion.

### Secrets and External Effects

[Approval Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) names
the protected actions and the approval each needs.

## Verification

### Checks

- `python3 scripts/validation/documents.py contracts --mode paths --path <package-member-or-README>` for each package member or package README; this folder `AGENTS.md` is not a registered generated target.
- `python3 scripts/validation/runtime.py doc-governance` for the folder and root router contracts.
- `python3 scripts/validation/readiness.py doc-readiness`

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../00.workspace/04.quality/0004-postflight.md).

#### Handoff

A finding that needs a policy or implementation change opens a Spec in the
owning stage.
