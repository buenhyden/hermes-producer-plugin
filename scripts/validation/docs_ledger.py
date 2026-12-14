#!/usr/bin/env python3
"""Check that human views of adoption state match the Registry ledger (GOV-06).

The Stage 99 Registry's `contract_adoptions` and each profile's
`retention_mode` are the one machine ledger of adoption state. The Stage 99
README carries a generated view of the adoption records under its Adopted
Contracts heading and names no contract edition elsewhere; Documentation
Protocol section 5 states which stages use each retention mode and records the
`move-frozen-body` extension. A view that drops, adds or changes a ledger
value it shows fails. This check only reads;
`scripts/docs/derive-adoption-view.py` regenerates the README view.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/lib"))

try:
    from common_document import is_enveloped, role_view
except ImportError:  # package imports in contract tests
    from scripts.lib.common_document import is_enveloped, role_view

REGISTRY = "docs/99.templates/registry.json"
README = "docs/99.templates/README.md"
PROTOCOL = "docs/00.workspace/03.process/0002-documentation-protocol.md"
ROUTER_PROFILES = {"governance:agents-folder", "governance:claude-folder"}
HEADING = "#### Adopted Contracts"
EXTENSION_ID = "retention-move-frozen-body:"
EXTENSION_SENTENCE = (
    "The `move-frozen-body` mode of Stages 01, 02 and 05 is a conditional extension"
)
README_RETENTION_SENTENCE = (
    "A standing README, folder `AGENTS.md` router or folder `CLAUDE.md` shim is "
    "`retain-in-place`"
)


def render_adoption_view(data: dict, *, level: int = 4) -> str:
    if level not in {4, 6}:
        raise ValueError("adoption view heading must be a role H4 or physical H6")
    rows = [
        "| Contract | Edition | State | Approved | Scope |",
        "| --- | --- | --- | --- | --- |",
    ]
    for record in data.get("contract_adoptions", []):
        rows.append(
            f"| {record.get('contract_id')} | {record.get('version')} "
            f"| {record.get('state')} | {record.get('approved_at')} "
            f"| {len(record.get('scope') or [])} |"
        )
    return "\n".join(["#" * level + " Adopted Contracts", "", *rows])


def _view_bounds(text: str) -> tuple[int, int] | None:
    """Return the span from the view heading to the end of its table."""

    if is_enveloped(text) and role_view(text) == text:
        return None
    heading = "###### Adopted Contracts" if is_enveloped(text) else HEADING
    matches = list(re.finditer(rf"(?m)^{re.escape(heading)}$", text))
    if len(matches) != 1:
        return None
    start = matches[0].start()
    lines = text[start:].split("\n")
    end = 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return start, start + len("\n".join(lines[:end]))


def _fold(text: str) -> str:
    return re.sub(r"[^a-z0-9.]+", "", text.lower())


def _standing(profile: dict) -> bool:
    """Standing READMEs and folder routers stay in place in every stage."""

    return "readme" in str(profile.get("id")) or profile.get("id") in ROUTER_PROFILES


def retention_statement(data: dict) -> dict[str, list[str]]:
    """Map each retention mode to the stages whose governed documents use it."""

    stages: dict[str, set[str]] = {}
    for profile in data.get("profiles", []):
        if _standing(profile):
            continue
        for target in profile.get("targets", []):
            match = re.match(r"docs/(\d{2})\.", target)
            # Stage 98 is where a frozen body goes, not a stage it leaves.
            if match and match.group(1) != "98":
                stages.setdefault(profile.get("retention_mode"), set()).add(
                    match.group(1)
                )
    return {mode: sorted(found) for mode, found in stages.items()}


def stage_phrase(mode: str, stages: list[str]) -> str:
    named = (
        stages[0] if len(stages) == 1 else ", ".join(stages[:-1]) + " and " + stages[-1]
    )
    return f"`{mode}` profile (Stages {named})"


# An edition is v-prefixed (v14.5) or has three parts (1.0.0).
VERSION = r"(?:v\d+(?:\.\d+){1,2}|\d+\.\d+\.\d+)(?:[-+][0-9a-z.]+)?"
# Separators, brackets and edition words may stand between a name and its
# edition; anything else (a word such as "parser at") breaks the adjacency.
GLUE = r"(?:[\s*_(]|edition|version|판본|판|은|는|의){0,12}"
STAGE_PHRASE = re.compile(r"`([a-z-]+)` profile \(Stages? ([^)]*)\)")


def _edition_beside(contract: str, prose: str) -> bool:
    parts = re.findall(r"[a-z0-9]+", contract.lower())
    name = r"[\s_-]*".join(map(re.escape, parts))
    edge = r"(?<![0-9a-z.])"
    after = rf"{edge}{name}(?![0-9a-z]){GLUE}{edge}{VERSION}(?![0-9a-z])"
    before = rf"{edge}{VERSION}{GLUE}(?:of\s+)?{edge}{name}(?![0-9a-z])"
    return bool(re.search(after, prose) or re.search(before, prose))


def section_5(text: str) -> str:
    """Return Documentation Protocol section 5, whitespace folded, or ''."""

    text = role_view(text)
    match = re.search(
        r"^#### 5\.[^\n]*\n(.*?)(?=^#{1,4} |\Z)", text, re.MULTILINE | re.DOTALL
    )
    return re.sub(r"\s+", " ", match.group(1)) if match else ""


def _ledger_findings(root: Path) -> list[str]:
    missing = [
        name for name in (REGISTRY, README, PROTOCOL) if not (root / name).is_file()
    ]
    if missing:
        # The ledger and its views are template contracts; absence is drift.
        return [f"{name}: the adoption ledger or a view is missing" for name in missing]
    try:
        data = json.loads((root / REGISTRY).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"{REGISTRY}: the adoption ledger is not valid JSON ({error})"]
    text = (root / README).read_text(encoding="utf-8")
    protocol = section_5((root / PROTOCOL).read_text(encoding="utf-8"))
    findings: list[str] = []
    bounds = _view_bounds(text)
    if bounds is None:
        findings.append(f"{README}: the generated adoption view is missing")
    elif text[bounds[0] : bounds[1]] != render_adoption_view(
        data, level=6 if is_enveloped(text) else 4
    ):
        findings.append(
            f"{README}: the adoption view differs from the Registry ledger; run "
            "scripts/docs/derive-adoption-view.py"
        )
    outside = text if bounds is None else text[: bounds[0]] + text[bounds[1] :]
    if HEADING in outside:
        findings.append(
            f"{README}: a second adoption view appears outside the generated one"
        )
    rows = [
        _fold(line) for line in outside.splitlines() if line.lstrip().startswith("|")
    ]
    prose = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", outside.lower())
    prose = prose.replace("`", "")
    for record in data.get("contract_adoptions", []):
        contract, version = str(record.get("contract_id")), str(record.get("version"))
        # Any edition token right beside the contract's name is a copy, current
        # or not; an equal number elsewhere names another object (a schema, a
        # tool) and code spans name fields and paths, not editions.
        if _edition_beside(contract, prose):
            findings.append(
                f"{README}: an edition of {contract} is copied outside the "
                "generated view"
            )
        if any(_fold(contract) in row for row in rows):
            findings.append(
                f"{README}: a table row outside the generated view names {contract}"
            )
    statement = retention_statement(data)
    for mode, stages in statement.items():
        if stage_phrase(mode, stages) not in protocol:
            findings.append(
                f"{PROTOCOL}: section 5 does not state the ledger's "
                f"{stage_phrase(mode, stages)}"
            )
    tracked = {stage for stages in statement.values() for stage in stages}
    for mode, named in STAGE_PHRASE.findall(protocol):
        # Only stages the ledger tracks can contradict it; Stage 00 or 99
        # documents are not docs-stage retention profiles.
        stated = [s for s in re.findall(r"\d{2}", named) if s in tracked]
        if stated and statement.get(mode) != stated:
            findings.append(
                f"{PROTOCOL}: section 5 states `{mode}` for Stages "
                f"{', '.join(stated)}, which the ledger does not"
            )
    if "move-frozen-body" in statement:
        core = next(
            (
                r
                for r in data.get("contract_adoptions", [])
                if r.get("contract_id") == "workspace-document-role-design"
            ),
            {},
        )
        if not any(
            str(item).startswith(EXTENSION_ID)
            and str(item)[len(EXTENSION_ID) :].strip()
            for item in core.get("exceptions", [])
        ):
            findings.append(
                f"{REGISTRY}: move-frozen-body is used without the "
                "retention-move-frozen-body exception"
            )
        if EXTENSION_SENTENCE not in protocol:
            findings.append(
                f"{PROTOCOL}: section 5 does not record the move-frozen-body extension"
            )
    if README_RETENTION_SENTENCE not in protocol:
        findings.append(
            f"{PROTOCOL}: section 5 does not record the README retention rule"
        )
    for profile in data.get("profiles", []):
        if _standing(profile) and profile.get("retention_mode") != "retain-in-place":
            findings.append(
                f"{REGISTRY}: {profile.get('id')} is a standing README or router but uses "
                f"{profile.get('retention_mode')}"
            )
    return findings


def ledger_findings(root: Path = ROOT) -> list[str]:
    try:
        return _ledger_findings(root)
    except (AttributeError, KeyError, TypeError) as error:
        return [f"{REGISTRY}: the adoption ledger is malformed ({error!r})"]


if __name__ == "__main__":
    problems = ledger_findings()
    for problem in problems:
        print(f"- {problem}")
    sys.exit(1 if problems else 0)
