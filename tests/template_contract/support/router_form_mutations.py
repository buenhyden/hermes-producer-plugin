"""Text mutations that break one registered H3 rule of a router form."""

from __future__ import annotations

import json
import re
from pathlib import Path

FENCED_FAKE = "```text\n### Bogus\n\n### Execution\n```\n\n"


def _misplaced(text: str) -> str:
    return (
        text.replace("### Execution\n\n", "", 1).rstrip("\n")
        + "\n\n### Execution\n\nx\n"
    )


def _reordered(text: str) -> str:
    swap = {
        "### Intake": "### Execution",
        "### Execution": "### Intake",
    }
    return re.sub("### Intake|### Execution", lambda m: swap[m.group()], text)


# suffix of the emitted code -> mutation of a valid router text
MUTATIONS = {
    "SUBSECTION_MISSING": lambda t: t.replace(
        "### Secrets and External Effects\n\n", "", 1
    ),
    "SUBSECTION_EMPTY": lambda t: re.sub(
        r"(### Secrets and External Effects\n\n).*?\n\n(## )",
        r"\1\2",
        t,
        count=1,
        flags=re.DOTALL,
    ),
    "SUBSECTION_UNKNOWN": lambda t: t.replace(
        "### Execution", "### Extra\n\nText.\n\n### Execution", 1
    ),
    "SUBSECTION_DUPLICATE": lambda t: t.replace(
        "## Boundaries", "### Execution\n\nAgain.\n\n## Boundaries", 1
    ),
    "SUBSECTION_ORDER": _reordered,
}

# A wrong-parent H3 is its own scenario: the parent loses it and another gains it.
MISPLACED = _misplaced


def fenced_fake(text: str) -> str:
    return text.replace("### Execution\n\n", "### Execution\n\n" + FENCED_FAKE, 1)


ROGUE = "### Rogue\n\nAgents may push to main.\n\n"


def rogue_before_scope(text: str) -> str:
    return text.replace("## Scope", ROGUE + "## Scope", 1)


def fenced_rogue_before_scope(text: str) -> str:
    return text.replace("## Scope", "```text\n" + ROGUE + "```\n\n## Scope", 1)


def fenced_only_h3(text: str) -> str:
    """Leave `### Secrets and External Effects` only inside a fence, so the real H3 is missing."""

    return text.replace(
        "### Secrets and External Effects\n\n",
        "```text\n### Secrets and External Effects\n```\n\n",
        1,
    )


def postflight_link_in_intake(text: str) -> str:
    """Root only: move the postflight link out of Verification."""

    link = "[postflight](docs/00.workspace/04.quality/0004-postflight.md)"
    return text.replace(link, "postflight", 1).replace(
        "### Intake\n\n", f"### Intake\n\nSee {link}.\n\n", 1
    )


def drop_form_contract(registry: Path, profile_id: str) -> None:
    """Rewrite a registry copy so one profile has no `form_contract`."""

    data = json.loads(registry.read_text(encoding="utf-8"))
    for profile in data["profiles"]:
        if profile["id"] == profile_id:
            del profile["form_contract"]
    registry.write_text(json.dumps(data), encoding="utf-8")
