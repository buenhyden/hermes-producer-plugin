# AGENTS.md

> Agent route for Stage 02 Architecture.

## Scope

### Allowed Scope

Stage 02 holds the Architecture Description (`01.descriptions/`) and the
Architecture Decision Records (`02.decisions/`). Agents record structure, quality
attributes and each architecturally significant decision that Stage 01
requirements need. The owning role is named under Instruction Precedence.

#### Non-goals

Requirement wording returns to the Product Manager; this stage cites it.

### Instruction Precedence

- Owner: [System Architect](../../.agents/roles/system-architect.md)
- Procedure: [Spec-Driven SDLC](../../.agents/skills/spec-driven-sdlc/SKILL.md)
  and [Documentation Protocol](../00.workspace/03.process/0002-documentation-protocol.md)
- Forms: `sdlc:architecture-description` and `sdlc:architecture-decision` in
  the [Registry](../99.templates/registry.json)
- Claude: [agent](../../.claude/agents/system-architect.md) and
  [Skill](../../.claude/skills/spec-driven-sdlc/SKILL.md)
- Codex: [agent](../../.codex/agents/system-architect.toml)

## Workflow

### Intake

- A new instruction surface, document family or stage needs an accepted ADR
  before its Spec runs.
- A new ADR that starts as `accepted` carries `initial_authorization` and a
  `Lifecycle Authorizations` row in its owning Task.
- The Requirement Disposition table is the single writer of each requirement's
  Architecture owners; `doc-readiness` checks the Requirement's derived copy.

### Execution

One current decision per architectural concern; a new decision amends or
supersedes an earlier one through `superseded_by` rather than rewriting it,
and the superseded body leaves this folder: to
`docs/98.archive/01.superseded/02.architecture/02.decisions/` when audit or
security evidence needs it, otherwise through Git history (upstream ADR-0014).

## Boundaries

### Authority

The Hard Stops and Handoffs of [System
Architect](../../.agents/roles/system-architect.md#hard-stops) state when work
in this folder stops and where it escalates; [Approval
Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../00.workspace/04.quality/0004-postflight.md) states what blocks
completion.

### Secrets and External Effects

[Approval Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) names
the protected actions and the approval each needs.

## Verification

### Checks

- `python3 scripts/validation/documents.py contracts --mode paths --path <description-or-ADR>`
- `python3 scripts/validation/documents.py lifecycle`
- `python3 scripts/validation/documents.py cross-links`
- `python3 scripts/validation/transitions.py`

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../00.workspace/04.quality/0004-postflight.md).

#### Handoff

Hand work off through the owning Spec Task, as the root router requires.
