"""Registry `transition_events`: who may move a document along each edge.

Each declared edge `"from>to"` names the actor role, the precondition, the
front matter keys the move may change and the evidence it must leave. The
edges must equal the profile's `transitions`; a profile without the field has
no event contract yet and is read as before.
"""

from __future__ import annotations

from pathlib import Path

try:
    from .registry_form_parsing import Rejection
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from registry_form_parsing import Rejection

EVENT_FIELDS = {"actor", "precondition", "changed_fields", "evidence"}


def parse(data: dict, transitions: dict[str, tuple[str, ...]]) -> dict | Rejection:
    """The profile's events keyed by (from, to), or the rejected field."""

    raw = data.get("transition_events")
    if raw is None:
        return {}
    edges = {(a, b) for a, targets in transitions.items() for b in targets}
    if not isinstance(raw, dict):
        return Rejection("transition_events", "object keyed by from>to")
    events: dict[tuple[str, str], dict] = {}
    for key, value in raw.items():
        source, _, target = key.partition(">")
        if (
            not isinstance(value, dict)
            or set(value) != EVENT_FIELDS
            or not all(
                isinstance(value[name], str) and value[name].strip()
                for name in ("actor", "precondition")
            )
            or not all(
                isinstance(value[name], list)
                and all(isinstance(item, str) and item for item in value[name])
                for name in ("changed_fields", "evidence")
            )
            or not value["evidence"]
        ):
            return Rejection(
                f"transition_events.{key}",
                f"fields {sorted(EVENT_FIELDS)} with non-empty evidence",
            )
        events[(source, target)] = value
    if set(events) != edges:
        return Rejection("transition_events", "exactly the edges in transitions")
    return events


# Profiles whose every status edge must carry an event (SDLC-07).
REQUIRED_PROFILES = frozenset(
    {
        "sdlc:spec",
        "sdlc:plan",
        "sdlc:task",
        "sdlc:architecture-decision",
        "operation:guide",
    }
)


def _role(actor: str, repo_root: Path) -> bool:
    """A canonical role file name: no path, not the roles README."""

    return (
        "/" not in actor
        and "\\" not in actor
        and actor.casefold() != "readme"
        and (repo_root / ".agents/roles" / f"{actor}.md").is_file()
    )


def actor_findings(registry, repo_root: Path) -> list[tuple[str, str]]:
    """(profile id, problem) for an event actor that is not a canonical role,
    or a required profile whose edges carry no events."""

    found = {
        (profile.id, event["actor"])
        for profile in registry.profiles
        for event in profile.transition_events.values()
        if not _role(event["actor"], repo_root)
    }
    found.update(
        (profile.id, "no transition_events for this required profile")
        for profile in registry.profiles
        if profile.id in REQUIRED_PROFILES
        and getattr(profile, "transitions", None)
        and not profile.transition_events
    )
    return sorted(found)


def sdlc_events(repo_root: Path) -> tuple[dict[tuple[str, str], str], dict[str, str]]:
    """The SDLC Transition Events table: explicit (from, to) -> event, and
    target -> event for its "every edge into" rows."""

    import re

    text = (repo_root / "docs/00.workspace/03.process/0006-sdlc.md").read_text(
        encoding="utf-8"
    )
    pairs: dict[tuple[str, str], str] = {}
    into: dict[str, str] = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7 or cells[0] in ("Event", "---"):
            continue
        event, edges = cells[0], cells[1]
        for target in re.findall(r"every edge into `([^`]+)`", edges):
            into[target] = event
        for chain in re.findall(r"`([^`]*→[^`]*)`", edges):
            states = [s.strip() for s in chain.split("→")]
            for a, b in zip(states, states[1:]):
                pairs[(a, b)] = event
    return pairs, into


def sdlc_findings(registry, repo_root: Path) -> list[tuple[str, str]]:
    """(profile id, problem) for an event whose precondition names another
    SDLC event than the one its edge belongs to, or a profile whose events
    name more than one actor (the table's actor is the profile's owner)."""

    pairs, into = sdlc_events(repo_root)
    found: set[tuple[str, str]] = set()
    for profile in registry.profiles:
        events = profile.transition_events
        for (source, target), event in events.items():
            expected = pairs.get((source, target)) or into.get(target)
            named = event["precondition"].partition(":")[0].strip()
            if expected is None or named != expected:
                found.add(
                    (
                        profile.id,
                        f"{source}>{target} precondition names {named!r}, "
                        f"SDLC event is {expected!r}",
                    )
                )
        if len({event["actor"] for event in events.values()}) > 1:
            found.add((profile.id, "events name more than one owning actor"))
    return sorted(found)
