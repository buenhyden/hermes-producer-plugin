#!/usr/bin/env bash
# SOURCE_TREES: tests scripts/lib
# Source-only bootstrap-documents responsibilities for bootstrap-project.sh.

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "Error: bootstrap-documents is source-only; run scripts/setup/bootstrap-project.sh." >&2
  exit 2
fi

replace_project_name() {
  local target_file="$1"
  bootstrap_assert_no_symlink_components "$target_file"
  if ! grep -qF "Project-Template" "$target_file"; then
    return 0
  fi
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] $target_file: Project-Template -> $PROJECT_NAME"
  else
    echo "  Processing $target_file"
    replace_file_literal "$target_file" "Project-Template" "$PROJECT_NAME"
  fi
}

initialize_design_file() {
  local design_file="$REPO_ROOT/DESIGN.md"
  bootstrap_assert_no_symlink_components "$design_file"
  if [[ ! -f "$design_file" ]]; then
    return 0
  fi

  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] DESIGN.md: initialize frontmatter version/name/description"
    return 0
  fi

  replace_exact_line "$design_file" "version: <string>" "version: \"1.0.0\""
  replace_exact_line "$design_file" "name: <string>" "name: $(yaml_string_literal "$PROJECT_NAME")"
  replace_exact_line "$design_file" "description: <string>" "description: $(yaml_string_literal "$DESCRIPTION")"
}
codeowner_value() {
  local value="$1"
  if [[ "$value" == @* ]]; then
    printf '%s' "$value"
  else
    printf '%s/%s' "${CODEOWNERS_PREFIX%/}" "$value"
  fi
}

replace_github_metadata() {
  local owner_repo=""
  local maintainers=""
  local architects=""
  local planners=""
  local devops=""
  local security=""

  if [[ -z "$GITHUB_OWNER" && -z "$SECURITY_EMAIL" && -z "$CODEOWNERS_PREFIX" ]]; then
    echo "GitHub metadata placeholders retained by explicit --allow-template-github-placeholders."
    return 0
  fi

  echo "Replacing GitHub metadata placeholders..."
  if [[ -n "$GITHUB_OWNER" ]]; then
    owner_repo="$GITHUB_OWNER/$GITHUB_REPO"
  fi
  if [[ -n "$CODEOWNERS_PREFIX" ]]; then
    maintainers=$(codeowner_value "$MAINTAINERS_TEAM")
    architects=$(codeowner_value "$ARCHITECTS_TEAM")
    planners=$(codeowner_value "$PLANNERS_TEAM")
    devops=$(codeowner_value "$DEVOPS_TEAM")
    security=$(codeowner_value "$SECURITY_TEAM")
  fi

  while IFS= read -r -d '' f; do
    if [[ -n "$owner_repo" ]]; then
      replace_literal "$f" "OWNER/REPO" "$owner_repo"
      replace_literal "$f" "<owner>/<repo>" "$owner_repo"
      replace_literal "$f" "<org>/<repo>" "$owner_repo"
    fi
    if [[ -n "$SECURITY_EMAIL" ]]; then
      replace_literal "$f" "security@example.com" "$SECURITY_EMAIL"
    fi
    if [[ -n "$CODEOWNERS_PREFIX" ]]; then
      replace_literal "$f" "@your-org/maintainers" "$maintainers"
      replace_literal "$f" "@your-org/architects" "$architects"
      replace_literal "$f" "@your-org/planners" "$planners"
      replace_literal "$f" "@your-org/devops" "$devops"
      replace_literal "$f" "@your-org/security" "$security"
      replace_literal "$f" "@your-org/" "${CODEOWNERS_PREFIX%/}/"
      replace_literal "$f" "your-github-username-or-team" "${maintainers#@}"
    fi
  done < <(find "$REPO_ROOT/.github" -type f -print0)
}
bootstrap_replace_project_documents() {
# find -path reads the root as a pattern, so its glob characters are escaped.
local root_pattern
root_pattern=$(printf '%s' "$REPO_ROOT" | sed 's/[][*?\\]/\\&/g')
# Find all relevant files (ignoring .git, node_modules, .venv)
# Reusable template-contract fixtures assert against the upstream template identity.
echo "Replacing project identity placeholders..."
while IFS= read -r -d '' f; do
  replace_project_name "$f"
done < <(find "$REPO_ROOT" -type f \
  -not -path "*/.git/*" \
  -not -path "*/node_modules/*" \
  -not -path "*/.next/*" \
  -not -path "*/dist/*" \
  -not -path "*/build/*" \
  -not -path "*/.venv/*" \
  -not -path "*/.workspace/*" \
  -not -path "*/graphify-out/*" \
  -not -path "*/.agent-work/*" \
  -not -path "*/.claude/*" \
  -not -path "$root_pattern/.agents/*" \
  -not -path "$root_pattern/docs/00.workspace/*" \
  -not -path "$root_pattern/scripts/*" \
  -not -path "$root_pattern/tests/template_contract/*" \
  -not -path "*/docs/99.templates/*" \
  -not -path "*/bootstrap-project.sh" \
  -not -path "$root_pattern/.project-template.json" \
  \( -name "*.md" -o -name "*.json" -o -name "*.yaml" -o -name "*.yml" -o -name "*.toml" -o -name "*.py" -o -name "*.dart" -o -name "Dockerfile" \) \
  -print0)

rebind_workspace_scopes
initialize_local_glossary
initialize_design_file
replace_github_metadata
}

rebind_workspace_scopes() {
  local target
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] docs/00.workspace: bind workspace scope headers to $PROJECT_NAME"
    return 0
  fi
  while IFS= read -r -d '' target; do
    bootstrap_publish "workspace-scope" "$target" "$PROJECT_NAME" || return
  done < <(find "$REPO_ROOT/docs/00.workspace" -type f -name "*.md" -print0)
}

initialize_local_glossary() {
  local glossary="$REPO_ROOT/docs/00.workspace/01.project/0002-glossary.md"
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] docs/00.workspace/01.project/0002-glossary.md: bind $PROJECT_NAME as a derived workspace"
    return 0
  fi
  python3 -B - "$REPO_ROOT" "$PROJECT_NAME" <<'PY' | bootstrap_write_stream "$glossary"
import json
import re
import sys
from pathlib import Path

root, name = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(root / "scripts/lib"))
from common_document import is_enveloped, profile_binding, role_view, wrap_document

registry = json.loads((root / "docs/99.templates/registry.json").read_text())
profile = next(row for row in registry["profiles"] if row["id"] == "governance:workspace-glossary")
relative = "docs/00.workspace/01.project/0002-glossary.md"
form = (root / profile["template"]).read_text(encoding="utf-8")
common_form = is_enveloped(form)
logical_form = role_view(form)
original = (root / relative).read_text(encoding="utf-8")
metadata = re.match(r"\A---\n(?P<fields>.*?)\n---\n", original, re.S)
if metadata is None or profile["targets"] != [relative]:
    sys.exit("Error: local glossary owner does not match its registered profile")
title = f"{name} Workspace Glossary"
fields, changed = re.subn(r"^title: .+$", lambda _: "title: " + json.dumps(title), metadata["fields"], flags=re.M)
if changed != 1:
    sys.exit("Error: local glossary title is missing or ambiguous")
# Source-Task authorization belongs to the maintained instance, not this new binding.
fields = re.sub(r"^initial_authorization:.*(?:\n|\Z)", "", fields, flags=re.M).rstrip("\n")
if common_form:
    fields = re.sub(r"^scope:.*(?:\n|\Z)", "", fields, flags=re.M).rstrip("\n")

def cell(value):
    return " ".join(value.split()).replace("|", "\\|")

header = "| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |"
if header not in logical_form:
    sys.exit("Error: registered local glossary table is unsupported by bootstrap")
policy = "[Project Initialization Intake](../03.process/project-initialization-intake.md)"
sections = {
    "Purpose": "Record this derived workspace's identity bindings. The [Repository Vocabulary](../../../.agents/knowledge/glossary.md) owns common meaning; these local bindings do not redefine it.",
    "Scope": f"Applies to {cell(name)} and its [identity manifest](../../../.project-template.json). Bootstrap binds the reviewed project name and derived workspace mode; product requirements and application-stack decisions remain with their owners.",
    "Local Extensions": (
        header + "\n| --- | --- | --- | --- | --- | --- | --- |\n"
        f"| LOCAL-WORKSPACE-NAME | Workspace identity name | 작업환경 식별 이름 | Scope: this derived workspace. The identity manifest binds project_name to {cell(name)}. | A common product definition; a branch name | {policy} | None |\n"
        f"| LOCAL-ACTIVE-MODE | Active workspace binding mode | 현재 작업환경 바인딩 모드 | Scope: this workspace's identity manifest. `workspace_mode=derived` records personalization after bootstrap and intake. | Derived project (LOCAL-DERIVED-PROJECT); an adopted application stack | {policy} | None |"
    ),
    "Maintenance": "Governance Architect owns these local bindings. Update them through their policy owner and the [Versioning policy](../03.process/versioning.md). Local rows use None for Contract Version; change common definitions at the Repository Vocabulary.",
    "References": "- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)\n- [Project Initialization Intake](../03.process/project-initialization-intake.md)\n- [Workspace Project Map](README.md)",
}
if set(profile["required_sections"]) != set(sections) or re.findall(r"^## (.+)$", logical_form, re.M) != profile["required_sections"]:
    sys.exit("Error: registered local glossary sections are unsupported by bootstrap")
output = ["---", fields, "---", "", f"# {title}", ""]
for section in profile["required_sections"]:
    output.extend([f"## {section}", "", sections[section], ""])
pending = "\n".join(output).rstrip() + "\n"
if common_form:
    binding = profile_binding(root, profile["id"], relative)
    if binding["native_payload"]:
        sys.exit("Error: local glossary requires a Markdown document form")
    pending = wrap_document(
        pending, kind=binding["kind"],
        scope={"subject": name, "layer": binding["scope_layer"]},
        prose_language=profile["prose_language"],
    )
sys.stdout.write(pending)
PY
}

reset_stage_history() {
  echo "Resetting template stage history for derived project..."
  local skeleton_readmes
  skeleton_readmes=$(bootstrap_distribution_inventory allowed-files) || return
  local kept_files
  kept_files=$(bootstrap_distribution_inventory kept-files) || return
  local stage_dirs
  stage_dirs=$(bootstrap_distribution_inventory content-dirs) || return

  local content_dir
  while IFS= read -r content_dir; do
    local stage="${content_dir#docs/}"
    local stage_dir="$REPO_ROOT/docs/$stage"
    bootstrap_assert_no_symlink_components "$stage_dir"
    [[ -d "$stage_dir" ]] || continue

    if [[ "$DRY_RUN" == "true" ]]; then
      echo "  [DRY] Reset docs/$stage to README-only stage state"
      continue
    fi

    while IFS= read -r -d '' file_path; do
      rel_path="${file_path#"$REPO_ROOT"/}"
      if [[ "$rel_path" == "docs/$stage/README.md" || $'\n'"$kept_files"$'\n' == *$'\n'"$rel_path"$'\n'* ]]; then
        continue
      fi
      bootstrap_assert_no_symlink_components "$file_path"
      rm -f "$file_path"
    done < <(find "$stage_dir" -type f -print0)

    find "$stage_dir" -depth -type d -empty ! -path "$stage_dir" -delete
    # Refresh all retained guides together after history removal.
  done <<< "$stage_dirs"
  if [[ "$DRY_RUN" != "true" ]]; then
    while IFS= read -r readme; do
      local guide_stage="${readme#docs/}"
      run_readme_updater "${guide_stage%/README.md}" --reset-history
    done <<< "$skeleton_readmes"
  fi
}

write_intake_document() {
  local intake_doc registry_path
  intake_doc="$REPO_ROOT/docs/01.requirements/0001-project-intake.md"
  registry_path="$REPO_ROOT/docs/99.templates/registry.json"
  bootstrap_assert_no_symlink_components "$intake_doc"

  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] Create docs/01.requirements/0001-project-intake.md from the registered sdlc:requirement profile"
    echo "  [DRY] docs/99.templates/registry.json: issued high-water -> REQ 1"
    return 0
  fi

  [[ -f "$registry_path" ]] || {
    echo "ERROR: document registry is missing: $registry_path" >&2
    return 1
  }
  python3 - \
    "$REPO_ROOT" "$registry_path" \
    "docs/01.requirements/0001-project-intake.md" "$PROJECT_NAME" \
    "$DESCRIPTION" "$PRODUCT_PURPOSE" "$TARGET_USERS" "$CORE_FEATURES" \
    "$SUCCESS_CRITERIA" "$DATA_CONSTRAINTS" "$SECURITY_CONSTRAINTS" \
    "$EXTERNAL_SERVICES" "$ENVIRONMENTS" "$OBSERVABILITY" "$SLO_NEEDED" \
    "$APP_TYPE" "$LANGUAGE_STACK" "$FRAMEWORK_STACK" "$RUNTIME_STACK" \
    "$PACKAGE_MANAGER" "$DATABASE_STACK" "$DEPLOYMENT_TARGET" "$CI_TARGET" \
    "$RELEASE_MODEL" "$INTAKE_FILE" <<'PY' | bootstrap_write_stream "$intake_doc"
from __future__ import annotations

import datetime as dt
import fnmatch
import json
import re
import sys
from pathlib import Path

(
    root_text,
    registry_text,
    target_text,
    project_name,
    description,
    purpose,
    target_users,
    core_features,
    success_criteria,
    data_constraints,
    security_constraints,
    external_services,
    environments,
    observability,
    slo_needed,
    app_type,
    language_stack,
    framework_stack,
    runtime_stack,
    package_manager,
    database_stack,
    deployment_target,
    ci_target,
    release_model,
    intake_file,
) = sys.argv[1:]

root = Path(root_text)
registry_path = Path(registry_text)
relative_target = target_text
sys.path.insert(0, str(root / "scripts/lib"))
from common_document import is_enveloped, profile_binding, wrap_document


def fail(message: str) -> "None":
    raise SystemExit(f"ERROR: {message}")


def cell(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).replace("|", "\\|") or "Unresolved"


registry_data = json.loads(registry_path.read_text(encoding="utf-8"))
matches = [item for item in registry_data.get("profiles", []) if item.get("id") == "sdlc:requirement"]
if len(matches) != 1:
    fail("registry must contain exactly one sdlc:requirement profile")
profile = matches[0]
if not any(fnmatch.fnmatchcase(relative_target, pattern) for pattern in profile["targets"]):
    fail("bootstrap Requirement Package seed path does not match the registered target")
template = root / profile["template"]
if not template.is_file():
    fail(f"registered Requirement Package form is missing: {profile['template']}")
common_form = is_enveloped(template.read_text(encoding="utf-8"))

intake_note = "No separate intake file was supplied."
if intake_file:
    source = Path(intake_file)
    try:
        source_text = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        fail(f"cannot read intake source: {error}")
    intake_note = "Source intake:\n\n> " + source_text.strip().replace("\n", "\n> ")

content_by_section = {
    "Overview": (
        f"This draft Requirement Package records the reviewed initialization inputs for "
        f"{project_name}. It authorizes no downstream decision until review.\n\n"
        f"Product purpose: {cell(purpose)}"
    ),
    "Problem and Goals": (
        f"Problem: {cell(description)}\n\n"
        "| Kind | Statement |\n| --- | --- |\n"
        f"| Goal | {cell(success_criteria)} |\n"
        f"| Intended capability | {cell(core_features)} |"
    ),
    "Stakeholders / Personas / Use Cases": (
        "| Stakeholder or persona | Need | Primary use case | Decision boundary |\n"
        "| --- | --- | --- | --- |\n"
        f"| Target users | {cell(target_users)} | Use the scoped capabilities | Product Manager review |\n"
        "| Project owner | Confirm scope, stack, security, and downstream transitions | Govern delivery from reviewed requirements | Human approval |"
    ),
    "Scope and Non-goals": (
        "| Kind | Statement |\n| --- | --- |\n"
        f"| In scope | {cell(core_features)} |"
    ),
    "Functional Requirements": (
        "| Requirement ID | Statement | Rationale | Acceptance | Priority |\n| --- | --- | --- | --- | --- |\n"
        "| REQ-0001-FR-0001 | Preserve reviewed intake before downstream authoring. | Bootstrap inputs | AC-001 | must |\n"
        f"| REQ-0001-FR-0002 | Deliver the scoped capabilities: {cell(core_features)} | Product review | none | must |\n"
        "| REQ-0001-FR-0003 | Use registered profiles for every downstream governed record. | Document registry | AC-002 | must |"
    ),
    "Non-functional Requirements": (
        "| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |\n| --- | --- | --- | --- | --- | --- |\n"
        f"| REQ-0001-NFR-0001 | Security | Security review | pass or fail | {cell(environments)} | {cell(security_constraints)} |\n"
        f"| REQ-0001-NFR-0002 | Data | Data review | pass or fail | {cell(environments)} | {cell(data_constraints)} |\n"
        f"| REQ-0001-NFR-0003 | Operations | Derived validation | pass or fail | {cell(environments)} | observability={cell(observability)}; SLO needed={cell(slo_needed)} |"
    ),
    "Interface Requirements": (
        "No concrete interface is declared in this intake. A functional or quality "
        "requirement owns each interface need and connects its contract through "
        "interface_refs; no separate IF requirement identity is issued. Concrete "
        "OpenAPI, GraphQL or Proto artifacts belong to the implementing Spec Package."
    ),
    "Constraints and Assumptions": (
        "| Area | Constraint or assumption | Review owner |\n| --- | --- | --- |\n"
        f"| Stack | app={cell(app_type)}, language={cell(language_stack)}, framework={cell(framework_stack)}, runtime={cell(runtime_stack)}, package manager={cell(package_manager)}, database={cell(database_stack)} | System Architect |\n"
        f"| Integration | external services={cell(external_services)} | System Architect |\n"
        f"| Delivery | deployment={cell(deployment_target)}, CI={cell(ci_target)}, release={cell(release_model)} | Delivery Lead |\n"
        "| Assumption | All bootstrap inputs remain draft until the owning review approves them. | Product Manager |\n"
        "| Non-goal | Treating bootstrap inputs as approved architecture, implementation, rollout, or operations decisions. | Product Manager |"
    ),
    "Acceptance Criteria": (
        "| ID | Given | When | Then | Requirement |\n| --- | --- | --- | --- | --- |\n"
        "| AC-001 | Reviewed initialization inputs | Bootstrap completes | This draft Requirement Package exists at the registered Stage 01 path | REQ-0001-FR-0001 |\n"
        "| AC-002 | A downstream record is needed | Its governed transition is reached | The matching registered profile and trace links are used | REQ-0001-FR-0003 |"
    ),
    "Traceability": (
        "| Requirement | Covered by | Success measure |\n| --- | --- | --- |\n"
        "| `REQ-0001-FR-0001` | Acceptance criterion `AC-001` | Reviewed intake is preserved |\n"
        "| `REQ-0001-FR-0003` | Acceptance criterion `AC-002` | Derived validation passes with registered profiles |\n"
        f"| Product outcome | Product review | {cell(success_criteria)} |"
    ),
    "Related Documents": (
        "- [Requirements Guide](README.md)\n"
        "- [Project Initialization Intake Policy](../00.workspace/03.process/project-initialization-intake.md)\n"
        "- [Template Document Lifecycle](../00.workspace/03.process/template-document-lifecycle.md)\n"
        "- [Requirement Package Form](../99.templates/02.templates/01.requirements/requirement-package.template.md)"
    ),
}

parts = content_by_section
content_by_section = {
    "Overview": (
        parts["Overview"]
        + "\n\n### Problem and Outcome\n\n"
        + parts["Problem and Goals"]
        + "\n\n### Stakeholders\n\n"
        + parts["Stakeholders / Personas / Use Cases"]
    ),
    "Scope": (
        "### In Scope\n\n"
        + parts["Scope and Non-goals"]
        + "\n\n### Constraints and Exclusions\n\n"
        + parts["Constraints and Assumptions"]
    ),
    "Requirements": (
        "### Functional Requirements\n\n"
        + parts["Functional Requirements"]
        + "\n\n"
        + parts["Interface Requirements"]
        + "\n\n"
        + parts["Acceptance Criteria"]
        + "\n\nThe Product Manager judges each condition against the bootstrap output "
        "and the registered profile validation; a passing check is not approval."
        + "\n\n### Quality Requirements\n\n"
        + parts["Non-functional Requirements"]
    ),
    "Traceability": (
        "### Sources\n\n"
        + intake_note
        + "\n\n"
        + parts["Related Documents"]
        + "\n\n### Verification Links\n\n"
        + parts["Traceability"]
    ),
}

sections = profile["required_sections"]
if set(sections) != set(content_by_section):
    fail("registered Requirement Package sections are unsupported by bootstrap")
metadata_values = {
    "title": '"Project Initialization Intake"',
    "version": '"1.0.0"',
    "owner": '"Product Manager"',
    "layer": '"requirements"',
    "status": '"draft"',
    "updated": f'"{dt.date.today().isoformat()}"',
    "type": f'"{profile["type"]}/{profile["profile"]}"',
    "artifact_id": '"REQ-0001"',
}
if set(profile["required_keys"]) != set(metadata_values):
    fail("registered Requirement Package metadata keys are unsupported by bootstrap")

output = ["---"]
output.extend(f"{key}: {metadata_values[key]}" for key in profile["required_keys"])
output.extend(["---", "", "# Project Initialization Intake", ""])
for section in sections:
    output.extend([f"## {section}", "", content_by_section[section], ""])
pending = "\n".join(output).rstrip() + "\n"
actual_sections = re.findall(r"^##\s+(.+?)\s*$", pending, re.MULTILINE)
if actual_sections != sections:
    fail("generated Requirement Package sections drifted from the registered profile")
if common_form:
    binding = profile_binding(root, profile["id"], relative_target)
    if binding["native_payload"]:
        fail("Requirement intake requires a Markdown document form")
    pending = wrap_document(
        pending, kind=binding["kind"],
        scope={"subject": project_name, "layer": binding["scope_layer"]},
        prose_language=profile["prose_language"],
    )
if "<!--" in pending or re.search(r"<[^>\n]+>", pending):
    fail("generated Requirement Package contains unresolved form prompts")
sys.stdout.write(pending)
PY

  # The intake is the project's first issued owner; numbering starts with it.
  python3 - "$registry_path" <<'PY' | bootstrap_write_stream "$registry_path"
import json
import sys
from pathlib import Path

registry = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
registry["identity_controls"]["issued_high_water"] = {"REQ": 1}
sys.stdout.write(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")
PY

  run_readme_updater "01.requirements" --include-untracked
}

# Versioning: a content change raises version. Bootstrap rewrites governed
# documents (the project name, owners). bootstrap_snapshot_markdown records the
# bytes of every tracked Markdown file before any mutation, in a temporary file
# outside the repository (never the environment, whose size is bounded);
# bootstrap_raise_rewritten_versions then raises PATCH and `updated` only for
# the files this run changed whose X.Y.Z version still equals the committed
# one. A user's pre-existing edit is never stamped, and every write stays
# inside the rollback archive because bootstrap itself wrote the file. The
# plan reads lines exactly as replace_exact_line publishes them.
BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE=""

bootstrap_snapshot_markdown() {
  if [[ "$DRY_RUN" == "true" ]]; then
    return 0
  fi
  BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE="$(mktemp "${TMPDIR:-/tmp}/bootstrap-markdown.XXXXXX")"
  python3 -B - "$REPO_ROOT" "$BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE" <<'PY' || {
import hashlib
import json
import subprocess
import sys
from pathlib import Path

root, target = Path(sys.argv[1]), Path(sys.argv[2])
listed = subprocess.run(
    ["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
    capture_output=True,
    check=True,
)
snapshot = {}
for rel in filter(None, listed.stdout.decode("utf-8").split("\0")):
    path = root / rel
    if path.is_file() and not path.is_symlink():
        snapshot[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
target.write_text(json.dumps(snapshot), encoding="utf-8")
PY
    echo "Error: could not snapshot tracked Markdown before bootstrap." >&2
    return 1
  }
}

bootstrap_raise_rewritten_versions() {
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] each governed Markdown file bootstrap rewrites: PATCH version and updated raised"
    return 0
  fi
  local plan rel old new old_updated today snapshot_file
  snapshot_file="$BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE"
  today="$(date +%F)"
  plan="$(python3 -B - "$REPO_ROOT" "$snapshot_file" <<'PY'
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts/lib"))
from semver_rules import increment_document_patch, valid_document_version

snapshot = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
VERSION = re.compile(r'version: "([^"]*)"')
UPDATED = re.compile(r'updated: "([0-9]{4}-[0-9]{2}-[0-9]{2})"')


def published_lines(text: str) -> list[str]:
    """Lines as bootstrap-common.sh replace_line splits and compares them."""
    bodies = []
    for line in text.splitlines(keepends=True):
        if line.endswith("\r\n"):
            line = line[:-2]
        elif line.endswith("\n"):
            line = line[:-1]
        bodies.append(line)
    return bodies


def front_matter(lines: list[str]) -> list[str] | None:
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None
    return lines[1 : lines.index("---", 1)]


def front_version(text: str) -> str | None:
    front = front_matter(published_lines(text))
    for line in front or []:
        match = VERSION.fullmatch(line)
        if match and valid_document_version(match[1]):
            return match[1]
    return None


def key_of(line: str) -> str | None:
    """The front matter key as the repository parser reads it."""
    if not line or line[0] in " \t" or ":" not in line:
        return None
    return line.split(":", 1)[0].strip()


def fail(rel: str, reason: str) -> None:
    sys.exit(f"cannot raise the version of rewritten {rel}: {reason}")


if subprocess.run(
    ["git", "-C", str(root), "rev-parse", "--verify", "-q", "HEAD"],
    capture_output=True,
).returncode != 0:
    sys.exit(0)
for rel, digest in sorted(snapshot.items()):
    path = root / rel
    if path.is_symlink() or not path.is_file():
        continue
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() == digest:
        continue
    lines = published_lines(data.decode("utf-8"))
    front = front_matter(lines)
    if front is None:
        continue
    keys = [line for line in front if key_of(line) == "version"]
    if not keys:
        continue
    now = front_version(data.decode("utf-8"))
    if now is None or len(keys) != 1:
        fail(rel, "front matter `version` must be one quoted X.Y.Z line")
    shown = subprocess.run(
        ["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True
    )
    then = front_version(shown.stdout.decode("utf-8")) if shown.returncode == 0 else None
    if now != then:
        continue
    version_line = f'version: "{now}"'
    stamps = [line for line in front if key_of(line) == "updated"]
    if len(stamps) != 1 or not UPDATED.fullmatch(stamps[0]):
        fail(rel, "front matter needs one quoted ISO `updated` line")
    if lines.count(version_line) != 1 or lines.count(stamps[0]) != 1:
        fail(rel, "its `version` or `updated` line also appears outside front matter")
    print(
        rel,
        now,
        increment_document_patch(now),
        UPDATED.fullmatch(stamps[0]).group(1),
        sep="\t",
    )
PY
  )" || {
    rm -f -- "$snapshot_file"
    echo "Error: could not plan the version raise of rewritten documents." >&2
    return 1
  }
  rm -f -- "$snapshot_file"
  while IFS=$'\t' read -r rel old new old_updated; do
    [[ -n "$rel" ]] || continue
    echo "  Raising $rel: version $old -> $new"
    replace_exact_line "$REPO_ROOT/$rel" "version: \"$old\"" "version: \"$new\""
    replace_exact_line "$REPO_ROOT/$rel" "updated: \"$old_updated\"" "updated: \"$today\""
  done <<<"$plan"
}
