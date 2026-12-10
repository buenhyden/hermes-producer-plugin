#!/usr/bin/env bash
# SOURCE_TREES:
# ws.sh (Workspace CLI)
# Unified entry point for all Project-Template operations.

set -euo pipefail

COMMAND="${1-help}"
SCRIPT_SOURCE="${BASH_SOURCE[0]}"
case "$SCRIPT_SOURCE" in
  */*) SCRIPT_DIR_PART="${SCRIPT_SOURCE%/*}" ;;
  *) SCRIPT_DIR_PART="." ;;
esac
SCRIPT_DIR="$(cd "$SCRIPT_DIR_PART" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
cd "$REPO_ROOT"

WS_PYTHON=python3
WS_NATIVE_WINDOWS=0
case "${OSTYPE-}" in
  msys*|cygwin*)
    WS_PYTHON=python.exe
    WS_NATIVE_WINDOWS=1
    export PYTHONUTF8=1
    ;;
esac

show_help() {
  echo "Usage: ws <command> [args]"
  echo ""
  echo "Commands:"
  echo "  setup      - Report local prerequisite status without installing tools"
  echo "  env        - Workspace validation environment (ws env <doctor|install|update|remove|run|selftest|cleanup>)"
  echo "  validate   - Run --profile fast|task|full (default)|release|regression|lint-format|changed"
  echo "               changed: --profile changed --base <commit> [--plan] [--format text|json]"
  echo "  format     - Run mutating repository format/fix hooks when available"
  echo "  validate-derived - Run post-bootstrap derived-project validation"
  echo "  validate-distribution - Verify the main release-template skeleton"
  echo "  release-prep - Build a clean release-template preview under the registered previews root"
  echo "  docs       - Build or serve the documentation site (ws docs <build|serve>)"
  echo "  sbom       - Generate Software Bill of Materials (SBOM)"
  echo "  intelligence - Generate repository intelligence graph"
  echo "  dispatch   - Create a transient governed subagent dispatch packet"
  echo "  bootstrap  - Personalize the template for a new project"
  echo "  help       - Show this help message"
}

case "$COMMAND" in
  setup|format|validate-derived|intelligence|sbom|help|-h|--help)
    if (( $# > 1 )); then
      echo "ERROR: unexpected workspace argument" >&2
      exit 2
    fi
    ;;
  docs)
    if (( $# > 2 )); then
      echo "ERROR: unexpected workspace argument" >&2
      exit 2
    fi
    case "${2-build}" in
      build|serve) ;;
      *) echo "ERROR: docs accepts only build or serve" >&2; exit 2 ;;
    esac
    ;;
  validate|validate-distribution|release-prep|dispatch|bootstrap|env) ;;
  *) echo "ERROR: unknown workspace command" >&2; exit 2 ;;
esac

case "$COMMAND" in
  setup)
    bash "$REPO_ROOT/scripts/setup/setup-environment.sh"
    ;;
  validate)
    if (( WS_NATIVE_WINDOWS )); then
      "$WS_PYTHON" "$REPO_ROOT/scripts/setup/validation-env.py" _validate -- "${@:2}"
    else
      "$WS_PYTHON" "$REPO_ROOT/scripts/validation/cli.py" "${@:2}"
    fi
    ;;
  env)
    "$WS_PYTHON" "$REPO_ROOT/scripts/setup/validation-env.py" "${@:2}"
    ;;
  format)
    bash "$REPO_ROOT/scripts/qa/format-code-style.sh"
    ;;
  validate-derived)
    bash "$REPO_ROOT/scripts/validation/validate-derived-activation.sh"
    ;;
  validate-distribution)
    "$WS_PYTHON" "$REPO_ROOT/scripts/validation/workspace.py" template-distribution "${@:2}"
    ;;
  release-prep)
    bash "$REPO_ROOT/scripts/setup/prepare-release-template.sh" "${@:2}"
    ;;
  dispatch)
    bash "$REPO_ROOT/scripts/harness/dispatch-subagent.sh" "${@:2}"
    ;;
  intelligence)
    "$WS_PYTHON" "$REPO_ROOT/scripts/harness/generate-repo-intelligence.py"
    ;;
  bootstrap)
    bash "$REPO_ROOT/scripts/setup/bootstrap-project.sh" "${@:2}"
    ;;
  docs)
    bash "$REPO_ROOT/scripts/docs/build-docs.sh" "${2-build}"
    ;;
  sbom)
    bash "$REPO_ROOT/scripts/qa/generate-sbom.sh"
    ;;
  help|-h|--help)
    show_help
    ;;
esac
