---
title: "Execute policy conflict resolution and derived test repair"
version: "1.0.5"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0068-TSK-0001"
parent_ids: ["SPEC-0068-PLAN-0001"]
initial_authorization: "SPEC-0068-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute policy conflict resolution and derived test repair

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU4 of [SPEC-0068-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `fix/policy-conflicts-and-derived-tests` from `main` (`051baf4`).

###### Ownership

The user chose, on 2026-12-22: archive only bodies needed as evidence; move the scripts to the contract location `.workspace-memory/`; remove R34 with its code; and keep direct tag creation and release publication outside the standing delegation. The same day the user instructed the update of agent settings, hooks, Skills, roles, governance, prompts, knowledge and READMEs, with the newest released Codex models and the newest subscription models for Claude and Antigravity.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The four decisions and the instruction to handle the failing tests | [SPEC-0068-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0068 | draft -> approved | User decisions of 2026-12-22 on the four policy conflicts and the instruction to handle the failing tests | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0068-policy-conflicts-and-derived-tests/01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md |
| SPEC-0068-PLAN-0001 | draft -> approved | User decisions of 2026-12-22 on the four policy conflicts and the instruction to handle the failing tests | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0068-policy-conflicts-and-derived-tests/01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md |
| SPEC-0068-TSK-0001 | draft -> ready -> in-progress | User decisions of 2026-12-22 on the four policy conflicts and the instruction to handle the failing tests | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0068-policy-conflicts-and-derived-tests/01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md |

#### Execution Log

##### Work Performed

1. **WU1:** Aligned the archive rule in the Documentation Protocol, Template Document Lifecycle, Stage 02 and Stage 98; removed R34, `release_projection.py`, its caller and its test; excluded direct tag creation and release publication from the standing delegation.
2. **WU2:** Capture now writes to `.workspace-memory/` and reports a leftover `.workspace-capture/`; the analysis and memory scripts use the same directory; the memory quota skips the sibling store files by name.
3. **WU3:** `task_resolution.py` compared a Windows path with the forward-slash path that Git prints, so Task history always read as unavailable on Windows; it now compares POSIX forms. Tests no longer reopen an open temporary file, delete a read-only object or remove a directory that a cached Git process still uses. Tests with old file names or keys follow the current ones, and tests bound to template-only documents are skipped by `derived_workspace.py`. A run of 2026-12-23 still printed one Windows cleanup error of a cached Git process at exit; it does not change a result.
4. **WU4:** Configured the Claude and Codex role models and regenerated the agents; mapped Antigravity classes to concrete models. The Git delivery guard crashed on Windows because it used `SIGALRM`, so it blocked nothing there; a bounded thread now carries the deadline. The SessionStart report compared two spellings of one Windows path and always failed; it now resolves both. Direct tag and release commands moved from `allow` to `ask`. Corrected the Skill discovery and hook registries, the repository name in 33 agent documents, and outdated README statements.

##### Blockers and Decisions

- The remote branch `docs/router-folder-names` was already gone when the approved deletion ran. Its local copy, at `654968d`, was deleted after its content was found equal to `main`. PR #37 still serves that commit.
- Generation-9 package fixtures copy template package SPEC-0097, which this repository does not hold, so those tests are skipped rather than rebuilt.
- When this change was made, about 28 contract modules outside this scope also failed on unmodified `main` on Linux; SPEC-0069 repaired them. They are reported to the user; WU4 repairs only those that check the agent surface.
- Model sources read on 2026-12-22: [Codex models](https://learn.chatgpt.com/docs/models), [Claude Code model configuration](https://code.claude.com/docs/en/model-config) and [Antigravity models](https://antigravity.google/docs/models/). `agy models` listed the Antigravity identifiers for this account on the same day. Account access for Claude and Codex, and a live invocation of any configured model, are unobserved. The user rejected tier words such as `pro` as model names, so Provider Support maps each class to a concrete Antigravity model; the personal Antigravity settings are unchanged. The user confirmed a Claude plan of Max or above and chose the top tier of each provider for the reasoning class: Claude Fable and Gemini Carbon, beside GPT-6.3 Astra. After the user reported a wrong Codex mapping, the bounded class moved from GPT-6 Luna to GPT-6.1 Terra, which OpenAI recommends for writing, and superseded and retired models joined the excluded list. On this machine the Codex CLI 0.179.0 offered only the Luna models, so the other Codex agents may not start on this account.
- **RED exemption, approved by the user on 2026-12-23.** Reason: the failures before the change were seen but not recorded as evidence rows. Owner: Governance Architect. Alternate evidence: EVD-0014 shows the failure on the commit before the change, EVD-0015 shows the pass on `main`, and EVD-0016 reviews both. The runs were made on 2026-12-23, after the change, in one clone and with the same command. The compared revisions also contain the later pull requests up to #49. The rows cover WU3; for WU2 and WU4 the exemption has no alternate failure run, only the passing rows and the reviews.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | Capture, analysis and memory-store contract modules | WSL Ubuntu, Python 3.12 | `xargs -P 3 -I{} python3 -m unittest {}` | 0 | PASS | All 10 modules passed; the module names were the input | true | none |
| EVD-0002 | AC-0003 | WU3 | automated | The 30 modules that failed before the change | Windows, Python 3.13 | `xargs -P 5 -I{} python -m unittest {}` | 0 | PASS | All 30 modules passed, with skips for absent template documents; 29 in one run and `test_artifact_identity_scope` in a separate run, because a shell path setting had broken it | true | none |
| EVD-0003 | AC-0004 | WU4 | automated | Seven agent-surface modules: projections, runtime contracts, provider boundary, role ownership, authoring surface, Skill discovery, Git delivery guard | WSL Ubuntu, Python 3.12 | `xargs -P 4 -I{} python3 -m unittest {}` | 0 | PASS | All 145 tests passed; the module names were the input | true | none |
| EVD-0004 | AC-0004 | WU4 | automated | Generated Claude and Codex agents | Windows, Python 3.13 | `python scripts/harness/render-provider-projections.py --check` | 0 | PASS | Projections match their sources | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | Lifecycle transitions of this change, without the removed release exception | Windows, Python 3.12 | `python scripts/validation/transitions.py` | 0 | PASS | No transition finding; the other 25 checks that the changed profile selects also passed, each run separately | true | none |
| EVD-0006 | AC-0002 | WU2 | review | PR #38 (`0c0ed11`) and the current files | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported | true | none |
| EVD-0007 | AC-0004 | WU4 | review | PR #38 (`0c0ed11`) and the current files | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported. The reviewer saw no recorded live denial on Windows | true | none |
| EVD-0008 | AC-0001 | WU1 | review | The corrected texts of SPEC-0071 (`8ab7076`) | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported: the texts that kept the former rules now agree with them | true | none |
| EVD-0009 | AC-0003 | WU3 | automated | 229 contract modules on `main` `fc05c15`, the 30 modules among them | WSL Ubuntu, Python 3.12, a time limit of 1500 seconds for each module | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 0 | PASS | All 229 modules passed, so all 30 passed. `test_parallel_dispatch` and `test_parallel_codex_standin` are not among the 30 and did not run, because two leftover reservations hold the shared pool | true | none |
| EVD-0010 | AC-0003 | WU3 | automated | The 30 modules on the current tree, before two of them changed again | Windows, Python 3.12 | `xargs -P 6 -I{} python -m unittest -v {}` | 0 | PASS | All 30 modules passed, and each skip names what is absent | true | none |
| EVD-0011 | AC-0003 | WU3 | automated | The two modules whose skips the review narrowed | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_decision_reachability tests.template_contract.documents.test_requirement_downstream` | 0 | PASS | 26 tests ran. A skip now covers only the part that needs the absent document | true | none |
| EVD-0012 | AC-0003 | WU3 | automated | The two modules whose skips the review narrowed | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.documents.test_decision_reachability tests.template_contract.documents.test_requirement_downstream` | 0 | PASS | 26 tests ran. A skip now covers only the part that needs the absent document | true | none |
| EVD-0013 | AC-0003 | WU3 | review | The test changes of PR #38 and the current 30 modules | Independent code reviewer, read-only | review | n/a | PASS | Approve. No assertion was removed. The reviewer found two skips that were too wide and one without a name, and all three are corrected | true | none |
| EVD-0014 | AC-0003 | WU3 | automated | RED, observed after the change: the 30 modules on `051baf4`, the commit before PR #38 | Windows, Python 3.12 | `xargs -a modules.txt -P 8 -I{} python -m unittest {}` | 123 | FAIL | All 30 modules failed | true | none |
| EVD-0015 | AC-0003 | WU3 | automated | The 30 modules in the same clone on `main` `1deb6f3` | Windows, Python 3.12 | `xargs -a modules.txt -P 8 -I{} python -m unittest {}` | 0 | PASS | All 30 modules exited 0. 66 of 378 tests were skipped for absent template documents or history, and two modules ran only skips | true | EVD-0014 |
| EVD-0016 | AC-0003 | WU3 | review | The exemption, EVD-0014, EVD-0015 and their raw output | Independent code reviewer, read-only | review | n/a | PASS | Approve. The output supports both rows. The reviewer asked for the skip counts and the limits that the exemption now states | true | none |

##### Resolution Links

EVD-0015 resolves EVD-0014. The independent review in EVD-0016 covers both. No other failure is recorded. The earlier review found the former store path in `scripts/README.md`, and the unconditional archive move in the index row R55 of the Documentation Protocol and in the incident index. It also found that no row shows the contract modules on Linux at this revision; EVD-0009 adds that run.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0005; EVD-0008 | SPEC-0071 corrected the texts that kept the former rules, and the review confirmed them | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0001; EVD-0006 | The ten capture, analysis and memory modules passed on Linux | Repository owner | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0002; EVD-0009; EVD-0010; EVD-0011; EVD-0012; EVD-0013; EVD-0015; EVD-0016 | The 30 modules pass on both systems, and the review confirmed the skips | Repository owner | Governance Architect | none |
| AC-0004 | accept | accepted | EVD-0003; EVD-0004; EVD-0007 | The agent-surface modules passed, and the generated agents matched their sources. SPEC-0070 later changed the model mapping | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. The PR checks passed, and PR #38 merged as `0c0ed11fb73e75e02e068d36acb16eed2f1d160b`. On 2026-12-22 the user instructed the review and approval of this package. AC-0003 is accepted under that instruction after the review of 2026-12-23. On 2026-12-23 the user approved the RED exemption that Blockers and Decisions records.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Archive only evidence bodies | `docs/00.workspace/03.process/0002-documentation-protocol.md` | Archive rules | `0c0ed11fb73e75e02e068d36acb16eed2f1d160b` | yes | PASS | Repository owner | none |
| PROM-0002 | No release transition exception | `docs/00.workspace/03.process/0003-git-workflow.md` | Requirements | `0c0ed11fb73e75e02e068d36acb16eed2f1d160b` | yes | PASS | Repository owner | none |
| PROM-0003 | One directory for the three stores | `.agents/governance/memory-and-context.md` | Store location | `0c0ed11fb73e75e02e068d36acb16eed2f1d160b` | yes | PASS | Repository owner | none |
| PROM-0004 | Configured provider models and hook limits | `.agents/governance/provider-support.md` | Provider mapping and gaps | `0c0ed11fb73e75e02e068d36acb16eed2f1d160b` | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Policy conflicts and derived tests plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
