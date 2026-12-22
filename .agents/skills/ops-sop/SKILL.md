---
name: "ops-sop"
description: "Turn repeatable operational work into a governed Stage 05 document without inventing a document form. Use this Skill when a procedure, runbook, guide, or first-response flow must be written, revised, or verified for stable service ownership."
metadata:
  title: "Ops SOP"
  version: "5.0.5"
  type: "governance/skill"
  status: "active"
  owner: "Ops Manager"
  updated: "2026-12-22"
---

# Ops SOP

## Trigger

### When to Use

Turn repeatable operational work into a governed Stage 05 document without
inventing a document form. Use this Skill when a procedure, runbook, guide, or
first-response flow must be written, revised, or verified for stable service
ownership.

### When Not to Use

- Do not use it for an operations policy, an incident or a postmortem: those are
  SRE Ops work, not a standard operating procedure.
- The boundary with SRE Ops is read from [Ops Manager](../../roles/ops-manager.md)
  and [SRE Ops](../../roles/sre-ops.md), whose Allowed Changes give each
  operations tree one owner.
  This Skill carries no copy of it.

## Procedure

### Steps

1. Establish the operational trigger, the affected service, the responsible
   owner, and the safe end state before writing anything.
2. Reconstruct the process from the authoritative source: interview the process
   owner, or derive the steps from code-observable behavior when no owner
   record exists. Record contradictions explicitly and prefer observed behavior.
3. Identify every decision branch as a condition mapped to its resulting action,
   and identify the rollback for each step that can leave a partial state.
4. Select the owning Registry profile for the artifact, copy its template from
   `docs/99.templates/02.templates/05.operations/`, and fill the sections that
   template defines. Do not add, rename, or drop a section, and do not add a
   metadata key the profile does not declare.
5. Write each step as one imperative action with an observable expected result.
   A checklist item carries one action, one observable outcome, and an
   escalation marker when failure requires it.
6. Record the escalation condition, its target, and its owner in the section the
   selected profile provides for it.
7. Cross-link the produced document from the Spec or Architecture Decision that
   motivated it, and record the outcome in the owning Spec Task.

#### Inputs

- The operational scope is triggered by implemented behavior; Stage 05 records
  procedures and incident evidence, not design intent.
- The document form is selected from the Stage 99 Registry rather than authored
  here. The operations profiles are `operation:policy`, `operation:runbook`,
  `operation:guide`, `operation:incident` and `operation:postmortem`; read each
  one's targets from the Registry rather than from a sentence. A summary of
  where a form lives drops the numbering and archive patterns the targets
  actually carry, and a document written to the summary resolves to no profile.
- A process owner or code-observable behavior is available as the source of
  truth for each step. Name the output document, writing owner and applicable
  operational safety or resource limits; drafting a command does not authorize
  running it. No general writing or verification time budget is required.

#### Related Documents

- Template Forms (`docs/99.templates/02.templates/README.md`)
- Stage 05 Operations (`docs/05.operations/README.md`)
- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Quality Standards](../../../docs/00.workspace/04.quality/0005-quality-standards.md)
- [Ops Manager](../../roles/ops-manager.md)
- [SRE Ops](../../roles/sre-ops.md)

### Failure Handling

- STOP when the artifact would be authored outside its Registry-owned path or
  with a section set the profile does not define.
- STOP before defining a service-level objective or owning a postmortem; hand
  those to the SRE Ops role.
- STOP when a step cannot be verified in isolation; mark it as verification
  pending and request owner validation rather than publishing an unverified
  procedure.
- STOP when compliance obligations are unknown; escalate to the Security
  Engineer role rather than guessing them.
- Never place a credential, token, or unredacted sensitive log in an operational
  document, and never make an infrastructure change from this Skill.
- If a verification tool is absent or a step times out, keep that step pending
  and return its observed partial state to the service owner and SRE Ops. Retry
  an operational action only after that owner confirms recovery and the bounded
  retry is authorized; a document revision cannot silently replay the action.

## Outputs

### Artifacts

This Skill produces a governed Stage 05 document in the form of its selected
Registry profile; step 7 cross-links it from the Spec or Architecture Decision
that motivated it and records the outcome in the owning Spec Task.

### Handoff

Before handoff, apply
[Quality Standards](../../../docs/00.workspace/04.quality/0005-quality-standards.md) and
[Postflight](../../../docs/00.workspace/04.quality/0004-postflight.md) to applicable final-input evidence
and the review its Review risk requires. Retain valid observations, refresh affected document
and relationship checks, and select broader verification when impact cannot
be bounded. Handoff alone does not request a new aggregate.

## Verification

### Checks

The profile question has its own command, and it answers in seconds:

```bash
python3 scripts/validation/documents.py contracts --mode paths --path <file>
```

A conforming document reports `validated=1 diagnostics=0`. One that resolves to
no profile reports `REG_MISSING_PROFILE_IDENTITY` and names the path. Use this
while drafting.

### Limits

Nothing checks whether the procedure is any good, so read for these yourself
and record which you read:

- Does every step state a result someone could observe, rather than an action
  someone could claim to have taken?
- Does every branch name the condition and the action it leads to?
- Does every step that can leave a partial state name its rollback?
- Does every escalation name both a target and an owner?

The first of these is where operational documents fail most often. "Restart the
service" is an action; "restart the service and confirm it reports healthy
within 60 seconds" is a step someone can finish.
