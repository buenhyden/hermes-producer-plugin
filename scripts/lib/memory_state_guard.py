"""Antigravity hook event check and normalization (SPEC-0050)."""

from __future__ import annotations

from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ANTIGRAVITY_EVENTS = frozenset(
    {
        "SessionStart",
        "PreToolUse",
        "PostToolUse",
        "PreInvocation",
        "PostInvocation",
        "Stop",
    }
)
ANTIGRAVITY_SURFACES = frozenset({"app", "ide", "ide_extension", "cli"})
LEGACY_GEMINI_EVENTS = frozenset(
    {"BeforeAgent", "BeforeTool", "AfterAgent", "AfterTool", "PreCompress"}
)


class StoreGuardError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def normalize_antigravity_event(
    payload: dict[str, object],
    *,
    canonical_workspace_root: Path,
    provider_surface: str | None = None,
) -> dict[str, object]:
    """Normalize an Antigravity hook payload into the shared capture envelope."""
    event_name = payload.get("hookEventName")
    if event_name in LEGACY_GEMINI_EVENTS:
        raise StoreGuardError(
            "LEGACY_GEMINI_EVENT",
            f"Gemini CLI event {event_name!r} is not an Antigravity event",
        )
    if not isinstance(event_name, str) or event_name not in ANTIGRAVITY_EVENTS:
        raise StoreGuardError(
            "UNSUPPORTED_ANTIGRAVITY_EVENT", f"unsupported event {event_name!r}"
        )
    if provider_surface is not None and provider_surface not in ANTIGRAVITY_SURFACES:
        raise StoreGuardError(
            "INVALID_PROVIDER_SURFACE", f"invalid provider_surface {provider_surface!r}"
        )
    conv_id = payload.get("conversationId")
    if not isinstance(conv_id, str) or not conv_id.strip():
        raise StoreGuardError("MISSING_CONVERSATION_ID", "conversationId is required")

    canonical = canonical_workspace_root.resolve()
    workspace_paths = payload.get("workspacePaths") or []
    matched_root: str | None = None
    if isinstance(workspace_paths, list):
        for entry in workspace_paths:
            if isinstance(entry, str) and entry.strip():
                try:
                    if Path(entry).resolve() == canonical:
                        matched_root = str(canonical)
                        break
                except OSError:
                    continue
    if matched_root is None:
        raise StoreGuardError(
            "WORKSPACE_ROOT_UNMATCHED",
            "canonical workspace root is not present in workspacePaths (refusing workspacePaths[0] fallback)",
        )

    tool_call = (
        payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    )
    return {
        "provider": "antigravity",
        "provider_surface": provider_surface,
        "session_id": conv_id,
        "hook_event": event_name,
        "workspace_root": matched_root,
        "cwd": payload.get("cwd") if isinstance(payload.get("cwd"), str) else None,
        "transcript_path": (
            payload.get("transcriptPath")
            if isinstance(payload.get("transcriptPath"), str)
            else None
        ),
        "model_name": (
            payload.get("modelName")
            if isinstance(payload.get("modelName"), str)
            else None
        ),
        "last_user_input": (
            payload.get("lastUserInput")
            if isinstance(payload.get("lastUserInput"), str)
            else None
        ),
        "tool_call_id": tool_call.get("id")
        if isinstance(tool_call.get("id"), str)
        else None,
        "exit_code": None,
        "parent_id": None,
    }
