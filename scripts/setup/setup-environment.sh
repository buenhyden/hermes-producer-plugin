#!/usr/bin/env bash
# SOURCE_TREES:
# setup-environment.sh
# Reports local prerequisites for the minimal governance template.

set -euo pipefail

REPO_ROOT=$(git rev-parse --show-toplevel)
# shellcheck source=../lib/stack-discovery.sh
source "$REPO_ROOT/scripts/lib/stack-discovery.sh"

SETUP_PYTHON=python3
case "${OSTYPE-}" in
  msys*|cygwin*) SETUP_PYTHON=python.exe ;;
esac

echo "=== Workspace Prerequisite Check ==="

check_tool() {
  local tool_name="$1"
  local requirement="$2"
  local note="${3:-}"

  if command -v "$tool_name" >/dev/null 2>&1; then
    echo "  [OK] $tool_name: $(command -v "$tool_name")"
  elif [[ "$requirement" == "core" ]]; then
    echo "  [MISSING] $tool_name: required for core governance workflows${note:+ - $note}"
  elif [[ "$requirement" == "profile" ]]; then
    echo "  [MISSING] $tool_name: required by task/full/release validation profiles${note:+ - $note}"
  elif [[ "$requirement" == "workflow" ]]; then
    echo "  [MISSING] $tool_name: required for explicit pre-commit workflows${note:+ - $note}"
  else
    echo "  [OPTIONAL] $tool_name: install only if the related task or declared stack needs it${note:+ - $note}"
  fi
}

check_tool_version() {
  local tool_name="$1"
  local requirement="$2"
  local expected_version="$3"
  local note="${4:-}"
  local observed_version=""

  if ! command -v "$tool_name" >/dev/null 2>&1; then
    check_tool "$tool_name" "$requirement" "$note"
    return
  fi
  if observed_version="$("$tool_name" --version 2>/dev/null)" \
    && [[ "$observed_version" == "$expected_version" \
      || "$observed_version" == "$tool_name $expected_version" ]]; then
    echo "  [OK] $tool_name $expected_version: $(command -v "$tool_name")"
  else
    echo "  [MISMATCH] $tool_name: expected version $expected_version${note:+ - $note}"
  fi
}

check_docs_theme() {
  local config="" candidate line inside=0 theme="" launcher shebang interpreter

  for candidate in mkdocs.yml mkdocs.yaml; do
    if [[ -f "$candidate" ]]; then
      config="$candidate"
      break
    fi
  done
  [[ -n "$config" ]] || return 0

  # Builtin-only parsing: this reporter must not fail when an inspection tool
  # is absent from the environment it is reporting on.
  while IFS= read -r line || [[ -n "$line" ]]; do
    if [[ "$line" == "theme:"* ]]; then
      inside=1
      continue
    fi
    if ((inside)); then
      [[ "$line" == [![:space:]]* ]] && break
      if [[ "$line" =~ ^[[:space:]]+name:[[:space:]]*([^[:space:]#]+) ]]; then
        theme="${BASH_REMATCH[1]}"
        theme="${theme%\"}"
        theme="${theme#\"}"
        theme="${theme%\'}"
        theme="${theme#\'}"
        break
      fi
    fi
  done < "$config"
  [[ -n "$theme" ]] || return 0

  if ! command -v mkdocs > /dev/null 2>&1; then
    echo "  [OPTIONAL] mkdocs theme '$theme': needed alongside mkdocs before 'ws docs build' can run"
    return 0
  fi

  launcher="$(command -v mkdocs)"
  shebang=""
  read -r shebang < "$launcher" 2> /dev/null || shebang=""
  interpreter="${shebang#\#!}"
  interpreter="${interpreter%% *}"
  if [[ -z "$interpreter" || ! -x "$interpreter" ]]; then
    echo "  [OPTIONAL] mkdocs theme '$theme': the mkdocs environment could not be inspected, so availability is unverified"
    return 0
  fi

  if "$interpreter" - "$theme" << 'THEME_PROBE' > /dev/null 2>&1
import sys
from importlib.metadata import entry_points

sys.exit(0 if sys.argv[1] in {entry.name for entry in entry_points(group="mkdocs.themes")} else 1)
THEME_PROBE
  then
    echo "  [OK] mkdocs theme '$theme': available to the installed mkdocs"
  else
    echo "  [MISSING] mkdocs theme '$theme': mkdocs is installed but this theme is not, so 'ws docs build' fails"
  fi
}

check_python_module() {
  local module_name="$1"
  local required="$2"
  local note="${3:-}"

  if "$SETUP_PYTHON" -c "import ${module_name}" >/dev/null 2>&1; then
    echo "  [OK] python module ${module_name}"
  elif [[ "$required" == "required" ]]; then
    echo "  [MISSING] python module ${module_name}: required for core governance workflows${note:+ - $note}"
  else
    echo "  [OPTIONAL] python module ${module_name}: install only if the related task needs it${note:+ - $note}"
  fi
}

check_jsonschema_version() {
  if ! "$SETUP_PYTHON" -c 'import jsonschema' >/dev/null 2>&1; then
    echo "  [MISSING] Python jsonschema 4.10.3: required by template full contract tests"
  elif "$SETUP_PYTHON" -c 'from importlib.metadata import version; from jsonschema import Draft202012Validator; assert version("jsonschema") == "4.10.3"' >/dev/null 2>&1; then
    echo "  [OK] Python jsonschema 4.10.3: template full contract tests"
  else
    echo "  [MISMATCH] Python jsonschema: expected version 4.10.3 for template full contract tests"
  fi
}

echo "[ Core ]"
check_tool "git" "core" "repository state, validation, and PR workflow"
check_tool "bash" "core" "workspace command router and shell validators"
check_tool "$SETUP_PYTHON" "core" "governance validators and bootstrap helpers"
check_tool "rg" "core" "fast repository search and reference audits"
if [[ "$SETUP_PYTHON" == "python.exe" ]]; then
  echo "  [INFO] Python module checks below inspect the base interpreter; Windows ws validate uses the managed toolset."
fi
check_python_module "yaml" "required" "workflow and metadata validators"

echo "[ Selected-profile validation ]"
check_tool_version "detect-secrets-hook" "profile" "1.5.0" "task/full/release governed secret scan"
check_jsonschema_version

echo "[ Explicit hook workflow ]"
check_tool_version "pre-commit" "workflow" "4.6.2" "pre-commit run and all-files QA"

echo "[ Review and publishing ]"
check_tool "gh" "optional" "local PR creation, PR inspection, and CI status review"

echo "[ Optional local lint tools ]"
check_tool "markdownlint-cli2" "optional" "Markdown linting"
check_tool "yamllint" "optional" "YAML linting"
check_tool "shellcheck" "optional" "shell script linting"
check_tool "mkdocs" "optional" "docs site build or serve"
check_docs_theme

echo "[ Optional security and stack tools ]"
check_tool "bandit" "optional" "Python security checks"
check_tool "pip-audit" "optional" "Python dependency audit"
check_tool "gitleaks" "optional" "focused secret scan"
check_tool "trivy" "optional" "container image scan"

echo "[ Conditional stack profiles ]"
echo "  [INFO] These tools are optional until project intake and manifests activate the related profile."
check_tool "node" "optional" "derived JavaScript/TypeScript stacks"
check_tool "npm" "optional" "derived JavaScript/TypeScript dependency tasks"
check_tool "pnpm" "optional" "derived Node.js, Express.js, React, Next.js, or React Native projects"
check_tool "yarn" "optional" "derived Node.js, Express.js, React, Next.js, or React Native projects"
check_tool "npx" "optional" "derived JavaScript/TypeScript tool execution"
check_tool "pip" "optional" "derived Python dependency tasks"
check_tool "uv" "optional" "derived Python dependency and environment tasks"
check_tool "poetry" "optional" "derived Python package management tasks"
check_tool "ruff" "optional" "derived Python lint/format tasks"
check_tool "black" "optional" "derived Python formatting tasks when adopted"
check_tool "pytest" "optional" "derived Python tests"
check_tool "mypy" "optional" "derived Python type checks when adopted"
check_tool "flutter" "optional" "derived Flutter mobile projects"
check_tool "dart" "optional" "derived Flutter/Dart checks"
check_tool "docker" "optional" "derived container tasks"

echo "[ Stack roots ]"
if stack_discovery_has_active_stack_roots "$REPO_ROOT"; then
  echo "  [NOTICE] Active implementation roots detected. Confirm they are intentional for this project."
else
  echo "  [OK] No active application stack roots in the minimal template."
fi

echo "[ Local environment ]"
# Compares key names only; values are never read into output and .env is never written.
if [[ ! -f "$REPO_ROOT/.env.example" ]]; then
  echo "  [INFO] .env.example absent; no local environment keys to compare."
elif [[ ! -f "$REPO_ROOT/.env" ]]; then
  echo "  [INFO] .env absent; create it from .env.example only if this project needs local values."
else
  missing_env_keys=0
  while IFS= read -r line || [[ -n "$line" ]]; do
    [[ "$line" =~ ^[[:space:]]*(export[[:space:]]+)?([A-Za-z_][A-Za-z0-9_]*)= ]] || continue
    key="${BASH_REMATCH[2]}"
    if ! grep -Eq "^[[:space:]]*(export[[:space:]]+)?${key}=" "$REPO_ROOT/.env"; then
      echo "  [MISSING] .env key: $key"
      missing_env_keys=$((missing_env_keys + 1))
    fi
  done <"$REPO_ROOT/.env.example"
  if [[ "$missing_env_keys" -eq 0 ]]; then
    echo "  [OK] .env declares every .env.example key."
  fi
fi

echo "[ Git hook activation ]"
# Report-only. Git hook state is user-owned: `core.hooksPath` and the files
# under the resolved directory belong to the developer, not to this template.
# This section observes where hooks resolve and whether repository-local hooks
# can work. It installs, enables, disables, and rewrites nothing, and it never
# reads the contents of a hook directory outside this repository.
configured_hooks_setting="$(git -C "$REPO_ROOT" config --show-scope --get core.hooksPath || true)"
configured_hooks_scope=""
configured_hooks_path=""
if [[ -n "$configured_hooks_setting" ]]; then
  configured_hooks_scope="${configured_hooks_setting%%$'\t'*}"
  configured_hooks_path="${configured_hooks_setting#*$'\t'}"
fi
git_common_dir="$(cd "$REPO_ROOT" && git rev-parse --git-common-dir)"
case "$git_common_dir" in
  /*) ;;
  *) git_common_dir="$REPO_ROOT/$git_common_dir" ;;
esac
repository_hooks_dir="$git_common_dir/hooks"

if [[ -n "$configured_hooks_path" ]]; then
  case "$configured_hooks_path" in
    /*) effective_hooks_dir="$configured_hooks_path" ;;
    *) effective_hooks_dir="$REPO_ROOT/$configured_hooks_path" ;;
  esac
else
  effective_hooks_dir="$repository_hooks_dir"
fi

hooks_are_repository_local=0
if [[ "$effective_hooks_dir" == "$repository_hooks_dir" ]]; then
  hooks_are_repository_local=1
fi

if [[ ! -d "$effective_hooks_dir" ]]; then
  echo "  [WARN] hook directory: unresolved; the configured path does not exist, so no Git hook runs."
elif [[ "$hooks_are_repository_local" == "1" ]]; then
  echo "  [OK] hook directory: inside this repository."
else
  echo "  [WARN] hook directory: outside this repository; core.hooksPath diverts every hook, so hooks stored with this repository do not run."
fi

# Reporting only the `pre-commit` hook once hid a whole stage: the message
# check was declared, staged, and correct while no `commit-msg` hook existed to
# run it, so commits carried unvalidated messages under a report that said the
# enforcement point was installed. The hook types come from the configuration's
# own install list so a newly staged hook cannot go unobserved here. Whether an
# installed hook still selects its files is a different concern, owned by the
# contract tests; observing it here would have to run the hook, and every route
# that runs it stashes the developer's unstaged work.
# Parsed with shell builtins only. This reporter's whole job is to describe a
# machine that is missing tools, and its tests run it against a PATH holding
# only stubs, so reaching for `sed` or `tr` here makes the reporter die on
# exactly the environment it exists to report.
declared_hook_types=""
while IFS= read -r config_line || [[ -n "$config_line" ]]; do
  if [[ "$config_line" == default_install_hook_types:*'['*']'* ]]; then
    declared_hook_types="${config_line#*[}"
    declared_hook_types="${declared_hook_types%%]*}"
    declared_hook_types="${declared_hook_types//,/ }"
    break
  fi
done <"$REPO_ROOT/.pre-commit-config.yaml"
if [[ -z "${declared_hook_types// /}" ]]; then
  declared_hook_types="pre-commit"
fi

missing_hook_types=""
for hook_type in $declared_hook_types; do
  if [[ "$hooks_are_repository_local" == "1" && -x "$repository_hooks_dir/$hook_type" ]]; then
    echo "  [OK] $hook_type hook: installed."
  elif [[ -x "$repository_hooks_dir/$hook_type" ]]; then
    echo "  [WARN] $hook_type hook: installed for this repository but inert while hooks are diverted."
  else
    echo "  [WARN] $hook_type hook: absent; the checks staged at $hook_type do not run locally."
    missing_hook_types+="$hook_type "
  fi
done

# The native push guard sees every pushed ref; report whether it is linked
# without changing anything (install-push-guard.sh --check).
if push_guard_state="$(bash "$REPO_ROOT/scripts/harness/install-push-guard.sh" --check 2>/dev/null)"; then
  echo "  [OK] $push_guard_state."
else
  echo "  [WARN] ${push_guard_state:-push guard: not linked}."
fi

# The remedy depends on the diagnosis above, so it is reported per case rather
# than as one instruction. `pre-commit install` refuses while `core.hooksPath`
# holds any value, including one that points back at this repository, so a
# reader with a diverted directory who is told to run it reaches an error and
# not a working hook. Clearing that setting affects every repository the
# developer owns, so it is named as their decision and never performed here.
if [[ "$hooks_are_repository_local" == "1" && -z "$missing_hook_types" ]]; then
  :
elif [[ "$hooks_are_repository_local" == "1" ]]; then
  echo "  [INFO] To activate: run 'bash scripts/harness/install-push-guard.sh' in this"
  echo "  [INFO]   repository. It runs 'pre-commit install', which installs every hook type"
  echo "  [INFO]   in default_install_hook_types, so the missing ${missing_hook_types% }"
  echo "  [INFO]   arrives with it, and adds the native guard that checks every pushed ref."
else
  echo "  [INFO] To activate: 'pre-commit install' refuses while core.hooksPath is set."
  if [[ "$configured_hooks_scope" == "local" || "$configured_hooks_scope" == "global" ]]; then
    echo "  [INFO]   Clear it with 'git config --$configured_hooks_scope --unset-all core.hooksPath' and rerun"
  else
    echo "  [INFO]   Review the ${configured_hooks_scope:-unknown}-scoped core.hooksPath setting and rerun"
  fi
  echo "  [INFO]   that install, or call 'pre-commit run' from a hook already in the"
  echo "  [INFO]   diverted directory. Both change developer-owned configuration."
fi
echo "  [INFO] Needing no Git configuration change: 'bash scripts/ws.sh validate --profile fast'"
echo "  [INFO]   reports document, path, lint, and Python formatting drift before a"
echo "  [INFO]   commit. It is not the hook set: it neither formats nor checks the message."
echo "  [INFO]   Secret scanning belongs to task/full; it is not a fast-profile member."

# Only repository-local hooks are inspected. A diverted directory may hold the
# developer's private configuration, so it is located but never read.
unresolved_hook_references=""
inspected_hook_count=0
if [[ -d "$repository_hooks_dir" ]]; then
  while IFS= read -r hook_file; do
    inspected_hook_count=$((inspected_hook_count + 1))
    while IFS= read -r referenced; do
      [[ -z "$referenced" ]] && continue
      if [[ ! -e "$REPO_ROOT/$referenced" ]]; then
        unresolved_hook_references+="${hook_file##*/}->${referenced} "
      fi
    done < <(grep -oE '(scripts|\.github)/[A-Za-z0-9._/-]+' "$hook_file" 2>/dev/null | sort -u)
  done < <(find "$repository_hooks_dir" -maxdepth 1 -type f ! -name '*.sample' 2>/dev/null)
fi

if [[ ! -d "$repository_hooks_dir" ]]; then
  echo "  [INFO] repository hook script references: not inspected; no repository hook directory exists."
elif [[ -n "$unresolved_hook_references" ]]; then
  echo "  [WARN] repository hook script references: unresolved: ${unresolved_hook_references% }"
elif (( inspected_hook_count > 0 )); then
  echo "  [OK] repository hook script references: all resolve."
else
  echo "  [INFO] repository hook script references: none present."
fi

echo "  [INFO] This section is report-only and changes no hook or Git configuration."
echo "  [INFO] Active Git hooks can reject local Git operations."
echo "  [INFO] CI configuration selects checks for eligible events."
echo "  [INFO] Server settings decide whether a hosted check blocks integration."
# A derived project or release skeleton does not carry this maintenance record.
if [[ -d "$REPO_ROOT/docs/90.references/03.data/0001-workspace-facts" ]]; then
  echo "  [INFO]   See the recorded observation in docs/90.references/03.data/0001-workspace-facts/."
fi

echo "[ Workspace validation environment ]"
# Report-only: the toolset and isolated runs are managed by `ws env`.
check_tool "bwrap" "optional" "isolated validation runs (ws env run, ws env selftest)"
# The common Git directory is absolute here; its parent is the main worktree.
# Parameter expansion keeps this section free of external commands.
main_root="${git_common_dir%/*}"
if [[ "$SETUP_PYTHON" == "python.exe" && -f "$main_root/.workspace-env/windows-managed/venv/Scripts/python.exe" ]]; then
  echo "  [INFO] Windows workspace toolset: present; 'bash scripts/ws.sh env doctor' verifies it against the lock."
elif [[ -x "$main_root/.workspace-env/venv/bin/python" ]]; then
  echo "  [OK] workspace toolset: .workspace-env/venv present; 'bash scripts/ws.sh env doctor' checks it against the lock."
else
  echo "  [INFO] workspace toolset: not installed; 'bash scripts/ws.sh env install --apply' installs it from the lock."
fi

echo "[ Policy ]"
echo "  [INFO] ws setup is report-only; it must not install tools or mutate files."
echo "  [INFO] Read docs/00.workspace/05.environment/environment-readiness.md before changing prerequisite classes."

echo "=== Prerequisite check complete ==="
