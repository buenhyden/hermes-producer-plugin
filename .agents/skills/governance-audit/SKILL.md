---
name: "governance-audit"
description: "Audit governance, documentation, scripts, templates, fixtures, and runtime surfaces against current authority and produce an actionable disposition. Use this Skill when a surface may hold a duplicate, obsolete, unowned, or conflicting artifact, when a deletion needs its consumers proven absent before it is safe, or when ownership of a rule or a path has become ambiguous."
metadata:
  title: "Governance Audit"
  version: "5.0.4"
  type: "governance/skill"
  status: "active"
  owner: "Governance Architect"
  updated: "2026-11-19"
---

# Governance Audit

## Trigger

### When to Use

Audit governance, documentation, scripts, templates, fixtures, and runtime
surfaces against current authority and produce an actionable disposition.

### When Not to Use

This Skill grants no authority to edit: a disposition recommendation does not
authorize the caller to edit another role's surface, and a read-only auditor
does not perform the removal that step 3 returns to its single current owner.

## Procedure

### Steps

1. Inventory the surface from the repository rather than from memory. Each
   question below has one command that answers it, so two audits of the same
   surface reach the same numbers instead of each inventing a method:

   | Question | Command that answers it |
   | --- | --- |
   | What is actually tracked here? | `git ls-files -- <path>` |
   | What still points at it? | `git grep -n -- '<name>'` |
   | Does every document resolve to one profile? | `python3 scripts/validation/documents.py contracts --mode all` |
   | Do the links between them resolve? | `python3 scripts/validation/documents.py cross-links` |
   | Is the lifecycle position legal? | `python3 scripts/validation/documents.py lifecycle` |
   | Do the root and provider routes still agree? | `python3 scripts/validation/runtime.py doc-governance` |
   | Is every script registered and within its limit? | `python3 scripts/validation/workspace.py script-inventory` |

   Treat generated counts and historical snapshots as observations, not
   authority.

2. When a finding concerns Skill resource closure or release/derived retention,
   consume [Skill Package Conformance](../skill-package-conformance/SKILL.md)
   evidence. Its missing output or incomplete stage stays unresolved here.
   Classify each finding as current, conflicting, duplicate, obsolete,
   unowned, or conditionally required. A classification carries the command
   output it came from, because "obsolete" and "nobody searched" look identical
   in a report that omits its evidence.
3. Return each disposition to its single current owner. That owner promotes
   still-valid meaning before an approved removal of a conflicting or duplicate
   source; a read-only auditor does not perform that mutation.
4. Prefer deletion over aliases, redirects, ledgers, or frozen
   inventories. Use a Stage 98 Tombstone only for a proven continuing external
   route.
   Before an actual disposition, apply Documentation Protocol's candidate
   preconditions: ask the accountable owner about holds and both current and
   historical consumers; identify the exact committed source with `git log`
   and `git ls-tree`; use `git cat-file -e` to confirm the commit and blob
   exist, and `git fetch` then `git merge-base --is-ancestor <commit> origin/<branch>`
   to confirm that the fetched retained delivery branch (`dev` for maintenance
   documents) reaches the commit; restore that
   blob into an isolated temporary directory and compare its bytes with the
   preserved candidate. Refuse a missing or reflog-only source, a commit left
   only on a squashed or deleted branch, an unequal restore, or an unresolved
   consumer or hold. For an actual Git LFS pointer or submodule gitlink,
   compare the payload or referenced commit content, not the pointer. Record the observations and
   the current instruction's scope in the existing Task before removal.
   Follow the step order Documentation Protocol section 5 fixes, from
   acceptance to the regression and security checks.
   Preserve frozen originals and the temporary comparison result without
   treating a hash, role name or passing command as authorization. This
   procedure runs for a named disposition, never as an ongoing Archive gate.
5. Keep policies semantic, Skills procedural, Registry profiles structural,
   fixtures concern-based, and validators derived from current sources.
6. Assign affected links, indexes, adapters, tests and script inventory to their
   existing owners for the same logical change.
7. Refresh the step 1 checks affected by changed inputs. Apply Quality Standards
   and Postflight to retained evidence and any broader profile the phase or
   uncertain impact requires; handoff alone adds no aggregate. Record actual
   commands and before/after observations in the Spec Task.

#### Inputs

- The user-approved scope and current Spec Task are known.
- Current Stage 00, applicable Architecture, Stage 99 Registry, and relevant
  runtime or Operations owners have been read.
- Existing worktree changes are identified and preserved. The audit scope names
  its revision, paths, decision owner and applicable resource/cancellation constraints; disposition
  recommendations do not authorize the caller to edit another role's surface.

#### Related Documents

- [Agent Governance Hub](../../README.md)
- [Documentation Lifecycle](../../../docs/00.workspace/03.process/0008-template-document-lifecycle.md)
- [Role Activation](../../governance/role-activation.md)
- [Spec-Driven SDLC](../spec-driven-sdlc/SKILL.md)
- [Rule Conformance Audit](../rule-conformance-audit/SKILL.md)
- Document Registry (`docs/99.templates/registry.json`)

### Failure Handling

Stop when a deletion would discard an unpromoted current rule, overlap user
work, require new external authority, or leave ownership ambiguous. Report the
exact blocker instead of preserving all history by default.

Stop when a command in step 1 cannot run, and record which question is
therefore unanswered. Preserve completed findings when a command times out or
an actual resource limit ends the invocation, name the owner of the remaining question, and retry only after
a changed prerequisite within any applicable actual resource limit. An unanswered question is
not a clean result; a surface never searched is not evidence of absence.

## Outputs

### Artifacts

This Skill produces classified findings, each carrying the command output it
came from, and a disposition returned to its single current owner.

### Handoff

Step 6 assigns affected links, indexes, adapters, tests and script inventory to
their existing owners, and step 7 records actual commands and before/after
observations in the Spec Task; handoff alone adds no aggregate.

## Verification

### Checks

Each claim carries the observation that proves it:

- "No unresolved consumer" means `git grep -n` for the removed name returns
  nothing outside the record of the removal itself.
- "One owner" requires concrete path/containment and handoff review against the
  canonical roles. Document shape and valid links alone do not prove it.
- "No compatibility route" means the diff adds no file, alias, or redirect
  carrying the retired name.
- "The checks pass" names the applicable checks, actual inputs and observations;
  an unchanged valid result is distinguished from a refreshed execution.

A claim without its observation is not a finding. It is the audit's own
opinion, and the next reader cannot tell the two apart.

### Limits

These observations settle only the claims made about the inputs read; they do
not establish that the governance surface has no finding outside those inputs.
