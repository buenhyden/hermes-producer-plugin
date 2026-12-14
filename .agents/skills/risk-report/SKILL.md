---
name: "risk-report"
description: "Assess and record the risk a change carries so that its owner, treatment, and monitoring signal are explicit. Use this Skill when a governance, architecture, or release decision needs scored risk with mitigation and monitoring rather than an informal caution."
metadata:
  title: "Risk Report"
  version: "4.0.6"
  type: "governance/skill"
  status: "active"
  owner: "Risk Manager"
  updated: "2026-12-14"
---

# Risk Report

## Trigger

### When to Use

Assess and record the risk a change carries so that its owner, treatment, and
monitoring signal are explicit. Use this Skill when a governance, architecture,
or release decision needs scored risk with mitigation and monitoring rather than
an informal caution.

### When Not to Use

Do not use this Skill to waive an approval or to accept risk for its accountable
owner: Inputs under Steps and step 3 state that it scores risk and records
a recommendation.

## Procedure

### Steps

1. Identify risks across the technical, operational, governance, and external
   categories. Give each an identifier, a one-line statement, and the evidence
   it was derived from.
2. Score each risk for likelihood and impact on a five-point scale and derive
   its priority from the product. Use qualitative scoring when quantitative
   impact data does not exist, and say so. This Skill is the sole owner of that
   scale: the Risk Manager role names the fields a register carries, and no
   policy fixes the numbers, so a change to the scale changes this document and
   nothing else.
3. Select a treatment for each risk: avoid or mitigate the highest priorities,
   mitigate or monitor the middle band with a named contingency trigger, and
   recommend acceptance of the lowest band to its accountable owner. This Skill
   records the recommendation; it cannot accept risk for that owner.
4. Give every mitigation a specific action, a named owner, and an observable
   completion condition.
5. Define the monitoring signal for each retained high-priority risk: what is
   observed, what value triggers escalation, and who receives it. Tie the
   trigger to an observable condition rather than to a calendar.
6. Re-score residual risk after treatment, and record the change.
7. Return the register, treatments, owners and signals to the Spec Package
   owner, or write only the risk record explicitly assigned to this role.
   The transient working copy is not the record.

#### Inputs

- A defined change set exists with its revision, affected systems, accountable
  risk owner and applicable actual resource/cancellation conditions identifiable.
- The owning Spec Package exists and will hold the durable risk, treatment, and
  monitoring record. `.workspace/**` may hold transient working artifacts only.
- Approval and destructive-action boundaries are read from
  [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md); this Skill
  scores risk and never waives an approval.

#### Related Documents

- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Quality Standards](../../../docs/00.workspace/04.quality/0005-quality-standards.md)
- [SDLC Gates](../../../docs/00.workspace/03.process/0007-sdlc-gates.md)
- [Spec-Driven SDLC](../spec-driven-sdlc/SKILL.md)
- [Risk Manager](../../roles/risk-manager.md)

### Failure Handling

- STOP when a structural governance change has no downstream impact analysis.
- STOP when an architecture-level change has no accepted Architecture Decision;
  record that gap as a governance risk in its own right.
- STOP when a high-priority risk has no assigned owner; the register is not
  closable without one.
- Record insufficient information as insufficient information and mark the
  affected entries as verification pending rather than inventing a score.
- Assign an overlapping risk to one primary category and note the cross-category
  dependency rather than duplicating the entry.
- Tool absence, technical timeout or exhausted actual resource limit leaves affected scores
  pending. Return completed entries with the missing evidence and accountable
  owner; reassess only when that evidence changes under current authorization
  and actual resource conditions. No general assessment budget is required.

## Outputs

### Artifacts

Step 7 states the output: the register, treatments, owners and signals returned
to the Spec Package owner, or the risk record explicitly assigned to this role.
Inputs under Steps state that the owning Spec Package holds the durable
record.

### Handoff

The report is complete when every risk in scope has an owner, a treatment and
its evidence state; unread sources and unowned risks are listed as residual work
and handed to Risk Manager in the owning Task.

## Verification

### Checks

Run `python3 scripts/validation/documents.py contracts --mode all` and
`python3 scripts/validation/readiness.py doc-readiness`. The first confirms the
owning Plan carries its risks (the Risks section, or the Risks and Mitigations
H4 under Overview > Constraints in a generation-11 Plan) and resolves to one
profile; the second confirms the package is complete and its links hold.

### Limits

Whether the record exists is settled by a command; whether it is any good is
not. Keeping the two apart stops a register from being reported as verified
when all that was confirmed is that a section is present.

Neither command in Checks reads a single risk.

The reading is yours, and these are the questions no check will ask:

- Does every risk carry an owner, a treatment, and a residual score?
- Does every mitigation have a completion condition someone could observe
  rather than assert?
- Does every monitoring signal name what is watched, the value that escalates,
  and who receives it?
- Does the Spec's own account of risk agree with the register, or has one of
  them moved?

Record which of these you read, not that verification passed. A register whose
section exists and whose contents nobody checked is the failure this split
exists to make visible.
