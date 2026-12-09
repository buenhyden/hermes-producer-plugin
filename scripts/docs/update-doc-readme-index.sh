#!/usr/bin/env bash
# SOURCE_TREES:
# update-doc-readme-index.sh
# Auto-updates README.md index tables in docs/ directories.
# Preserves the Registry-owned table shape.
# Usage: ./scripts/docs/update-doc-readme-index.sh [--include-untracked] [--reset-history] [docs-relative-dir]
# With docs-relative-dir, updates only that directory; otherwise updates every docs/*/ index.
# --include-untracked also lists untracked files; --reset-history clears a release
# or bootstrap skeleton README and needs an explicit directory.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="${PROJECT_TEMPLATE_ROOT:-$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || (cd "$SCRIPT_DIR/../.." && pwd))}"
TARGET=""
RESET_HISTORY=false
INCLUDE_UNTRACKED=false

usage() {
  echo "Usage: $0 [--include-untracked] [--reset-history] [docs-relative-dir]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
  --)
    shift
    if [[ $# -gt 1 ]]; then
      echo "ERROR: expected at most one docs-relative-dir" >&2
      usage
      exit 1
    fi
    TARGET="${1:-}"
    shift "$#"
    ;;
  --include-untracked)
    INCLUDE_UNTRACKED=true
    shift
    ;;
  --reset-history)
    RESET_HISTORY=true
    shift
    ;;
  -*)
    echo "ERROR: unknown option: $1" >&2
    usage
    exit 1
    ;;
  *)
    if [[ -n "$TARGET" ]]; then
      echo "ERROR: expected at most one docs-relative-dir" >&2
      usage
      exit 1
    fi
    TARGET="$1"
    shift
    ;;
  esac
done

case "/$TARGET/" in
*"/../"* | *"/./"* | *"//"*)
  if [[ -n "$TARGET" ]]; then
    echo "ERROR: index target must be a normalized relative path." >&2
    exit 1
  fi
  ;;
esac

if [[ "$RESET_HISTORY" == "true" && -z "$TARGET" ]]; then
  echo "ERROR: history reset requires an explicit stage." >&2
  exit 1
fi

# Every index lists its direct members only, which is exactly what this
# generator produces. The `.agents` indexes are outside `docs/` and maintained
# by hand under the index check; this generator never reaches them.

update_readme() {
  local stage_dir="$1"
  # The regenerate-all loop yields a trailing slash; the explicit target does not.
  stage_dir="${stage_dir%/}"
  local readme="$stage_dir/README.md"

  if [[ ! -f "$readme" ]]; then
    if [[ "$RESET_HISTORY" == "true" ]]; then
      echo "ERROR: history reset requires an existing skeleton README." >&2
      return 1
    fi
    return
  fi

  if [[ "$RESET_HISTORY" == "true" ]]; then
    python3 -B - "$REPO_ROOT" "$readme" <<'PYTHON'
import json
import re
import sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
readme = Path(sys.argv[2])
sys.path.insert(0, str(root / "scripts/validation"))
sys.path.insert(0, str(root / "scripts/lib"))
from workspace_distribution import _DISTRIBUTION_ALLOWED_FILES, _DISTRIBUTION_FOLDER_ROUTERS
from document_contracts import load_registry
from readme_index import direct_members, member_row, render_documents_section, document_table_span, readme_index_shape
from common_document import is_enveloped
allowed = set(_DISTRIBUTION_ALLOWED_FILES)
relative = readme.relative_to(root).as_posix()
if relative not in allowed or any(path.is_symlink() for path in (readme, *readme.parents) if path != root):
    raise SystemExit("ERROR: history reset requires a registered non-symlink skeleton README")
entries = list(readme.parent.rglob("*"))
if any(path.is_symlink() or not (path.is_file() or path.is_dir()) for path in entries):
    raise SystemExit("ERROR: history reset refuses symlink or non-regular entries")
kept = allowed | set(_DISTRIBUTION_FOLDER_ROUTERS)
remaining = [path for path in entries if path.is_file() and path.relative_to(root).as_posix() not in kept]
if remaining:
    raise SystemExit("ERROR: history reset requires project content to be removed first")
content = readme.read_text(encoding="utf-8")
registry, diagnostics = load_registry(root / "docs/99.templates/registry.json", repo_root=root)
if registry is None or diagnostics:
    raise SystemExit("ERROR: README Registry is unavailable")
generation = registry.schema_version
from form_generations import READABLE_GENERATIONS
current = generation in READABLE_GENERATIONS
documents_parent, documents_heading = readme_index_shape(registry, relative)
span = document_table_span(content, parent=documents_parent, heading=documents_heading)
if span is None:
    raise SystemExit("ERROR: skeleton README has no registered Documents table")
rows = [line for line in content[span[0]:span[1]].splitlines() if line.startswith("|")]
if len(rows) < 2:
    raise SystemExit("ERROR: skeleton README has no table contract")
# Only registered skeleton READMEs and kept folder routers remain, so each
# member is a child directory that keeps its own README or a kept AGENTS.md.
# The preview is not a Git checkout, so the members come from the filesystem.
rows = []
for member in direct_members(
    readme.parent.relative_to(root).as_posix(),
    (path.relative_to(root).as_posix() for path in entries if path.is_file()),
):
    if (readme.parent / member).is_file():
        # A kept folder AGENTS.md (ADR-0015) and its CLAUDE.md import
        # (ADR-0018) are the only file members.
        purpose = (
            "Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import"
            if member == "CLAUDE.md"
            else "AI 에이전트용 폴더 라우트"
        )
        rows.append(member_row(member, purpose))
        continue
    metadata = (readme.parent / member / "README.md").read_text(encoding="utf-8")
    def field(name):
        matched = re.search(r"^" + name + r': "([^"\n]+)"$', metadata, re.M)
        if matched is None:
            raise SystemExit("ERROR: skeleton child metadata is unavailable")
        return matched.group(1).replace("|", "\\|")
    rows.append(member_row(member, field("title")))
replacement = render_documents_section(rows, level=6 if is_enveloped(content) else 4 if current else 2) + "\n"
content = content[:span[0]] + replacement + content[span[1]:]
readme.write_text(content, encoding="utf-8")
PYTHON
    return
  fi

  echo "  Updating: $stage_dir/README.md"

  python3 -B - "$REPO_ROOT" "$stage_dir" "$readme" "$INCLUDE_UNTRACKED" <<'EOF'
import re
import subprocess
import sys
from pathlib import Path

repo_root = Path(sys.argv[1])
stage_dir = Path(sys.argv[2])
readme = Path(sys.argv[3])
include_untracked = sys.argv[4] == "true"
sys.path.insert(0, str(repo_root / "scripts/validation"))
sys.path.insert(0, str(repo_root / "scripts/lib"))
from document_contracts import load_registry
from readme_index import direct_members, member_row, render_documents_section, document_table_span, readme_index_shape
from common_document import is_enveloped
from form_generations import READABLE_GENERATIONS
PLACEHOLDER_VALUES = {"", "<string>", "YYYY-MM-DD"}
def is_template_path(path: Path) -> bool:
    return "docs/99.templates" in path.as_posix()

def is_placeholder_value(value: str) -> bool:
    return value in PLACEHOLDER_VALUES or re.fullmatch(r"<[^<>]+>", value) is not None

def filename_summary(path: Path) -> str:
    stem = path.name.split(".template", 1)[0]
    return re.sub(r"[-_]+", " ", stem).strip().title() or path.name

def clean_meta_value(value, fallback="-"):
    if value is None:
        return fallback
    value = str(value).strip()
    if is_placeholder_value(value):
        return fallback
    return value

def first_h1(content: str, fallback: str) -> str:
    for line in content.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            if title and not is_placeholder_value(title):
                return title
    return fallback

def assert_safe_inventory_path(path: Path) -> None:
    try:
        relative = path.relative_to(repo_root)
    except ValueError:
        raise SystemExit("ERROR: index inventory path escapes the repository")
    current = repo_root
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            raise SystemExit("ERROR: index inventory refuses symlink paths")


def parse_frontmatter(path: Path):
    assert_safe_inventory_path(path)
    if path.is_dir():
        # A directory row links to the package, so it reports the package's own
        # manifest. spec.md remains a fallback for a package that carries no
        # manifest; reversing this order made a completed package publish its
        # Spec's terminal `approved` state and its Spec's title.
        candidate = path / "README.md"
        assert_safe_inventory_path(candidate)
        if not candidate.exists():
            candidate = path / "spec.md"
            assert_safe_inventory_path(candidate)
        if not candidate.exists():
            # Nothing declares a status or date for this directory, and the
            # caller keeps the row's existing summary.
            return {"title": path.name, "status": "-", "updated": "-", "ownerless": True}
        path = candidate

    content = path.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"^---\n(.*?)\n---", content, re.DOTALL)

    meta = {"title": path.name, "status": "active", "updated": "-"}

    # Simple regex parser for YAML frontmatter
    if match:
        fm_text = match.group(1)
        for line in fm_text.splitlines():
            if ":" in line:
                parts = line.split(":", 1)
                if len(parts) == 2:
                    key, val = parts
                    meta[key.strip()] = val.strip().strip('"').strip("'")
    else:
        # Fallback to H1 search
        meta["title"] = first_h1(content, path.name)

    if is_template_path(path):
        fallback_title = first_h1(content, filename_summary(path))
        meta["title"] = clean_meta_value(meta.get("title"), fallback_title)
        meta["status"] = clean_meta_value(meta.get("status"), "active")
        meta["updated"] = clean_meta_value(meta.get("updated"), "-")
    else:
        meta["title"] = clean_meta_value(meta.get("title"), path.name)
        meta["status"] = clean_meta_value(meta.get("status"), "active")
        meta["updated"] = clean_meta_value(meta.get("updated"), "-")
    return meta

def doc_type(path: Path, meta: dict | None = None) -> str:
    """Report what a row *is*, not what its filename ends in.

    A file extension says `md` for an ADR, a Plan, and a Tombstone alike, so
    the
    Type column carried no information. The registered profile in the document's
    own frontmatter is the type the registry already assigns it. The extension
    remains the fallback for a file that declares nothing.
    """
    if path.is_dir():
        return "package"
    if meta:
        profile = str(meta.get("type", "")).strip()
        if profile:
            return profile
    suffix = path.suffix.lower().lstrip(".")
    return suffix or "file"

def normalize_link_target(value: str) -> str:
    value = value.strip()
    match = re.search(r"\[[^\]]+\]\(([^)]+)\)", value)
    if match:
        value = match.group(1)
    value = value.split("#", 1)[0].strip()
    if " " in value:
        value = value.split(" ", 1)[0].strip()
    return value

def existing_row_summaries(content: str) -> tuple[dict, bool]:
    """Retain authored Purpose and optional Owner for each direct-child Path."""
    span = document_table_span(content, parent=documents_parent, heading=documents_heading)
    summaries = {}
    lines = content[span[0]:span[1]].splitlines() if span else []
    with_owner = any(line.strip() == "| Path | Purpose | Owner |" for line in lines)
    for line in lines:
        cols = [col.strip() for col in line.strip().strip("|").split("|")]
        target = normalize_link_target(cols[0]) if len(cols) >= 2 else ""
        if target and "](" in cols[0]:
            summaries[target] = tuple(cols[1:3] if with_owner else cols[1:2])
    return summaries, with_owner

assert_safe_inventory_path(readme)
content = readme.read_text(encoding="utf-8")
registry, diagnostics = load_registry(repo_root / "docs/99.templates/registry.json", repo_root=repo_root)
if registry is None or diagnostics:
    raise SystemExit("ERROR: README Registry is unavailable")
generation = registry.schema_version
documents_parent, documents_heading = readme_index_shape(
    registry, readme.relative_to(repo_root).as_posix()
)
existing_summaries, with_owner = existing_row_summaries(content)

relative_dir = stage_dir.relative_to(repo_root).as_posix()
tracked_result = subprocess.run(
    ["git", "-C", str(repo_root), "ls-files", "-z",
     *(["--cached", "--others", "--exclude-standard"] if include_untracked else []),
     "--", relative_dir],
    check=False,
    capture_output=True,
)
if tracked_result.returncode != 0:
    detail = tracked_result.stderr.decode("utf-8", errors="replace").strip()
    raise SystemExit(f"ERROR: git ls-files failed for {relative_dir}: {detail}")
try:
    tracked_paths = [
        Path(path)
        for path in tracked_result.stdout.decode("utf-8").split("\0")
        if path
    ]
except UnicodeDecodeError as exc:
    raise SystemExit(
        f"ERROR: tracked inventory for {relative_dir} contains a non-UTF-8 path"
    ) from exc

present_paths = []
for tracked_path in tracked_paths:
    assert_safe_inventory_path(repo_root / tracked_path)
    # Bootstrap removes reset-stage documents before regenerating README
    # inventories, while those paths remain in the index until commit.
    if (repo_root / tracked_path).exists():
        present_paths.append(tracked_path.as_posix())

items = []
for member in direct_members(relative_dir, present_paths):
    child = stage_dir / member.rstrip("/")
    link = f"./{member}"

    meta = parse_frontmatter(child)
    existing = existing_summaries.get(link)
    purpose = existing[0] if existing else meta.get("title", child.name)
    owner = (existing[1] if existing and len(existing) > 1 else meta.get("owner", "-")) if with_owner else None
    items.append((link, purpose, owner))

section = render_documents_section(
    [member_row(link[2:], purpose, owner) for link, purpose, owner in items],
    with_owner=with_owner,
    level=6 if is_enveloped(content) else 4 if generation in READABLE_GENERATIONS else 2,
)

documents_span = document_table_span(content, parent=documents_parent, heading=documents_heading)
if documents_span is None:
    raise SystemExit(f"ERROR: {readme} has no exact Documents section")

# The matched bytes, including spacing before the next H2, belong to the
# generated section. Prefix and suffix bytes remain untouched.
replacement = section + ("\n" if documents_span[1] < len(content) else "")
updated = (
    content[: documents_span[0]]
    + replacement
    + content[documents_span[1] :]
)
# Refuse to drop a direct member the current index lists and this generator
# would not produce, such as a file whose suffix it does not index. The loss
# becomes a visible error rather than a quiet edit. A descendant row is not a
# direct member; the index check rejects it, so regeneration may drop it.
existing_targets = {
    target
    for match in re.finditer(r"^\|\s*\[[^\]]*\]\(([^)]+)\)", content, flags=re.M)
    if "/" not in (target := normalize_link_target(match.group(1)))[2:].rstrip("/")
}
generated_targets = {normalize_link_target(link) for link, *_ in items}
# Only a row whose target still exists is a loss. A row pointing at something
# that is gone is a stale entry this generator is entitled to drop, and treating
# it as a loss would break every partial tree - the bootstrapper runs this
# against a fixture copy whose indexes list documents the fixture never had.
dropped = sorted(
    target
    for target in existing_targets - generated_targets
    if (readme.parent / target).exists()
)
if dropped:
    listed = ", ".join(dropped)
    raise SystemExit(
        f"ERROR: {readme} regeneration would drop {len(dropped)} listed "
        f"document(s): {listed}. This index enumerates entries this generator "
        "does not produce; index its suffix or remove the row."
    )

if updated != content:
    readme.write_text(updated, encoding="utf-8")
EOF
}

if [[ -n "$TARGET" ]]; then
  target_dir="$REPO_ROOT/docs/$TARGET"
  if [[ -d "$target_dir" ]]; then
    update_readme "$target_dir"
  else
    echo "ERROR: docs/$TARGET not found"
    usage
    exit 1
  fi
else
  echo "=== Updating README indexes ==="
  for stage_dir in "$REPO_ROOT"/docs/*/; do
    update_readme "$stage_dir"
  done
  echo "✅ Done."
fi
