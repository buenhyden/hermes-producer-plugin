---
title: "Documentation Protocol"
version: "20.6.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-24"
artifact_id: "WS-PRC-0002"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Documentation Protocol

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define how governed documents acquire authority, where execution evidence
lives, how current content is retained, and how Stage 99 contracts are applied.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
follows the Stage 00 policy control in [Approval Boundaries](../04.quality/0001-approval-boundaries.md).

##### Applies To

Applies to tracked documentation, root documentation routers, document links,
runtime-generated output, and every human or agent that creates, changes,
completes, retires, or references a governed artifact.

###### Exclusions

Evidence artifacts and transient records follow their own owners, not the
retention and removal rules of section 5: runtime logs, CI artifacts, agent
memory and context ([Memory and Context](../../../.agents/governance/memory-and-context.md)), and any
Vault or personal knowledge area under its own rules. Governed Stage 05
documents, incidents and postmortems included, are governed documents and
follow section 5.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before authoring a governed path | Resolve every governed path through `docs/99.templates/registry.json` before authoring it; unknown or ambiguous profiles fail closed (section 1). | `scripts/validation/documents.py contracts` (Verification) | none |
| R2 | An approved Registry profile, form or policy differs from a current common target or requirement | Approval does not freeze a contract: it changes through a reviewed Stage 99 or Stage 00 change and its approval history stays as the baseline; a directed common target form that is not yet adopted does not govern, so each document role's current Registry profile governs until that role's migration lands, and the new edition's approval and adoption follow AI Agent Standards section 6 (section 1). | manual review | none |
| R3 | Authored document metadata and form instructions | Expose one classifier, `type`, as `family/kind`; the Registry may use `family:kind` internally only behind its tested bijection; current governed Markdown follows the Registry's canonical key order, uses a single flat Frontmatter mapping, and double-quotes every scalar; shared Markdown forms use registered uppercase author tokens and the date token; native forms use double-underscore uppercase tokens; every instruction is an author-prompt HTML comment, labeled in the form's prompt language, removed during instantiation (section 1). | `scripts/validation/documents.py contracts` (Verification) | none |
| R4 | The `owner` key | It names the party accountable for a document's content: one of the canonical roles, or `Project Maintainers` where the content needs human authority; it does not name the writer; the default writer comes from Role Activation Requirements item 7 and may differ from the owner (section 1). | none | none |
| R5 | A closed audit item, such as an earlier prompt package's OPEN or handoff item | It is not current work and is never repeated as a question, a blocker, a check or the stated reason for code; an identifier kept for traceability changes no current state; a real remaining obligation is stated in its owning Task by its function, current owner and completion condition (section 1). | none | The owning Task's statement of the obligation (section 1). |
| R6 | Policy text and other surfaces | Do not repeat Registry field lists, lifecycle graphs, allowed-set selectors, or form bodies in policy; do not use a README, provider adapter, template comment, fixture, generated artifact, or retained payload as a second document contract (section 1). | none | none |
| R7 | Each owner-ID family | The effective allocation floor is the maximum of the committed `HEAD` Stage 99 `identity_controls.issued_high_water` value and verified historically issued owner IDs in reachable Git history; an ID remains issued when its former document is absent from the current tree; historical issuance establishes identity consumption only and cannot adopt a recovered policy, authenticate approval, or establish completion or retirement (section 1). | none | none |
| R8 | Owner-ID restoration and allocation | Evidence-backed restoration may raise the Registry map to the floor without inventing a current owner document; new owner IDs allocate sequentially above the floor, starting at `floor + 1`; each new owner document and the matching Registry increase form one atomic logical change; lower unused numbers and gaps are never reusable; unproved increases, gaps and decreases fail validation; Plan, Task, evidence-member and other component IDs compose their owner and do not advance this map (section 1). | validation (section 1) | none |
| R9 | A numbering generation in Stage 99 `identity_controls.numbering_generations` | It renumbers its owner prefixes exactly once from 0001; its migration table maps each former ID and path at the base revision to the current ID and path, and history before the conversion is read through that table (identity frontmatter and link targets as converted, prose and evidence as written), and history before several generations through each of their tables in generation order; the introducing change issues the migrated owners from 0001 without gaps; afterwards only IDs added after the base revision count as issued for those prefixes, the committed high-water is the floor, and gaps are never reused; former IDs kept in Git history are resolved through the table rather than as current owners (section 1). | none | The generation's migration table (section 1). |
| R10 | Owner-ID allocation and restoration | They require complete reachable Git history and verified owner-document identity evidence, including reachable recovery history when it contains issued records; missing, unreadable or shallow required history is unavailable; neither a recovery-ref name nor an unverified number proves issuance; do not create a parallel ID ledger or maintain branch-head and recovery-commit inventories in governed packages; such evidence records an observation and grants no current execution authority (section 1). | none | The owning Task records the focused verification command, source observation and result, with the baseline Git revision needed to identify the bytes inspected (section 1). |
| R11 | Contract adoption state | It has one machine ledger, the Stage 99 Registry's `contract_adoptions` and each profile's `retention_mode`; a human view of that state is derived from the ledger and never edited as a second source; Task status, blockers and open follow-ups stay with the owning Spec Task and are not part of this ledger (section 1). | `scripts/docs/derive-adoption-view.py` regenerates the README table; `scripts/validation/docs_ledger.py` fails on view drift; the Registry contract check covers values the views do not show (section 1) | none |
| R12 | Stage authority | Each stage holds only the authority the Stage boundaries table assigns it (section 2). | none | none |
| R13 | Spec Package identity | The canonical identity is `SPEC-####`, declared by the Spec in `artifact_id`; a Plan has exactly one `parent_ids` entry naming that Spec and a Task exactly one naming its Plan; resolve package identity through these typed, path-bound relationships; current documents do not duplicate `spec_id` (section 2). | none | none |
| R14 | Spec and Plan status under the authority-only contract | Status expresses authority alone and Task owns actual execution; draft authoring, research and review within the current user scope are preparation, not implementation authority; approved permits scoped execution, cancelled and superseded withdraw it; Registry profiles own the allowed states and edges; both parents must be approved before starting, resuming or completing execution; re-review retains actual Task states and evidence while stopping active execution and completion until both parents are approved again; approval does not refresh stale proof; completed execution leaves the parents approved; relationship arrays retain cardinality, including one reciprocal successor (section 2). | Registry profiles | none |
| R15 | Package execution state | All consumers obtain it from the shared read-only `package_execution_view`; blocked work blocks the view; active work or started work with unfinished obligations remains incomplete; waiting work without a start does not imply execution; invalid or unavailable inputs have no execution-state value, are not complete, and retain diagnostics; a valid incomplete query is an observation, not a check failure; for authority-only packages no consumer writes the view back to Spec, Plan, README, a cache or another progress store; a navigation index carries no independent status/date/progress (section 2). | `package_execution_view` | Its diagnostics (section 2). |
| R16 | Historical states and `sync-status` | Historical Spec/Plan states are retained as recorded; `sync-status --task <task-path>` is a read-only preview and `sync-status --write` is rejected; checks never write, and structural checks never authenticate consent (section 2). | `sync-status` | none |
| R17 | A Task's execution source | It has one: frontmatter for a single work unit, or the registered Execution Items H4 for multiple work units under the same owner, scope and strongest change kind, which forbids a competing frontmatter status; issued item identity cannot be deleted, reused or changed into another mode; all consumers use the same effective-Task parser; invalid input is unavailable rather than guessed; a blocked item blocks its affected work and overall completion, independent items may continue within current authority, and actual executable work is required to resume the affected item; items grant no additional approval, role or writing scope; a Changes table cannot create a second execution-state source (section 2). | the effective-Task parser | none |
| R18 | Completion and Promotion | Completion counts every required Task and item, the Spec criteria, actual checks, the review each Task's Review risk requires and the handoff to durable owners; the Plan records the Work Breakdown, planned verification and Promotion Map; the actual Promotion sits in one place, the Handoff > Promotion Receipt of the integrating Task; each criterion keeps one final decision owner in Criterion Decisions; criteria link by full Spec AC ID and evidence from another Task is cited as TaskID::EVD-ID; a mechanical reference match or a role name is no authentication of approval (section 2). | none | The Promotion Receipt and Criterion Decisions table (section 2). |
| R19 | A Task's Evidence | Every original cell and its order are preserved; FAIL, ERROR, NOT_RUN and CANCELLED never become PASS; a Required=false row never exempts a required criterion; NOT_APPLICABLE needs an actual applicability judgment and an owner; only an actual later observation of the same guarantee with the semantic review its Review risk requires resolves a past failure; a resolution claim for a different criterion or Work Unit resolves nothing and stops blocking completion only when a separate reviewed resolution of the same scope exists; a command string or input change alone never decides equivalence; a merge, passing hosted check, tag or release never accepts a criterion by itself, only the Task's Criterion Decisions row does; rows already preserved are never rewritten; the final document update verifies relations, form and state and does not rerun unrelated checks against itself (section 2). | none | The Task's Evidence and Criterion Decisions rows (section 2). |
| R20 | A retained evidence reference changes form | It may change between a full 40-character Git commit ID and its canonical GitHub Markdown commit link only when both identify the same retained commit in complete, readable history of the repository identified by this checkout's Git origin; the check, command or review, result, remaining evidence text, and acceptance binding must stay identical; query strings, fragments and different repositories do not qualify; it supplies neither approval nor a substitute for proof integrity or actual observations (section 2). | none | none |
| R21 | A cancelled Task or item, or a changed acceptance input | It retains its reason, scoped approval and disposition of every mandatory acceptance obligation (reassignment to a valid non-cancelled Task or an actual approved scope change); cancellation does not waive required verification; issued members cannot disappear silently; a changed Spec acceptance contract, scope or relevant input invalidates affected completion evidence, and under the authority-only contract changed criterion identity, meaning or Check mapping also invalidates its bound proof; new work gets a new Task rather than reopening completed work (section 2). | none | none |
| R22 | A final rewrite of the current description | It does not keep the execution authorization of the time as a repeated instruction; the original Task's failures, approvals, acceptance and remaining duties stay as they are and the current meaning is handed to the owning Stage 00, 01, 02 or 05 owner; a changed Scope is never accepted automatically on old completion evidence; existing Contracts, AC meanings and IDs, Work Unit assignments, Check links and completed Task text stay unchanged; an actual change of duty is never exempted and goes through a new Task or an approved scope change; criterion evidence is rechecked with the original strict reader, and a nested rebase, shallow or missing history or a review of another candidate is not allowed; the review Task's own completion must meet every ordinary acceptance, verification, review and Promotion rule; a parent re-review still blocks execution and completion; the checker writes no record or state (section 2). | the original strict reader | none |
| R23 | An `Authority Rebase` row | Another Task of the same package may place one row moving a completed Task's first proof commit to a later reachable commit at which that Task is still completed; Review must point at the PASS owner-review Evidence of that Task; a rebase onto itself, a duplicate or a nested rebase is not accepted; a Task, Spec or Plan change after the moved commit is refused again; an actual change of duty in a Criterion, Work Unit or observation row is never exempted (section 2). | none | The PASS owner-review Evidence the row points at (section 2). |
| R24 | A new run after a reviewed correction | It does not rewrite the original completion record; the exact candidate of the correction receipt and both reviews keep verifying at the same reachable historical commit; the current review owner's ordinary completion and unchanged-input checks stay separate; a new AC, Work Unit or Task added after that candidate is compared under the existing prospective extension rule; the original Contracts, AC rows, Work Unit rows, Global Constraints and the candidate marker must stay unchanged and the new Task needs an actual instruction and new ID assignments; when the candidate is gone, the history is incomplete or an existing meaning changed, the evidence is unavailable; this path allows no new description correction, nested rebase, receipt reissue, acceptance of a new duty from past completion evidence or PASS cache (section 2). | none | none |
| R25 | A completed package | It grants no permission to resume and no current policy authority; once its durable contracts are promoted to their current owners, it leaves Stage 03 for Git history under the `git-history-only` retention mode, with its native contracts, and does not move to Stage 98 (section 2). | none | none |
| R26 | Common governance documents | They are not project stage documents and use only the metadata required by their registered governance profiles (section 2). | none | none |
| R27 | Method vocabularies | They refine an owning artifact and do not create parallel families: PRD, SRS, and Interface Requirement are views of one Requirement Package; Architecture Descriptions apply [arc42](https://docs.arc42.org/section-9/) proportionally and use C4 as a diagram-selection checklist; ADRs own one architecturally significant decision; Stage 03 applies the Spec Kit sequence conceptually while retaining separate Task records; Guides declare a primary Diátaxis reader intent, and Stage 90 Reference remains a provenance-bearing evidence family; Incidents and Postmortems apply factual, blameless SRE practices (section 2). | none | none |
| R28 | A decision that changes a component boundary or interface ownership, the direction of a dependency between components, a technology or external dependency at a boundary, or an accepted quality trade-off, or adds an instruction surface, document family or stage | It needs its own ADR; a change that refines a view without altering any of these amends the Architecture Description only (section 2). | none | none |
| R29 | An accepted decision | Current Stage 01 or Stage 02 authority names it, beyond its own body and the stage index that lists it; an amendment and the decision that authorized it are recorded in both places rather than in either one alone (section 2). | none | none |
| R30 | A specific release event | The repository uses `external-release-evidence` mode: the Release Runbook owns the repeatable procedure, and the owning Spec/Task, reviewed pull request, CI run, changelog when applicable, Git tag, and hosted release evidence own the event (section 2). | none | The listed release evidence (section 2). |
| R31 | Removing a completed Spec Package | Completion and removal are separate actions; after explicit removal approval, delete the completed package from Stage 03 and repair the Stage 03 index and current links in the same change; before that approval, keep it for review in Stage 03 and do not automatically remove or reopen it (section 3). | none | none |
| R32 | Spec Package completion | Every durable contract the package implemented is already stated by current Stage 00 governance, Requirement, Architecture, or Operations authority, and the Plan declares each statement and the document carrying it; a package that promoted nothing declares that in one explicit statement (section 3). | none | The Plan's declarations (section 3). |
| R33 | Promotion | The kind of contract chooses the receiving stage, the one that already owns that kind of rule under section 2; a Registry-realized contract is stated by the Stage 00, 01, or 02 rule that delegates it to Stage 99, never by a restatement of the mechanic; Stage 00 does not thereby become an SDLC stage and carries none of the stage metadata section 2 reserves for project documents (section 3). | none | none |
| R34 | Removal eligibility | It is a computed and reported fact rather than an authorization, and never derives from package age, package count, completion date, commit identity, branch, or merge (section 3). | none | none |
| R35 | A document's version | The initial version is the Registry template seed; first stable approval advances a new document to `1.0.0`; status and version are independent; use a patch for corrections and metadata alignment without a meaning change, a minor version for compatible additions, and a major version for incompatible responsibility or contract changes; template revision history belongs to the Registry contract and Git; Versioning owns the increment rules (section 4). | none | none |
| R36 | A governed edit | It moves both `updated` and the version, including a patch-level correction that changes no meaning; a date found running behind is corrected by the next edit to that document, and no sweep recomputes dates that nothing asserted; `sync-status` writes no document and is not an authoring exception (section 4). | none | none |
| R37 | Copy forms and metadata values | Copy forms contain required metadata only; add optional metadata only when an actual value exists; relationship values are arrays with profile-declared cardinality, single-successor reciprocal supersession remains singular, and Plan and Task direct-parent arrays each contain one appropriately typed identity; cancellation is an object with reason, authorization_ref and criteria_disposition, whose references preserve the actual approving source and do not authenticate consent; scalars are double-quoted strings, dates are ISO dates, timestamps include a timezone, and booleans remain booleans; instantiate only the selected profile's applicable sections and metadata before validation (section 4). | none | none |
| R38 | Markdown value tokens | Use uppercase snake case inside double braces; common values use TITLE, OWNER, UPDATED, ARTIFACT_ID and PARENT_ID consistently, and the same title in metadata and H1 uses the same TITLE token; native name/description and other provider-specific values retain their native tokens and never receive an inapplicable governed Markdown envelope; the selected contract owns the sole promotion receipt (section 4). | Registry template_defaults (section 4) | none |
| R39 | Prose language of profile-resolved documents | The selected profile's `prose_language` sets it: README routers, the Stage 05 operations documents and the Stage 90 pack documents are Korean-first; folder and root `AGENTS.md` routers, the other `.agents/` documents and current non-README Stage 01, 02 and 03 writing are English-first; each profile's `prose_language` realizes this common rule and may not contradict it; owners and actual readers choose the language of Stage 90 record prose (`owner-defined`); changing any other profile's language is a Stage 00 amendment under Approval Boundaries; quotations, actual logs and completed records keep their original language; translation must never change the shared meaning; an English-first document keeps a vocabulary table's `Korean` column (section 4). | Registry `en-first` declarations (section 4) | none |
| R40 | A file that no Registry profile resolves | It keeps the language of its actual readers, as section 4 lists per file; a configuration file follows its native format, and a new comment in it matches the language of that file's existing comments (section 4). | none (no prose check reads these files) | none |
| R41 | The scope of the language rule | It applies to explanations; code, commands, paths, stable IDs, native keys, state names and machine-read headings and markers keep their original grammar; a native document follows its native format and actual readers and gets no shared Markdown envelope; a frozen Archive and completed records keep the language and contract of their time (section 4). | none | none |
| R42 | Form explanations and author-prompt comments | They follow the language of the documents the form creates, and so does the comment label; profiles that share a form choose compatible language policies; a historical input with no language declaration takes the fallback of its time, and the frozen original is not rewritten; a language policy is neither a lifecycle state nor a new approval gate (section 4). | prose checks for Korean-first and English-first documents; semantic review for owner-defined prose (section 4) | none |
| R43 | Explanations in two languages | State the actual reader purpose and keep one owner of the meaning; do not create duplicate editions of one policy or translate retained originals in bulk (section 4). | none | none |
| R44 | Operations Guides, Policies and Runbooks | Each owns its stated content; a Guide's Reader Intent and a Policy's existing controls move into the matching items of the new role forms; a heading, comment, empty list or placeholder alone does not count as substantive content; an item that does not apply explains why and names its actual owner; service-specific commands, or a duty to always write all three role documents, are not fixed in the shared forms; record semantic review of the changed documents apart from actual observations (section 4). | the Registry, the form and the reader verify form, order and generic content boundary (section 4) | Recorded semantic review, apart from actual observations (section 4). |
| R45 | Links in tracked files and directory indexes | Use repository-relative links in tracked files; when a governed document is added, relocated, or retired, update the README that indexes its directory, or the parent's row for a directory without a README (section 4). | none | none |
| R46 | Current navigation READMEs | Use `common/readme`, constant `active`, and the README form the Registry profile binds (`root-readme`, `stage-readme`, the local README-SURFACE-FORM-1, `service-readme`, or the archive catalog's own form, with the sections section 4 lists); each logical role section carries its registered subsections while a common-envelope document uses the adopted physical outer; native output syntax stays separate; no unregistered outer or role heading is added; the Documents index sits under the logical role parent that `readme.documents_parent` and `readme.documents_heading` name and uses Path and Purpose, excluding manual status, date and completion columns; existing stable reference package anchors retain their own registered form until a later phase binds them; move README-owned rules to their actual policy owner before replacing them with navigation (section 4). | none | none |
| R47 | A folder README | It indexes the direct members of its directory and links a child directory as its folder or its existing README; no block names two entries inside one descendant directory (a README link counts as its folder; a prose paragraph may cite files as evidence); a folder-shaped link label must match its target (section 4). | `readiness.py doc-readiness` (`DOC_README_DESCENDANT_LISTING`) (section 4) | none |
| R48 | A path marked `linguist-vendored` | It is third-party content kept as received; the descendant-listing, Korean-first, and README identifier checks skip a vendored README, the path-label and cross-link checks do not; a README a Registry target governs is never vendored; the project owns and reviews the marking and never marks a document it authors (section 4). | the named checks (section 4) | none |
| R49 | Numbered-stage references outside `docs/` | Individual numbered-stage documents must not become current runtime authority through a reference, across root, provider and GitHub surfaces, Skill resources, templates, and generated output in every listed link form; normalize encoded targets, case, separators, anchors and slash-containing refs before checking; a fence is not an exemption and invalid fixtures must have a bounded test purpose; review plain paths, identifiers and historical decisions semantically, since replacing a forbidden link with an ID does not remove its authority claim; issue forms may collect optional coordination IDs and acceptance context without treating them as policy (section 4). | checking and semantic review (section 4) | none |
| R50 | Machine access to a target | It is a separate consumer relationship, not a citation exception; admission names the target or validated selector, actual consumer, necessity and validity boundary, and a claimed consumer alone supplies no proof; only the admitted relationships section 4 lists exist, and other relationships require review at this owner before use; no Stage 99 wildcard, matching extension, sibling file or arbitrary Markdown reference inherits admission; removing a consumer invalidates its admission (section 4). | review at this owner (section 4) | The owning Task records the concrete inventory and verification (section 4). |
| R51 | Links to the Archive | A current document may link to the Archive index; a link to a former Stage 98 body can record a Git-history reference under upstream ADR-0014; preserve published historical citations; current Requirements, Architecture and Specs may not cite an archived body as an explicit normative target in `Normative` and `Normative Links` sections and Spec requirement and architecture authority cells (section 4). | readiness (section 4) | none |
| R52 | Link roles | A link has one of four roles the Registry's `link_classes` define: a normative link cites the canonical owner's ID, the applied edition and the applied scope, and must resolve (Related Documents and traceability entries are normative); an evidence link is a Task Evidence Location naming the candidate revision, input, result and location of a check; a historical link is `commit:path` with byte-for-byte recovery and is not authority; a navigation link asserts only that its target, and its anchor when it names one, exists (section 4). | Registry `link_classes` (section 4) | none |
| R53 | Release document role and relation keys | No profile registers a separate Release document role under any name; release facts belong to Task evidence, the operations procedures, Git tags, GitHub Releases and the CHANGELOG release history; among frontmatter relation keys, only the supersession pair is written on both sides (section 4). | the Registry check; `cross-links`; the lifecycle check (section 4) | none |
| R54 | Evidence artifacts and transient records versus governed Stage 05 documents | Runtime logs, CI artifacts, agent memory and context, and Vault or personal knowledge areas follow their own owners, not section 5; governed Stage 05 documents, incidents and postmortems included, follow section 5 (Exclusions). | none | none |
| R55 | A governed document that is no longer current | It leaves its stage: a `move-frozen-body` profile moves it to the matching Stage 98 disposition when its owning Task records that the body is needed as audit or security evidence and otherwise removes it from the tree, a `git-history-only` profile removes it from the tree, and Stage 00 and 99 documents are edited in place; disposition requires its own authorization and is atomic with inbound-link reconciliation and any required replacement or current-owner record (section 5). | `scripts/validation/docs_ledger.py`, only for the stage sets section 5 states against the ledger (section 1); none for the disposition itself | none |
| R56 | The `move-frozen-body` mode | It is recorded as an exception on the role core adoption record with its condition, owner, verification, review and removal criteria, and lapses when that exception is removed (section 5). | none | The adoption record's exception (section 5). |
| R57 | A completed package in Stage 03 | It stays only while a named live consumer, an unresolved hold, or a removal still awaiting its authorization keeps it; the Stage 03 index carries no status; when only the authorization remains, the review asks for it, and the package leaves only under its own removal authorization (section 5). | none | The live retention-review Task records each kept package's reason (section 5). |
| R58 | Before moving or removing a candidate | Its owning Task records the exact path and source revision, current and historical consumers, retention value, and any legal, audit, recovery or owner hold; an unresolved hold or consumer blocks the candidate; a disposition relying on Git history requires a committed source blob reachable from the retained delivery branch (its fetched remote-tracking ref, an ancestor relation, and none of the excluded sources section 5 lists) and a temporary restore whose bytes, or LFS payload or submodule commit content, equal the preserved original; keep the original until this comparison succeeds (section 5). | none | The owning Task's record (section 5). |
| R59 | Disposition order | The fixed order is 1. Acceptance, 2. Promotion check, 3. Hold and authorization (the receipt names who was asked and when; "none recorded" does not answer it), 4. Recovery proof, 5. Removal impact check with the removal staged, 6. Removal in one change atomic with consumer rewiring and inbound-link reconciliation, 7. Regression and security checks; a failed step stops the candidate there (section 5). | steps 5 and 7 only: the cross-link, readiness and affected checks, and the regression and security checks (section 5); none for the other steps | The receipt (section 5). |
| R60 | The disposition receipt and authorization | The receipt names the executing owner, current approving instruction and its exact scope, hold assessment, source `commit:path`, restore comparison, consumer and link disposition, and executable rollback route; these are disposition-time preconditions in the existing Task, not a new retention ledger or recurring Stage 98 scan; when the candidate includes the Task that completed it, that Task fixes its acceptance decision, promotion and lifecycle authorization before the final source commit; the removal authorization is recorded in a Task before the removal; only the post-commit receipt may rest in the current owner's existing removal record; a removed body is never edited to carry its own final hash (section 5). | none; automated observations may establish object reachability and byte equality but cannot authenticate consent or waive a hold (section 5) | The receipt (section 5). |
| R61 | Stages 01, 02 and 03 | They hold no document in a `superseded`, `deprecated`, `retired`, `rejected` or `cancelled` status, except a cancelled Task inside a live package; current documents use the current Registry form and no older form is kept (section 5). | the lifecycle check (`LIFECYCLE_NONCURRENT_STATUS`) (section 5) | none |
| R62 | A Stage 98 disposition | It carries the required meaning the disposition table assigns: `01.superseded/` the document that replaced it, `02.retired/` why it was withdrawn, `03.resolved/` closure evidence and current corrective-work owner, `04.tombstones/` the metadata-only external route (section 5). | none | none |
| R63 | A standing README, folder `AGENTS.md` router or folder `CLAUDE.md` shim | It is `retain-in-place`: edited in place to describe its directory's current contents and leaving only with that directory; a Stage 90 pack README leaves with its pack under `git-history-only` (section 5). | none | none |
| R64 | Retention modes and Stage 98 bodies | Every profile declares one `retention_mode`; Git history is the only recovery record for a former Stage 98 body; no Stage 98 record carries the excluded artifacts section 5 lists; a frozen Stage 98 body keeps the form it had when it froze, is never checked against a current form or contract, and is never edited in place, a correction using a current successor; a disposition directory is created by the change that first uses it; secret-bearing history follows security policy before retention policy (section 5). | none | none |
| R65 | A retained body and supersession | A retained body is historical evidence, never current authority; historical approval is not re-evaluated by current validation; missing history or approval provenance is unavailable, never approval; both sides of a supersession pair are written in the same change (section 5). | lifecycle validation of `superseded_by` and `supersedes` (section 5) | none |
| R66 | Parallel Tasks | A canonical role name is no exclusive executor ID and does not limit the number of Tasks; independent parallel work names write scopes that do not overlap the actual assignees under Role Activation and is reviewed separately; the checks for a non-empty Task owner, duplicate paths, authority, state and history stay, and the registered WIP controls do not change (section 5). | the named checks (section 5) | none |
| R67 | Registry profile fields | Profiles declare fields only when their lifecycle needs the meaning (section 6). | none | none |
| R68 | Incidents and Postmortems | A resolved Incident records an actual timezone-qualified resolution timestamp and observed closure evidence; the Postmortem decision, rationale and owner are recorded in the Incident's Resolution > Remaining Work; a resolved Incident may stand without a Postmortem; an existing Postmortem retains its package identity and requires a resolved Incident before publication; published Postmortems retain substantive analysis and corrective actions with accountable owner, observable review/resume trigger, current tracking owner and verification (section 6). | none | The Incident's Resolution > Remaining Work (section 6). |
| R69 | Superseding a published Postmortem | It becomes `superseded` only when the owner, with the operations decision owner, names a published Postmortem in another Incident bundle that re-analyzes the same causal scope and carries every open corrective action, and both record the reciprocal relation; `superseded` keeps the analysis and action body and the linked Incident's resolution grounds; otherwise it stays `published`, and a predecessor already under `03.resolved/` is replaced by a current successor, never by editing the retained body (section 6). | the machine check; SRE Ops judges the actual handoff of open actions (section 6) | Review grounds comparing cause scope, current tracking owner of each action and verification condition (section 6). |
| R70 | Lifecycle dates, events and empty values | A voluntarily chosen date is an action detail, not a work-permission deadline; resolving, publishing, completing corrective work and approving disposition are separate events; optional fields with no value are omitted; placeholders, empty values, impossible dates, and fake transitions do not supply evidence; native and frozen documents keep their applicable form (section 6). | none | none |
| R71 | New documents reviewed, approved or executed before their first Git commit | Only for the explicitly registered profiles and destinations, an owning Task records the target identity, valid lifecycle path, actual prospective approving instruction, applicable authority and observed evidence, referenced through the Registry's conditional authorization field; a new accepted ADR additionally has an adoption reference from current authority; a new completed package meets all ordinary completion checks; this is no permission to invent intermediate commits or skip states; a bare terminal status, version, actor name or empty evidence does not qualify; no actual unit action inherits authorization from this mechanism (section 6). | the provider/human boundary authenticates approval; local checks verify declared scope and structure (section 6) | The owning Task's record (section 6). |
| R72 | Lifecycle migrations | The Registry owns them; a later schema change adds a document-contract generation only through a decision that states how current documents move to it; removed readers, adoption markers and migration records remain in Git history (section 6). | none | none |
| R73 | Spec execution state and reusable facts | Execution approvals, blockers, methodology decisions, progress and verification evidence belong in the owning Task; Stage 00 must not carry work-in-progress state; Memory and Context admits one current common-knowledge record only when no existing implementation or policy owner holds that fact; correction, expiry, source change and erasure invalidate dependent summaries before they can be used again (section 7). | none | none |
| R74 | `.workspace/**`, `.agent-work/**`, and provider-native memory | They are transient and non-authoritative, except the registered `governance:readme-workspace` README indexes, which are tracked, governed and carry no output; everything beside them is ignored and the repository enforces that; generated previews, diagnostics, dispatch packets, and audit output cannot become final policy or replace source inspection; never place credentials, private keys, auth stores, shell history, unredacted logs, or unapproved personal data there (section 7). | repository ignore entries, including the `.agent-work/**` entry (section 7) | none |
| R75 | Conflicting context | A lower tier that conflicts with a higher tier in the stated precedence (owning current authority > reviewed Stage 90 evidence > reviewed project fact > task-local context > transient runtime context) must be corrected, superseded, or explicitly dispositioned before it is used (section 7). | none | none |
| R76 | Creation, destructive normalization, status promotion, and retirement | Read-only discovery does not authorize mutation; these require the approval declared by `approval-boundaries.md`, the applicable Scope Gate, Authorization Gate, or Integration Gate, and the owning Spec scope; approval is prospective and cannot retroactively legitimize an earlier protected action (section 8). | Scope Gate, Authorization Gate, or Integration Gate (section 8) | none |
| R77 | New output paths and families | Do not create ad hoc final-output buckets, compatibility routes, or parallel document families; if a new path class is genuinely needed, amend the Registry, form, validator, and owning policy in the same approved Spec (section 8). | none | none |
| R78 | Governed Skill metadata | Only the Registry-selected common Skill profile serializes governed metadata inside the `metadata` namespace, under unprefixed keys and one shape without duplicate `governance.*` aliases; Registry and schema own the closed shapes; native permissions and model fields remain owned by the provider schema; metadata cannot authenticate approval (Native Skill Envelope). | Registry and schema (Native Skill Envelope) | none |
| R79 | Document verification | Run `python3 scripts/validation/documents.py contracts --mode all`, `python3 scripts/validation/documents.py cross-links`, and `python3 scripts/validation/readiness.py doc-readiness`; confirm each governed path resolves once, active links target current authority, the Archive index, or a former Stage 98 body as a Git-history reference, no redirect, compatibility copy, or unregistered output surface remains, no replaced or withdrawn document remains current authority, Stage 03 holds only packages with unfinished work or completed ones whose retention reason a Task records, and every retained document follows its profile (Verification). | `scripts/validation/documents.py`; `scripts/validation/readiness.py` (Verification) | none |
| R80 | A governed path the working tree changes against `HEAD` | A changed status moves only along an edge its profile declares; a new document starts at a status no declared edge reaches; a relocated document keeps the lifecycle of its previous path; a path that cannot be paired with exactly one previous path, or resolved to one profile, is reported rather than passed; an edit to a native-format path is not a lifecycle movement (Verification). | `scripts/validation/transitions.py` (Verification) | none |
| R81 | A narrower profile rule or a Stage 98 Tombstone | A registered profile may define a narrower language, lifecycle, or evidence rule for its artifact family; Stage 98 Tombstones remain exceptional, are reviewed against their Registry profile, and do not create general Archive, redirect, or active-stage link behavior (Exceptions). | manual review | none |
| R82 | Antigravity native files under `.agents/` versus common `.agents/` governance | Antigravity provider-native surfaces under `.agents/` (native `hooks.json`, `.agents/rules/*.md`, and `.agents/agents/*.md`) are governed by their native format and local native-asset binding, separate from common `.agents/governance/**`, `.agents/roles/**`, `.agents/skills/**`, `.agents/knowledge/**`, and `.agents/prompts/**`; do not force the shared Markdown envelope onto them, do not treat file presence as proof of live provider loading or hook enforcement, and defer root versus nested `AGENTS.md` loading differences to Provider Support (section 4). | manual review and native runtime checks | none |
| R83 | An outer section of a common-envelope document or form repeats a section of its own body | Leave the outer section out; the typed relations under `관련 문서` stay (section 4). | `tests/template_contract/documents/test_outer_section_twins.py`, which reads no Spec Package | none |
| R84 | The file name and ID of a Stage 00 document | The file is named `0001-<slug>.md`, numbered within its folder, and its `artifact_id` uses the prefix that the architecture and archive contract gives for the folder; README and router files are exempt (section 2). | `scripts/lib/architecture_archive.py` checks the prefix; the file name is a manual review | none |

The rule text below is canonical; this table is its index.

###### 1. Authority and contract resolution

Stage 00 owns human-readable policy meaning, approval, responsibility, and
method boundaries. Stage 99 owns the executable Registry, schemas, profile
contracts, forms, and validation. Resolve every governed path through
`docs/99.templates/registry.json` before authoring it; unknown or ambiguous
profiles fail closed.

Approval does not freeze a contract. When an approved Registry profile, form or
policy differs from a current common target or requirement, it changes through
a reviewed Stage 99 or Stage 00 change. Its approval history stays as the
baseline. A directed common target form that is not yet adopted does not
govern: each document role's current Registry profile governs until that
role's migration lands, and the new edition's approval and adoption follow
[AI Agent Standards](../01.project/0001-standards.md) section 6.

Authored documents expose one classifier, `type`, as `family/kind`. The
Registry may use `family:kind` internally only behind its tested bijection.
Current governed Markdown follows the Registry's canonical key order, uses a
single flat Frontmatter mapping, and double-quotes every scalar. Shared Markdown
forms use registered uppercase author tokens and the date token; native forms
use double-underscore uppercase tokens. Every instruction is an author-prompt
HTML comment, labeled in the form's prompt language, removed during instantiation.

The `owner` key names the party accountable for a document's content: one of
the canonical roles, or `Project Maintainers` where the content needs human
authority, as for most Stage 00 role contracts and the root README. It does not
name the writer. The default writer comes from
[Role Activation](../../../.agents/governance/role-activation.md) Requirements
item 7 and may differ from the owner.

A closed audit item, such as an earlier prompt package's OPEN or handoff item,
is not current work. It is never repeated as a question, a blocker, a check or
the stated reason for code; an identifier kept for traceability changes no
current state. A real remaining obligation is stated in its owning Task by its
function, current owner and completion condition.

Do not repeat Registry field lists, lifecycle graphs, allowed-set selectors, or
form bodies in policy. Do not use a README, provider adapter, template comment,
fixture, generated artifact, or retained payload as a second document contract.

For each owner-ID family, the effective allocation floor is the maximum of
the committed `HEAD` Stage 99 `identity_controls.issued_high_water` value and
verified historically issued owner IDs in reachable Git history. An ID remains
issued when its former document is absent from the current tree. Historical
issuance establishes identity consumption only; it cannot adopt a recovered
policy, authenticate approval, or establish completion or retirement.

Evidence-backed restoration may raise the Registry map to that floor without
inventing a current owner document. New owner IDs allocate sequentially above
the floor, starting at `floor + 1`; each new owner document and the matching
Registry increase form one atomic logical change. Lower unused numbers and
gaps are never reusable. Unproved increases, gaps and decreases fail validation.
Plan, Task, evidence-member and other component IDs compose their owner and do
not advance this map.

A numbering generation in Stage 99 `identity_controls.numbering_generations`
renumbers its owner prefixes exactly once from 0001. Its migration table maps
each former ID and path at the base revision to the current ID and path, and
history before the conversion is read through that table: identity frontmatter
and link targets as converted, prose and evidence as written. History before several
generations is read through each of their tables in generation order, so a
later generation may renumber a prefix an earlier one already renumbered. The change that
introduces a generation issues the migrated owners from 0001 without gaps.
Afterwards only IDs added after the base revision count as issued for those
prefixes, the committed high-water is the floor, and gaps are never reused.
Former Archive bodies, frozen evidence and past commits in Git history keep
their former IDs, which name the former-generation document; a reader resolves them through
the table rather than as current owners.

Allocation and restoration require complete reachable Git history and verified
owner-document identity evidence, including reachable recovery history when it
contains issued records. Missing, unreadable or shallow required history is
unavailable; neither a recovery-ref name nor an unverified number proves
issuance. Do not create a parallel ID ledger or maintain branch-head and
recovery-commit inventories in governed packages. The owning Task records the
focused verification command, source observation and result, with the baseline
Git revision needed to identify the bytes inspected. Such evidence records an
observation and grants no current execution authority.

Contract adoption state has one machine ledger: the Stage 99 Registry's
`contract_adoptions` and each profile's `retention_mode`. A human view of that
state, such as the adoption table in the Stage 99 README or the stage retention
rule in section 5, is derived from the ledger and never edited as a second
source; `scripts/docs/derive-adoption-view.py` regenerates the README table and
`scripts/validation/docs_ledger.py` fails when a view drops, adds or changes a
ledger value it shows, when section 5 states a stage set the ledger does not,
or when an edition stands beside its contract name outside the generated table.
Values the views do not show, such as an adoption record's approver, digest or
approval reference, are left to the Registry contract check. Task status,
blockers and open follow-ups stay with the owning Spec Task and are not part of
this ledger.

###### 2. Stage boundaries

| Stage | Authority |
| --- | --- |
| 00 | Workspace policy shared by people and agents in `docs/00.workspace/` (layer W), and the agent surface in `.agents/`: agent governance, roles, providers, Skills, owner navigation, admitted reviewed facts without another owner, and delegation contracts (layers A and I) |
| 01 | Current stakeholder requirements and acceptance outcomes |
| 02 | Current architecture descriptions and decisions |
| 03 | Approved execution intent and evidence in a Spec Package |
| 05 | Current operational policies, runbooks, guides, incidents, and postmortems |
| 90 | Reviewed Audit, Research, and Data evidence with a current consumer |
| 98 | The Archive catalog and four non-current dispositions: superseded, retired, resolved, and Tombstone |
| 99 | Document profiles, schemas, forms, and Registry authority |

Every classification folder under a Stage is numbered `NN.name`; an entity
folder that already carries `####-slug` or `YYYY` keeps its name, and a
folder is created only when it holds a document. The numbered layout is:
Stage 00 `01.project`, `02.architecture`, `03.process`, `04.quality`,
`05.environment` and `06.maintenance`;
Stage 02 `01.descriptions` and `02.decisions`; each Spec Package
`01.tasks` and `02.contracts`; Stage 05 `01.guides`, `02.policies`,
`03.runbooks` and `04.incidents`; Stage 90 `01.research`, `02.audits` and
`03.data`; Stage 98 `01.superseded`, `02.retired`, `03.resolved` and
`04.tombstones`, numbering their nested stage paths the same way; Stage 99
`01.contracts` and `02.templates`, whose form folders take their Stage
number or `91.agent-governance`, `92.runtime`, `93.common` and
`94.evaluations`. A folder number classifies; it never issues, changes or
reserves a document ID. A record written before this layout keeps the path it
was written with, and `scripts/lib/policy_paths.py` maps each former path to
exactly one current path for readers.

A Stage 00 document, other than a README or router, is named `0001-<slug>.md`,
numbered within its folder, and its `artifact_id` uses the prefix that
`docs/99.templates/01.contracts/architecture-archive-contract.json` gives for
that folder, such as `WS-PRC-0001`.

The canonical Spec Package identity is `SPEC-####`: the Spec declares it in
`artifact_id`. A Plan has exactly one `parent_ids` entry naming that Spec; a
Task has exactly one naming its Plan. Resolve package identity through these
typed, path-bound relationships; current documents do not duplicate `spec_id`.
Under the authority-only contract, Spec and Plan status expresses authority
alone; Task owns actual execution. Draft and in-review permit authoring,
research and review within the current user-approved scope; their unapproved
meaning grants no implementation, operational or completion authority.
Approved permits scoped execution; cancelled and superseded withdraw it. Registry
profiles own the allowed states and edges. Both parents
must be approved before starting, resuming or completing execution. Re-review retains actual Task states and evidence while stopping
active execution and completion until both parents are approved again. Approval
does not refresh stale proof. Completed execution leaves the parents approved.
Relationship arrays retain cardinality, including one reciprocal successor.

All consumers obtain package execution from the shared read-only
`package_execution_view`. It reports parent authority, Task membership, execution state, completion and diagnostics. Task
facts remain observable when authority prevents execution. Blocked work blocks
the view; active work or started work with unfinished obligations remains
incomplete. Waiting work without a start does not imply execution; retained
actual start evidence distinguishes waiting after execution. Invalid or
unavailable inputs have no execution-state value, are not complete, and retain
diagnostics. A valid incomplete query is an observation, not a check failure.
For authority-only packages, no consumer writes the view back to Spec, Plan,
README, a cache or another progress store. A navigation index carries no
independent status/date/progress.

Historical Spec/Plan states are retained as recorded. `sync-status --task <task-path>` is a read-only preview of package execution, and `sync-status --write` is rejected. Checks never write, and structural checks never authenticate consent.

A recorded approval or past implementation instruction does not renew a scope
that current requirements have replaced. Its acceptance and observations remain
historical facts; only still-valid duties continue under a named current owner.
The owning Task records the disposition of a conflicting instruction and the
transfer or approved replacement of each valid unfinished duty. It does not
rewrite a former failure or acceptance, waive a required check, or execute an
obsolete plan because its old metadata still says approved.

A Task has one execution source: frontmatter for a single work unit, or the
registered Execution Items H4 under Execution Log > Work Performed for
multiple work units under the same
owner, scope and strongest change kind. The latter forbids a competing
frontmatter status. Item identity is local to its Task; issued identity cannot
be deleted, reused or changed into another mode. Registry owns the precise
shape and graph, and all consumers use the same effective-Task parser. Invalid
input is unavailable rather than guessed. A blocked item blocks its affected work and overall completion; independent
items may continue within current authority. Actual executable work is required
to resume the affected item. Items grant no
additional approval, role or writing scope. A Changes table is a factual
inventory and cannot create a second execution-state source.

Completion counts every required Task and item, the Spec criteria, actual
checks, the review each Task's Review risk requires and the handoff to durable owners. The Plan records
the Work Breakdown, the planned verification and the Promotion Map, and the
actual Promotion sits in one place, the Handoff > Promotion Receipt of the
integrating Task. When several Tasks supply evidence for one criterion, the
Acceptance Decision > Criterion Decisions table still has one
final decision owner. Criteria link by full Spec AC ID, and evidence from
another Task is cited as TaskID::EVD-ID. A mechanical reference match or a role
name is no authentication of approval.

A Task's Evidence owns the observation ID, the criterion and Plan unit, the
actual guarantee, command and input, the result and location, requiredness and
the observation it resolves. Every original cell and its order are preserved.
FAIL, ERROR, NOT_RUN and CANCELLED never become PASS, and adding a
Required=false row never exempts a required criterion. NOT_APPLICABLE needs an
actual applicability judgment and an owner. Only an actual later observation of
the same guarantee with the semantic review its Review risk requires resolves a past failure. A
resolution claim for a different criterion or Work Unit resolves nothing, and
such a claim stops blocking completion only when a separate reviewed
resolution of the same scope exists for that failure. A command string or
input change alone never decides equivalence automatically. A merge, a passing
hosted check, a tag or a release never accepts a criterion by itself; only the
Task's Criterion Decisions row does.
Recording an actual RED to GREEN in a new run does not require an unnecessary
intermediate commit, and rows already preserved are never rewritten. The final
document update verifies relations, form and state and does not rerun
unrelated checks against itself.

A retained evidence reference may change between a full 40-character Git commit
ID and its canonical GitHub Markdown commit link only when both identify the
same retained commit in complete, readable history of the repository identified
by this checkout's Git origin. The check,
command or review, result, remaining evidence text, and acceptance binding must
stay identical. This is reference equivalence, not arbitrary URL normalization;
query strings, fragments and different repositories do not qualify. It supplies
neither approval nor a substitute for proof integrity or actual observations.

A cancelled Task or item retains its reason, scoped approval and disposition of
every mandatory acceptance obligation: reassignment to a valid non-cancelled
Task or an actual approved scope change. Cancellation does not waive required
verification. Completed Tasks may coexist with unfinished Tasks; issued members
cannot disappear silently. A changed Spec acceptance contract, scope or relevant
input invalidates affected completion evidence. Under the authority-only
contract, changed criterion identity, meaning or Check mapping also invalidates
its bound proof. New work gets a new Task rather than reopening completed work.
A final rewrite of the current description does not keep the execution
authorization of the time as a repeated instruction. The original Task's
failures, approvals, acceptance and remaining duties stay as they are, and the
current meaning is handed to the owning Stage 00, 01, 02 or 05 owner. A changed
Scope is never accepted automatically on the strength of old completion
evidence.
The existing Contracts, AC meanings and IDs, Work Unit assignments, Check links
and the completed Task text stay unchanged. An actual change of duty is never
exempted through this path; it goes through a new Task or an approved scope
change. Criterion evidence is rechecked with the original strict reader, and a
nested rebase, shallow or missing history or a review of another candidate is
not allowed. Completing the review Task keeps the old evidence valid, but that
Task's own completion must meet every ordinary acceptance, verification,
review and Promotion rule. A parent re-review still blocks execution and
completion, and the checker writes no record or state.

Another Task of the same package may place one row in the H3
`Authority Rebase` table (Task, Proof, Rebased, Review), an H4 under
Execution Log > Work Performed.
That row moves a completed Task's first proof commit to a later reachable
commit at which that Task is still completed. Review must point at the PASS
owner-review Evidence of that Task. A rebase onto itself, a duplicate or a
nested rebase is not accepted. A Task, Spec or Plan change after the moved
commit is refused again, and an actual change of duty in a Criterion, Work
Unit or observation row is never exempted through this path.

A new run after a reviewed correction does not rewrite the original completion
record. The exact candidate of the correction receipt and both reviews keep
verifying at the same reachable historical commit. The current review owner's
ordinary completion and unchanged-input checks stay separate. Adding a new AC,
Work Unit or Task to the parent after that candidate compares both parents
under the existing prospective extension rule. The original Contracts, AC rows,
Work Unit rows, Global Constraints and the candidate marker must stay
unchanged, and the new Task needs an actual instruction and new ID
assignments. When the candidate is gone, the history is incomplete or an
existing meaning changed, the evidence is unavailable. This path allows no new
description correction, nested rebase, receipt reissue, acceptance of a new
duty from past completion evidence or PASS cache.

A completed package grants no permission to resume and no current policy
authority. Once its durable contracts are promoted to their current owners, it
leaves Stage 03 for Git history under the Spec, Plan and Task
`git-history-only` retention mode, with its native contracts; it does not move
to Stage 98.

That is ordinary package removal, not a promise to preserve every trial record
forever. A separately scoped final baseline transition may dispose of the
historical material the current user has expressly selected, after required work
and acceptance are complete and valid meaning and consumers have current owners.
For the current remediation, this is P17 under the approved Q-01 scope; it is not an action of
this reconciliation step. The existing hold, authority, acceptance, security and
recovery conditions still apply at their relevant boundary. Current product
knowledge, retained sources and public provenance are not blanket deletion
input. The transition's own Task is an execution record, not a permanent owner
whose continued presence can make the transition depend on retaining itself.

Common governance documents are not project stage documents; they define the
reusable control plane and use only the metadata required by their registered
governance profiles.

Method vocabularies refine an owning artifact; they do not create parallel
families. PRD, SRS, and Interface Requirement are views of one Requirement
Package. Architecture Descriptions apply arc42 proportionally and use C4 as a
diagram-selection checklist. ADRs own one architecturally significant decision.
Stage 03 applies the Spec Kit sequence conceptually while retaining separate
Task records. Guides declare a primary [Diátaxis](https://diataxis.fr/) reader intent; Stage 90
Reference remains a provenance-bearing evidence family, not that reader mode.
These reviewed source frameworks inform reader-role and decision separation.
Approval, execution and completion follow the locally adopted contract, not an
inference that an external framework or a document count has accepted the work.
Incidents and Postmortems apply factual, blameless SRE practices.

A decision is architecturally significant and needs its own ADR when it
changes a component boundary or interface ownership, the direction of a
dependency between components, a technology or external dependency at a
boundary, or an accepted quality trade-off, or when it adds an instruction
surface, document family or stage. A change that refines a view without
altering any of these amends the Architecture Description only.

An accepted decision is reachable authority. Current Stage 01 or Stage 02
authority names it, beyond its own body and the stage index that lists it. A
decision no current document reaches is indistinguishable from one that was never
adopted, whatever its own status declares, so an amendment and the decision that
authorized it are recorded in both places rather than in either one alone.

The repository uses `external-release-evidence` mode. The Release Runbook owns
the repeatable procedure. The owning Spec/Task, reviewed pull request, CI run,
changelog when applicable, Git tag, and hosted release evidence own a specific
release event.

###### 3. Spec Package removal

Completion and removal are separate actions. After explicit removal approval,
delete the completed package from Stage 03, which Git history keeps, and
repair the Stage 03 index and current links in the same change. Before that
approval, keep the completed package for review in Stage 03; do not
automatically remove or reopen it.

Completion requires that every durable contract the package implemented is
already stated by current Stage 00 governance, Requirement, Architecture, or Operations
authority, and that the Plan declares each statement and the document carrying
it. A package that promoted nothing declares that in one explicit statement, so
an unwritten declaration and an empty one stay distinguishable.

Promotion does not choose a stage; the kind of contract does. The receiving
stage is the one that already owns that kind of rule under section 2, so a reusable
agent-governance rule is stated in Stage 00, a stakeholder need in Stage 01, and
a structural decision in Stage 02, and a stable operating procedure in Stage 05.
A Registry-realized contract is stated by the
Stage 00, 01, or 02 rule that delegates it to Stage 99, never by a restatement
of the mechanic, which section 1 forbids. Stage 00 is an authority a package may
promote into; it does not thereby become an SDLC stage, and it carries none of
the stage metadata section 2 reserves for project documents.

Eligibility is a computed and reported fact rather than an authorization, and it
never derives from package age, package count, completion date, commit identity,
branch, or merge.

###### 4. Authoring and language

The initial document version is the Registry template seed. First stable
approval advances a new document to `1.0.0`; status and version are independent.
Use a patch for corrections and metadata alignment without a meaning change,
a minor version for compatible additions, and a major version for incompatible
responsibility or contract changes. Template revision history belongs to the
Registry contract and Git, not the copied document's version field.
[Versioning](0009-versioning.md) owns the increment rules of every versioned
object, including NO_CHANGE and the 0.y.z range; this section applies them to a
document's own revision.

`updated` states the date of the revision that the version records, so a
governed edit moves both, including a patch-level correction that changes no
meaning. A document whose date sits behind a change to its own body asserts
something false about itself. The date is an authored statement rather than a
value derived from history: Git remains the record of when bytes changed, a
date found running behind is corrected by the next edit to that document, and
no sweep recomputes dates that nothing asserted.

The `sync-status` command writes no document, so it is not an authoring exception. Authority-only packages have no persisted execution summary to synchronize; ordinary authority or body edits follow the version/date rule above.

Copy forms contain required metadata only. Add optional metadata only when an
actual value exists. Relationship values are arrays with profile-declared
cardinality; single-successor reciprocal supersession remains singular. Plan
and Task direct-parent arrays each contain one appropriately typed identity.
Cancellation is an object with reason, authorization_ref and
criteria_disposition; references preserve the actual approving source and do
not authenticate consent. Scalars are double-quoted strings, dates are ISO
dates, timestamps include a timezone, and booleans remain booleans.
Shared forms resolve their type and layer from the selected Registry profile;
instantiate only that profile's applicable sections and metadata before validation.

Markdown value tokens use uppercase snake case inside double braces. Common
values use TITLE, OWNER, UPDATED, ARTIFACT_ID and PARENT_ID consistently; the
same title in metadata and H1 uses the same TITLE token. Registry
template_defaults declares these bindings. Native name/description and other
provider-specific values retain their native tokens and never receive an
inapplicable governed Markdown envelope. The selected contract owns the sole promotion
receipt; Spec states acceptance and Tasks link verification evidence to it.

- The `prose_language` of the selected Registry profile sets the prose
  language. README routers, the Stage 05 operations documents and the Stage 90
  pack documents are Korean-first. Folder and root `AGENTS.md` routers, the
  other `.agents/` documents and this repository's current non-README Stage 01,
  02 and 03 writing are English-first and are checked as English through the
  Registry's `en-first` declarations. This rule is common to every repository
  that adopts these forms: current non-README Stage 01, 02 and 03
  documents are English-first, and READMEs and Stage 05 operations
  explanations are Korean-first. Each Registry profile's `prose_language`
  realizes it and may not contradict it. Owners and the actual readers of a
  project choose the language of Stage 90 audit, research and data record
  prose, which the Registry declares `owner-defined`; changing any other
  profile's language is a Stage 00 amendment under Approval Boundaries.
  Quotations, actual logs and completed records keep their original language.
  Translation must never change the shared meaning.
  In a vocabulary table, whose header has both `Term ID` and `Korean`, the
  `Korean` column holds the Korean form of a term, as the seven Repository
  Vocabulary columns require (decision Q09); it is a name, not prose, so an
  English-first document keeps it.
- A file that no Registry profile resolves keeps the language of its actual
  readers. `CONTRIBUTING.md` is Korean-first, like the README routers;
  `.github/SECURITY.md`, `.github/PULL_REQUEST_TEMPLATE.md` and the issue forms
  are bilingual, an English label with its Korean beside it; `DESIGN.md` and
  the root `CLAUDE.md` shim are English-first. A configuration file follows
  its native format, and a new comment in it matches the language of that
  file's existing comments. No prose check reads these files.
- The rule applies to explanations. Code, commands, paths, stable IDs, native
  keys, state names and machine-read headings and markers keep their original
  grammar. A native document follows its native format and actual readers and
  gets no shared Markdown envelope. A frozen Archive and completed records keep
  the language and contract of their time.
- Under `.agents/`, file-level responsibility distinguishes Antigravity
  provider-native files (native `hooks.json`, `.agents/rules/*.md`, and
  `.agents/agents/*.md`) from common governance assets
  (`.agents/governance/**`, `.agents/roles/**`, `.agents/skills/**`,
  `.agents/knowledge/**`, and `.agents/prompts/**`). Antigravity native files
  keep their native format and local native-asset binding without forcing the
  shared Markdown envelope; the presence of a provider file in the repository
  never proves live loading or hook enforcement, and root versus nested
  `AGENTS.md` loading differences belong to
  [Provider Support Matrix](../../../.agents/governance/provider-support.md).
- A form's explanations and author-prompt comments follow the language of the
  documents the form creates, and so does the comment label (`작성 안내` in
  Korean, `Author prompt` in English). Profiles that share a form choose
  compatible language policies. The prose checks for Korean-first and
  English-first documents stay, and semantic review confirms the fit of
  owner-defined prose. A historical input with no language declaration takes
  the fallback of its time, and the frozen original is not rewritten. A
  language policy is neither a lifecycle state nor a new approval gate.
- When explanations in two languages are needed, state the actual reader
  purpose and keep one owner of the meaning. Do not create duplicate editions
  of one policy or translate retained originals in bulk.
- An operations Guide owns the reader purpose and ordinary usage, a Policy its
  scope, controls and exceptions, and a Runbook its execution conditions,
  actions, expected signals, failure and recovery. A Guide's Reader Intent and a
  Policy's existing controls move into the matching items of the new role
  forms. The form, order and generic content boundary are verified as one
  contract by the Registry, the form and the reader. A heading, comment, empty
  list or placeholder alone does not count as substantive content. An item that
  does not apply explains why and names its actual owner. Service-specific
  commands, or a duty to always write all three role documents, are not fixed in
  the shared forms. A technical form check proves neither that a procedure is
  current nor that it ran, so record semantic review of the changed documents
  apart from actual observations.
- Use repository-relative links in tracked files. When a governed document is
  added, relocated, or retired, update the README that indexes its directory;
  a directory without a README is indexed by its parent's row for that
  directory.
- Current navigation README uses `common/readme`, constant `active`, and the
  README form its Registry profile binds. The root README uses the
  `root-readme` role of the common role core: the ordered Purpose, Getting
  Started, Repository Map and Support sections. A document stage or package
  README uses `stage-readme`: the ordered Responsibility, Current Contents and
  Usage sections. A repository surface README (`scripts/`, `tests/`, provider,
  evaluation, workspace and `.github` surfaces) owns no document stage and uses
  the local README-SURFACE-FORM-1 form: Surface Responsibility, Contents,
  Workflow and Related Documents, with Change and Retirement in place of
  Transition and Exit. A `services/*/README.md` uses the `service-readme`
  role: Service, Usage and Checks. The archive catalog keeps its own form:
  Overview, Scope, Access and Recovery and Related Documents. In a README
  bound to a form, each section carries its registered H3s in the registered
  order in the logical role payload. For a current common-envelope document,
  the physical H2/H3 come from the four/eight headings of WORKSPACE-DOCUMENT-CORE,
  in order. Only the Body and Rules section is required. Omit any other outer
  section that would repeat the front matter or link back to the same document;
  these role sections are nested under its Body and Rules payload and consumed
  through the shared logical view. No unregistered outer or role heading is
  added. Native Markdown outputs retain their own grammar. The Documents index
  stays under the logical role parent that the Registry's
  `readme.documents_parent` and `readme.documents_heading` name: Current
  Paths under Repository Map for the root README, Paths under Current
  Contents for a stage README, Current Items under Contents for a surface
  README, or Members under Scope for the archive catalog. Documents uses
  Path and Purpose; manual status, date and completion columns are
  excluded.
  Existing stable reference package anchors retain identity, publication
  lifecycle and their own registered form until a later phase binds them;
  the current archive catalog keeps its own form as its own active navigation
  role. Move README-owned rules to their actual policy
  owner before replacing them with navigation.
- In a common-envelope document or form, leave out an outer section that repeats
  a section of its own body; the typed relations under `관련 문서` stay.
- A folder README indexes the direct members of its directory and links a
  child directory as its folder or its existing README. No block anywhere in
  it, whether a table, a list, an HTML block, the reference definitions, or a
  code tree, names two entries, files or folders, inside one descendant
  directory, and a README link counts as its folder; a prose
  paragraph may cite files as evidence. `readiness.py doc-readiness` rejects
  such a block as `DOC_README_DESCENDANT_LISTING`, and a folder-shaped link
  label must match its target.
- A path the project marks `linguist-vendored` in its `.gitattributes` is
  third-party content kept as received. The descendant-listing, Korean-first,
  and README identifier checks skip a vendored README; the path-label and
  cross-link checks do not. A README a Registry target governs is never
  vendored, whatever its marking. The project owns and reviews the marking and
  never marks a document it authors.
- Outside `docs/`, numbered-stage directories and README links may explain
  folder purpose and provide navigation. Individual numbered-stage documents
  must not become current runtime authority through a reference. Apply this
  boundary to root, provider and GitHub surfaces, Skill resources, templates,
  and generated output, including Markdown, reference, HTML, wiki and YAML
  links, code fences and same-repository forge URLs. Normalize encoded targets,
  case, separators, anchors and slash-containing refs before checking. A fence
  is not an exemption; invalid fixtures must have a bounded test purpose.
  Review plain paths, identifiers and historical decisions semantically too:
  replacing a forbidden link with an ID does not remove its authority claim.
  Issue forms may collect optional coordination IDs and acceptance context,
  without treating them as policy. Internal document traceability and reading
  the current Spec to perform approved work remain valid.
- Machine access is a separate consumer relationship, not a Markdown citation
  exception. Admission names the target or validated selector, actual consumer,
  necessity and validity boundary; a claimed consumer alone supplies no proof.
  The existing admitted relationships are:
  - `docs/99.templates/registry.json` to Registry loading, document validation
    and governed authoring, including bootstrap: shape, identity and lifecycle
    resolution.
  - `docs/99.templates/01.contracts/document-frontmatter.schema.json` to
    `scripts/lib/document_content.py`'s `_version_pattern()`: the version
    grammar only, with no admission for sibling schemas.
  - Registry-selected `profile.template` values to form validation and
    authoring, and `human_contract` / `family_contracts` values to Registry
    integrity checks and diagnostic routes: only the selected current fields.
  - The validated `$schema` in `.agents/roles/role-projections.json` and
    each native `.claude/role-projections.json` / `.codex/role-projections.json`,
    plus the native `templates.role` and `templates.skill` fields, to
    `scripts/harness/render-provider-projections.py`: only the corresponding
    closed schemas and selected provider role/Skill forms. Native source paths
    are fixed by the renderer; no sibling schema or arbitrary template is admitted.
  - `docs/99.templates/01.contracts/common-document-contract.json` and its
    exact local `common-document-bindings.json` to the shared common-document
    reader, TemplateDefinition projector and bound validators/producers: only
    the adopted outer and its section rules, metadata, kind and payload mapping. The local binding
    enumerates actual profiles/targets and is not an arbitrary Stage 99 file
    selector. Native output extraction grants no new setting or permission.
  - Tracked contract JSON files actually selected by
    `scripts/docs/build-docs.sh` for documentation publication: publication
    inputs only, not runtime instruction authority or citation permission.
  Other relationships require review at this owner before use. No Stage 99
  wildcard, matching extension, sibling file or arbitrary Markdown reference
  inherits admission. Removing a consumer invalidates its admission; the
  owning Task records the concrete inventory and verification.
- A current document may link to the Archive index for discovery. A link to a
  former Stage 98 body can record a Git-history reference under upstream ADR-0014.
  Preserve published historical citations, including links to a document that
  has left the tree. For current Requirements, Architecture and Specs,
  readiness rejects an archived body as an explicit normative target.
  This applies in `Normative` and `Normative Links` sections and in the
  requirement and architecture authority cells of a Spec.
- A link has one of four roles, and the Registry's `link_classes` name each
  role's attributes. A normative link cites the canonical owner's ID, the
  applied edition (the current one unless the citing row states another) and
  the applied scope, and must resolve; Related Documents and traceability
  entries are normative. An evidence link is a Task Evidence Location naming the
  candidate revision, input, result and location of a check. A historical link
  is the Git-history reference above, as `commit:path` with byte-for-byte
  recovery: it is not authority. A navigation link is a README Documents row or
  index entry and asserts only that its target, and its anchor when it names
  one, exists.
- No profile registers a separate Release document role under any name. Release
  facts belong to Task evidence, the operations procedures, Git tags, GitHub
  Releases and the CHANGELOG release history, and the Registry check rejects a
  profile that re-registers the role.
  `cross-links` resolves in-tree links outside Stage 98. Among frontmatter
  relation keys, only the supersession pair is written on both sides, and the
  lifecycle check keeps it consistent.

###### 5. Current-only retention and Archive boundary

The active stages carry current authority, not narrative history. A governed
document that is no longer current leaves its stage. A `move-frozen-body`
profile (Stages 01, 02 and 05) moves it to the Stage 98 disposition that
matches what happened when its owning Task records that the body is needed as
audit or security evidence, and otherwise removes it from the tree under the
recovery proof below, as [Template Document Lifecycle](0008-template-document-lifecycle.md)
R14 admits; a `git-history-only` profile (Stages 03 and 90) removes
it from the tree; a `retain-in-place` profile (Stages 00) and Stage 99
documents are edited in place. Disposition requires its own
authorization and is atomic with inbound-link reconciliation and any required
replacement or current-owner record.

The `move-frozen-body` mode of Stages 01, 02 and 05 is a conditional extension
of the common end state, in which a non-current body leaves through Git
history. It is recorded as an exception on the role core adoption
record with its condition, owner, verification, review and removal criteria,
and lapses when that exception is removed.

Stage 03 holds open changes. A completed package stays only while a named live
consumer, an unresolved hold, or a removal still awaiting its authorization
keeps it. A live consumer is a current document or check that links or reads
the package, or an open handoff that a later change will take up. The live Task
that reviews Stage 03 retention records each kept package's reason; the Stage 03
index carries no status. When only the authorization remains, that review asks
for it, and the package leaves only under its own removal authorization
(section 3).

Before moving or removing a candidate, its owning Task records the exact
path and source revision, current and historical consumers, retention value,
and any legal, audit, recovery or owner hold. An unresolved hold or consumer
blocks that candidate. A disposition relying on Git history also requires a
committed source blob reachable from the retained delivery branch and a
temporary restore whose bytes equal the candidate's preserved original. The
retained delivery branch is the Git Workflow branch that carries the document,
observed as its fetched remote-tracking ref: `origin/main`.
The source commit must be an ancestor of that ref; an unpushed local branch
does not qualify. An object found only through
a reflog, a dangling object, or a commit on a feature or temporary branch that
a squash merge or branch cleanup leaves behind is not retained. A presumed
remote copy, missing object, shallow history that does not contain the source,
or uncommitted-only source is not recovery evidence. Where the source is a Git
LFS pointer or a submodule gitlink, the restore compares the payload or the
referenced commit's content, not the pointer. Keep the original until this
comparison succeeds.

The order is fixed, and a failed step stops the candidate there:

1. Acceptance: every criterion of the package is accepted, or validly cancelled
   with its reassignment, as the Complete event of [SDLC](0006-sdlc.md#transition-events)
   requires. In this section the owning Task is the live Task that records the
   disposition, which may be the removing Task.
2. Promotion check: each durable meaning the Plan maps is receipted in its
   current owner.
3. Hold and authorization: the accountable owner answers the hold question
   above, and the removal has its own authorization (section 3). The receipt
   names who was asked and when ("owner X asked on DATE: no hold"); "none
   recorded" states only that nothing was found and does not answer it.
4. Recovery proof: the `commit:path` source is reachable from the retained
   delivery branch and its temporary restore equals the candidate byte for
   byte, as above.
5. Removal impact check: the cross-link, readiness and affected checks run on
   the candidate with the removal staged.
6. Removal: one change that removes the candidate and, atomically with it,
   rewires its consumers and reconciles its inbound links.
7. Regression and security checks on the result.

The receipt names the executing owner, current approving instruction and its
exact scope, hold assessment, source `commit:path`, restore comparison,
consumer and link disposition, and executable rollback route. Automated
observations can establish object reachability and byte equality, but cannot
authenticate consent or waive a hold. These are disposition-time preconditions
in the existing Task, not a new retention ledger or recurring Stage 98 scan.
When the candidate includes the Task that completed it, that Task fixes its
acceptance decision, promotion and lifecycle authorization before the final
source commit. The removal authorization is recorded in a Task before the
removal: that Task before its final source commit, or the live Task executing
the removal. Only the post-commit receipt may instead rest in the current
owner's existing removal record. A removed body is never edited to carry its
own final hash.

Stages 01, 02 and 03 therefore hold no document in a `superseded`,
`deprecated`, `retired`, `rejected` or `cancelled` status; a cancelled Task may
remain only inside a live package. The lifecycle check reports
`LIFECYCLE_NONCURRENT_STATUS` for any other. Current documents use the current
Registry form; no older form is kept for a current document.

| Disposition | Required meaning |
| --- | --- |
| `01.superseded/` | The document that replaced it |
| `02.retired/` | Why it was withdrawn |
| `03.resolved/` | Closure evidence and current corrective-work owner |
| `04.tombstones/` | Metadata-only external route: retired route, successor or absence, reason |

A standing README, folder `AGENTS.md` router or folder `CLAUDE.md` shim is
`retain-in-place`: it is edited in place to describe its directory's current
contents and leaves only with that directory. A Stage 90 pack README belongs to
its pack and leaves with it under `git-history-only`.

Every profile declares one `retention_mode`: `move-frozen-body`,
`sealed-record`, `git-history-only`, or `retain-in-place`. Under upstream ADR-0014,
Stage 98 keeps its catalog README and the disposition directories a later move
creates. Git history is the only recovery record for a former Stage 98 body:
its original path, the commit that moved it and its bytes. No Stage 98 record
carries an envelope, Retention Assessment, Archive Authorization, capture
erratum, Migration record, redirect, path ledger or compatibility copy, and
validation inspects neither Stage 98 bodies nor catalog rows. A frozen Stage 98 body keeps the form it had when it froze: it is read and
reviewed as a historical document and never checked against a current form
or contract, so a later form change neither edits nor fails it. A Stage 98 body
is never edited in place; a correction uses a current successor. A disposition
directory is created by the change that first uses it, so an absent directory
means no record currently holds that disposition. Secret-bearing history
follows security policy before retention policy.

A retained body is historical evidence, never current Requirement,
Architecture, Spec, or Operations authority. Historical approval is not re-evaluated by current validation; the Task and Registry at its approval revision remain in Git history. Missing history or approval provenance is unavailable,
never approval. A superseded predecessor may leave the tree, so lifecycle
validation checks each `superseded_by` link and its successor's reciprocal
`supersedes` entry, and checks a single `supersedes` entry only while its
predecessor is in an active stage. Both sides of the pair are written in the
same change.

A canonical role name is no exclusive executor ID, so the number of Tasks is
not limited by role name. Independent parallel work names write scopes that do
not overlap the actual assignees under Role Activation and is reviewed
separately. The checks for a non-empty Task owner, duplicate paths, authority,
state and history stay, and the registered WIP controls of other documents do
not change.

###### 6. Conditional lifecycle evidence

Registry profiles declare fields only when their lifecycle needs the meaning.
A resolved Incident records an actual timezone-qualified resolution timestamp and
observed closure evidence. Until an operations policy sets the criteria, SRE Ops
determines whether a Postmortem is needed from incident risk, the importance of
the recovery, the chance of recurrence and actual follow-up consumers; record
the decision, rationale and owner in the Incident's Resolution > Remaining
Work. A resolved Incident
may stand without a Postmortem. An existing Postmortem retains its package
identity and requires a resolved Incident before publication. Published
Postmortems retain substantive analysis and corrective actions with accountable
owner, observable review/resume trigger, current tracking owner and verification.
A published Postmortem becomes `superseded` only when the owner, with the
operations decision owner, names a published Postmortem in another Incident
bundle that re-analyzes the same causal scope and carries every open
corrective action; both record the reciprocal `superseded_by` and `supersedes`.
`superseded` keeps the analysis and action body and the resolution grounds of
the linked Incident. The machine check confirms that the immediate successor is
`published` or `superseded` after publication, and preserves the later
replacement chain and the frozen bundle. SRE Ops judges the actual handoff of
open actions from review grounds that compare the cause scope, the current
tracking owner of each action and the verification condition. A passing
relation or state check alone never declares the handoff complete.
Otherwise it stays `published`; a predecessor already under `03.resolved/` is
replaced by a current successor, never by editing the retained body.
A voluntarily chosen date is an action detail, not a work-permission deadline. Resolving an incident, publishing its analysis,
completing corrective work, and approving disposition are separate events.
Optional fields with no value are omitted; placeholders, empty values, impossible
dates, and fake transitions do not supply evidence. Native and frozen documents keep their applicable form.

New documents may pass through review, approval and execution before their first
Git commit. For only the profiles and destinations explicitly registered for
this case, an owning Task records the target identity, valid lifecycle path,
actual prospective approving instruction, applicable authority and observed
evidence. The document references that record through the Registry's conditional
authorization field. A new accepted ADR additionally has an adoption reference
from current authority; a new completed package meets all ordinary completion
checks. This records authoring transitions, not invented intermediate commits or
permission to skip states. A bare terminal status, version, actor name or empty
evidence does not qualify. The provider/human boundary authenticates approval;
local checks verify its declared scope and structure. No actual unit action
inherits authorization from this authoring mechanism.

Lifecycle migrations are owned by the Registry. A later schema change adds a document-contract generation only through a decision that states how current documents move to it (upstream ADR-0022, which superseded upstream ADR-0016, and upstream ADR-0023, which made generation 9 current and kept completed generation-8 packages frozen). Removed readers, adoption markers and migration records remain in Git history.

###### 7. Runtime output and context

Spec execution approvals, blockers, methodology decisions, progress and
verification evidence belong in the owning Task. The Spec owns intent and the
integration Task owns the Promotion receipt. Applicable Stage 05 records retain their own
operational evidence. Stage 00 must not carry work-in-progress state. Reviewed reusable facts are separate from
execution state: Memory and Context admits one current common-knowledge record
only when no existing implementation or policy owner holds that fact. Its
source evidence may live in Stage 90; this does not duplicate the current fact,
copy policy or import provider memory. Correction, expiry, source change and
erasure invalidate dependent summaries before they can be used again.

`.workspace/**`, `/.workspace/**`, `.agent-work/**`, and provider-native memory are transient and
non-authoritative. The exceptions are the README indexes registered as
targets of the `governance:readme-workspace` profile: the root index and the
indexes of `diagnostics/`, `diagnostics/ci/`, `diagnostics/validation/`,
`repo-support/`, `repo-support/analysis/` and `repo-support/previews/`. A
document stating that a tree is transient is not itself transient content, so
each is tracked, governed by that profile, and carries no output. Everything
beside them is ignored, and the repository enforces
that rather than only asserting it. `.agent-work/**` carries its own ignore
entry, so its transience is enforced the same way and does not rest on the
agent that writes there. Generated previews, diagnostics,
dispatch packets, and audit output may support review but cannot become final
policy or replace source inspection. Never place credentials, private keys,
auth stores, shell history, unredacted logs, or unapproved personal data there.

User-supplied input packages may remain as ignored data under the transient
root while their current authorized consumers need them. The transient-root
README owns their bounded manifest/regular-README structural classification;
the workspace path checker retains all existing content and filesystem safety
inspection. A package marker is neither executable trust nor policy adoption,
approval or an authoritative document profile. Compare its contents with the
actual current user instruction and owning contracts; do not delete required
active inputs merely to satisfy an output-only topology assumption.

Context precedence is:

```text
owning current authority > reviewed Stage 90 evidence > reviewed project fact > task-local context > transient runtime context
```

A lower tier that conflicts with a higher tier must be corrected, superseded,
or explicitly dispositioned before it is used.

###### 8. Approvals and change behavior

Read-only discovery does not authorize mutation. Creation, destructive
normalization, status promotion, and retirement require the approval declared
by `approval-boundaries.md`, the applicable Scope Gate, Authorization Gate, or
Integration Gate, and the owning Spec scope. Approval is prospective and
cannot retroactively legitimize an earlier protected action.

Do not create ad hoc final-output buckets, compatibility routes, or parallel
document families. If a new path class is genuinely needed, amend the Registry,
form, validator, and owning policy in the same approved Spec.

###### Native Skill Envelope

Only the Registry-selected common Skill profile serializes governed metadata
inside the Agent Skills string-map `metadata` namespace. Native `name` and
`description` support discovery; governed title, version, type, status, owner and
updated retain their meanings under unprefixed `metadata` keys. Current Skills
use one shape, not duplicate `governance.*` aliases. Registry and schema own the
closed metadata, relationship and cancellation object shapes; this is not a
general nested-YAML interface. Native permissions and model fields remain owned
by the provider schema, and metadata cannot authenticate approval.

##### Exceptions

A registered profile may define a narrower language, lifecycle, or evidence
rule for its artifact family. Stage 98 Tombstones remain exceptional and are
reviewed against their Registry profile, which validation does not run on
Stage 98; they do not create general Archive, redirect,
or active-stage link behavior.

###### Approval and Review

This policy records no separate approver for a narrower profile rule. A Stage
98 Tombstone is reviewed against its Registry profile, as the conditions above
state.

#### Enforcement

##### Mechanisms

###### Verification

Run `python3 scripts/validation/documents.py contracts --mode all`,
`python3 scripts/validation/documents.py cross-links`, and
`python3 scripts/validation/readiness.py doc-readiness`. Confirm each governed
path resolves once, active links target current authority, the Archive index,
or a former Stage 98 body as a Git-history reference, and no redirect,
compatibility copy, or unregistered output
surface remains. Also confirm that no replaced or withdrawn document remains
current authority, that Stage 03 holds only packages with unfinished work or
completed ones whose retention reason a Task records, and that every retained document follows its profile.

`python3 scripts/validation/transitions.py` checks lifecycle movement for every
governed path the working tree changes against `HEAD`. A changed status moves
only along an edge its profile declares, and a new document starts at a status
no declared edge reaches. A relocated document keeps the lifecycle of its
previous path, found through Git's rename source or the single deleted path
declaring the same `artifact_id`, and is compared under the same rule. A path
that cannot be paired with exactly one previous path, or resolved to one
profile, is reported rather than passed. A native-format path declares no
status, so an edit to it is not a lifecycle movement.

##### Limits

Whether a citation names the current owner remains a review judgement.
The rules above restate these limits where they apply:

- `scripts/validation/docs_ledger.py` leaves values the adoption views do not
  show to the Registry contract check (section 1).
- Structural checks never authenticate consent (section 2).
- No prose check reads a file that no Registry profile resolves (section 4).
- A technical form check proves neither that a procedure is current nor that
  it ran (section 4).
- Validation inspects neither Stage 98 bodies nor catalog rows (section 5).
- Automated observations can establish object reachability and byte equality,
  but cannot authenticate consent or waive a hold (section 5).
- A passing relation or state check alone never declares a Postmortem's
  handoff of open actions complete (section 6).
- Local checks verify the declared scope and structure of an authoring
  record; the provider/human boundary authenticates approval (section 6).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records.
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) requires approval before a Stage 00
policy changes authority, lifecycle, form, runtime route, permission, hook, or
model selection. This policy records no separate reviewer.

##### Review Triggers

The front matter `version` and `updated` fields identify this
policy's current revision. An amendment updates its affected consumers under the same scope, as
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) requires.

###### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [SDLC](0006-sdlc.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [Template Document Lifecycle](0008-template-document-lifecycle.md)
- Project Architecture (`docs/02.architecture/README.md`)
- [Memory and Context](../../../.agents/governance/memory-and-context.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
