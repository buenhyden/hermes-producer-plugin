"""A04A-MEMORY-LAYOUT canonical 3-DB layout resolver, identity transitions, and collision guard.

Consumes `.agents/governance/shared-memory-contract.json` (2.0.0) so all
memory, capture, analysis, and cutover callers share one canonical 3-DB layout
under `.workspace-memory/` without silent legacy fallbacks or target overwrites.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

try:
    from .memory_state_guard import StoreGuardError, inspect_sqlite_purpose
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from memory_state_guard import StoreGuardError, inspect_sqlite_purpose

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

CONTRACT_PATH = ".agents/governance/shared-memory-contract.json"
REQUIRED_CONTRACT_VERSION = "2.0.0"


class LayoutError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class CanonicalLayout:
    canonical_root: Path
    memory_root: Path
    temporary_root: Path
    worktree_root: Path
    identity_file: Path
    memory_db: Path
    capture_db: Path
    analysis_db: Path


def load_shared_memory_contract(repo_root: Path) -> dict[str, object]:
    """Load and verify `.agents/governance/shared-memory-contract.json` (2.0.0)."""
    target = repo_root / CONTRACT_PATH
    if not target.is_file():
        raise LayoutError("CONTRACT_MISSING", f"missing {CONTRACT_PATH}")
    data = json.loads(target.read_text(encoding="utf-8"))
    if data.get("contract_version") != REQUIRED_CONTRACT_VERSION:
        raise LayoutError(
            "CONTRACT_VERSION_MISMATCH",
            f"expected contract_version {REQUIRED_CONTRACT_VERSION!r}",
        )
    if (
        data.get("generation_policy", {}).get("duplicate_runtime_epoch_field")
        is not False
    ):
        raise LayoutError(
            "DUPLICATE_EPOCH_FORBIDDEN", "duplicate runtime epoch field is forbidden"
        )
    return data


def resolve_layout(
    canonical_root: Path, repo_root: Path | None = None
) -> CanonicalLayout:
    """Resolve the canonical 3-DB `.workspace-memory/` paths from the contract."""
    contract = load_shared_memory_contract(repo_root or canonical_root)
    root = canonical_root.resolve()
    stores = contract["stores"]
    return CanonicalLayout(
        canonical_root=root,
        memory_root=root / str(contract["canonical_root"]),
        temporary_root=root / str(contract["temporary_root"]).rstrip("/*"),
        worktree_root=root / str(contract["worktree_root"]),
        identity_file=root / str(contract["identity"]["file"]),
        memory_db=root / str(stores["workspace-memory"]["path"]),
        capture_db=root / str(stores["session-capture"]["path"]),
        analysis_db=root / str(stores["session-analysis"]["path"]),
    )


def validate_state_transition(
    current_state: str, next_state: str, *, repo_root: Path
) -> None:
    """Verify `(current_state -> next_state)` is allowed by the shared memory contract."""
    contract = load_shared_memory_contract(repo_root)
    allowed = {tuple(pair) for pair in contract["identity"]["allowed_transitions"]}
    if (current_state, next_state) not in allowed:
        raise LayoutError(
            "INVALID_STATE_TRANSITION",
            f"transition {current_state!r} -> {next_state!r} is not allowed",
        )


def check_target_collision(
    target_db: Path,
    *,
    expected_purpose: str,
    expected_workspace_id: str,
) -> None:
    """Refuse overwriting an existing target DB whose purpose or workspace_id disagrees."""
    if not target_db.exists():
        return
    try:
        inspect_sqlite_purpose(
            target_db,
            expected_purpose=expected_purpose,
            expected_workspace_id=expected_workspace_id,
            registered_owner=False,
        )
    except StoreGuardError as exc:
        raise LayoutError(
            "TARGET_COLLISION",
            f"existing target {target_db.name} failed collision check ({exc.code}): {exc}",
        ) from exc


def plan_generation_rotation(
    *,
    workspace_id: str,
    current_generation: int,
    current_state: str,
    repo_root: Path,
) -> dict[str, object]:
    """Return a non-mutating generation rotation plan (used by A12/P17)."""
    if current_generation < 1 or not workspace_id:
        raise LayoutError(
            "INVALID_IDENTITY", "workspace_id and positive generation required"
        )
    validate_state_transition(current_state, "maintenance", repo_root=repo_root)
    return {
        "workspace_id": workspace_id,
        "previous_generation": current_generation,
        "new_generation": current_generation + 1,
        "sequence": ["maintenance", "fenced", "verify_only", "active"],
        "mutated": False,
    }
