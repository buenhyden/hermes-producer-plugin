"""Classify verified Producer transaction observations without changing files.

This is not a journal reader or a rollback executor. Callers must obtain each
observation through a trusted, pinned inspection. ``None`` means that absence
was verified, never that inspection failed or was skipped.
"""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class TreeEvidence:
    """Previously verified directory identity, tree digest and security digest."""

    identity: tuple[int, int, int]
    tree_digest: str
    security_digest: str

    def __post_init__(self):
        if (
            not isinstance(self.identity, tuple)
            or len(self.identity) != 3
            or any(
                type(value) is not int or not 0 <= value <= 0xFFFFFFFF
                for value in self.identity
            )
            or any(
                not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
                for value in (self.tree_digest, self.security_digest)
            )
        ):
            raise ValueError("invalid_tree_evidence")


def recovery_disposition(original, candidate, target, backup, stage):
    """Classify exact observations; no disposition authorizes a mutation."""
    if (
        type(original) is not TreeEvidence
        or type(candidate) is not TreeEvidence
        or original.identity == candidate.identity
        or original.identity[0] != candidate.identity[0]
        or any(
            item is not None and type(item) is not TreeEvidence
            for item in (target, backup, stage)
        )
    ):
        raise ValueError("invalid_recovery_evidence")
    if target == original and backup is None and stage in (None, candidate):
        return "original_present"
    if target is None and backup == original and stage in (None, candidate):
        return "restore_original"
    if target == candidate and backup == original and stage is None:
        return "candidate_installed"
    return "conflict"
