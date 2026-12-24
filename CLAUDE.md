# CLAUDE.md

> Thin Claude runtime shim.

## Runtime Route

@AGENTS.md
@.agents/governance/bootstrap.md
@docs/00.workspace/04.quality/0001-approval-boundaries.md

Read [bootstrap](.agents/governance/bootstrap.md) and
[approval boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md), select a
[canonical role](.agents/roles/README.md), and read an applicable
[common Skill](.agents/skills/README.md). Resolve forms through the
Stage 99 Registry (`docs/99.templates/registry.json`).
Use the [Claude native surface](.claude/README.md) for provider differences.

The Stage 00 policy plane, `docs/00.workspace/` with `.agents/`,
remains the common policy authority. Claude settings and hooks are
provider-local. Follow [postflight](docs/00.workspace/04.quality/0004-postflight.md) for
final-input verification and handoff evidence.

### Claude Notes

- The pre-commit hook can take over 10 minutes on Windows: run `git commit` in the background and edit no file until it ends.
- Do not add a `PowerShell(...)` permission rule: it turns that tool on, and the Bash deny rules do not cover it.
- WSL sessions share one reservation pool (`/tmp/project-template-env-<uid>/admission`): never remove a reservation without the user's approval.
- Do not cite a work-branch commit in the evidence of a PR that will be squashed: the commit is not on `main` afterwards, and the evidence of a completed Task cannot be corrected.
