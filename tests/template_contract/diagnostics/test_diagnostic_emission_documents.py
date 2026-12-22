#!/usr/bin/env python3
"""Prove the Frontmatter and document diagnostics still fire for a real break."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import re
from dataclasses import replace
import unittest

from tests.template_contract.support.diagnostic_emission_support import (  # noqa: F401
    DIAGNOSTIC_PLAN_PATH,
    DIAGNOSTIC_TASK_PATH,
    governed_spec_document,
    loaded_registry,
    registry_payload,
    REGISTRY_PATH,
    ROOT,
    contracts,
    Case,
    DiagnosticEmissionTestCase,
    document,
    run_case,
    edit_role_document,
    append_role_document,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

SPEC = governed_spec_document()
# A current Guide: its profile declares ordered, substantive sections.
GUIDE = "docs/05.operations/01.guides/0001-workspace-onboarding.md"


def drop_closing_delimiter(text: str) -> str:
    """Remove the frontmatter's closing delimiter without touching the body.

    The seed used to name a heading from one package's Spec. Completion now
    relocates a package, so a seed tied to its prose breaks the first time that
    package is retained; this one is tied to the shape every governed document
    has.
    """

    first = text.index("---\n") + 4
    second = text.index("---\n", first)
    return text[:second] + text[second + 4 :]


STAGE_README = "docs/03.specs/README.md"


def edit(relative: str, *replacements: tuple[str, str]):
    """Return a document case that applies one textual break.

    A replacement that matches nothing would make the case a silent no-op, so
    the break asserts it applied. Editing the base document must fail loudly
    here rather than quietly stop exercising the check.
    """

    def build() -> tuple[str, str]:
        text = document(relative)
        return relative, edit_role_document(text, *replacements)

    return build


def set_key(relative: str, key: str, value: str):
    """Return a case that rewrites one Frontmatter value, whatever it holds now.

    Naming the key rather than its current text keeps the break working when
    the base document's own status or version changes.
    """

    def build() -> tuple[str, str]:
        text = document(relative)
        pattern = re.compile(rf"(?m)^{re.escape(key)}:.*$")
        if pattern.search(text) is None:
            raise AssertionError(f"{relative} declares no {key!r} key")
        return relative, pattern.sub(f"{key}: {value}", text, count=1)

    return build


def drop_key(relative: str, key: str):
    """Return a case that removes one Frontmatter key."""

    def build() -> tuple[str, str]:
        text = document(relative)
        pattern = re.compile(rf"(?m)^{re.escape(key)}:.*\n")
        if pattern.search(text) is None:
            raise AssertionError(f"{relative} declares no {key!r} key")
        return relative, pattern.sub("", text, count=1)

    return build


def spec_profile(payload: dict) -> dict:
    return next(item for item in payload["profiles"] if item["id"] == "sdlc:spec")


def conditional_non_goals(payload: dict) -> None:
    """Make the Spec's Out of Scope H3 conditional on any of its statuses."""
    profile = spec_profile(payload)
    for h2 in profile["form_contract"]["sections"]:
        for h3 in h2["children"]:
            if h3["section_id"] == "spec.scope.2":
                h3["requiredness"] = "conditional"
                h3["condition"] = "any status"
    profile["template_definition"]["conditions"] = [
        {
            "section_id": "spec.scope.2",
            "evaluation": "front-matter",
            "basis": "Synthetic: every status requires the section.",
            "keys_any": [],
            "statuses_any": list(profile["allowed_statuses"]),
        }
    ]


def conditional_section_codes() -> list[str]:
    """Validate the Spec with Out of Scope demoted against an in-memory seeded form.

    Every form-bound profile is pinned, so a seeded Registry file cannot load;
    the parsed profile is replaced on the loaded Registry instead.
    """
    from scripts.lib.registry_profile_parsing import profile_from_data

    payload = registry_payload()
    conditional_non_goals(payload)
    seeded_profile = profile_from_data(spec_profile(payload))
    registry = loaded_registry()
    registry = replace(
        registry,
        profiles=tuple(
            seeded_profile if p.id == seeded_profile.id else p
            for p in registry.profiles
        ),
    )
    text = document(SPEC)
    text = edit_role_document(text, ("### Out of Scope\n", "#### Out of Scope\n"))
    return [
        item.code
        for item in contracts.validate_document(registry, path=SPEC, text=text)
    ]


def seeded(mutate, *replacements: tuple[str, str]):
    """Return a case that seeds the Registry before breaking the document."""

    def build(payload: dict) -> tuple[str, str]:
        mutate(payload)
        text = document(SPEC)
        text = edit_role_document(text, *replacements)
        return SPEC, text

    return build


def _swapped_key_order() -> tuple[str, str]:
    """Swap the first two Frontmatter keys without naming their values."""

    lines = document(SPEC).splitlines(keepends=True)
    lines[1], lines[2] = lines[2], lines[1]
    return SPEC, "".join(lines)


def governed_skill_document() -> str:
    profile = next(
        item for item in loaded_registry().profiles if item.id == "governance:skill"
    )
    paths = sorted(
        {
            path
            for target in profile.targets
            for path in ROOT.glob(target)
            if path.is_file()
        }
    )
    if not paths:
        raise AssertionError("no registered native Skill source was found")
    return paths[0].relative_to(ROOT).as_posix()


SKILL = governed_skill_document()


def rejected_native_skill_profile() -> list[str]:
    profile = next(
        item for item in loaded_registry().profiles if item.id == "governance:skill"
    )
    # A forged typed object tests the parser's own boundary after the Registry
    # loader has already rejected this combination through its separate case.
    _, diagnostics = contracts.parse_profile_frontmatter(
        document(SKILL), path=SKILL, profile=replace(profile, id="governance:role")
    )
    return [item.code for item in diagnostics]


FRONTMATTER_CASES = {
    "FM_SKILL_DESCRIPTION": Case("document", set_key(SKILL, "description", '""')),
    "FM_SKILL_NAME": Case("document", set_key(SKILL, "name", '"wrong--name"')),
    "FM_SKILL_STRING": Case("document", set_key(SKILL, "  title", "false")),
    "FM_SKILL_METADATA": Case(
        "document", edit(SKILL, ("  title:", "  unknown.title:"))
    ),
    "FM_SKILL_ENVELOPE": Case(
        "document", edit(SKILL, ("metadata:\n", 'allowed-tools: "Bash"\nmetadata:\n'))
    ),
    "FM_SKILL_PROFILE": Case("codes", rejected_native_skill_profile),
    "FM_MISSING_OPENING_DELIMITER": Case(
        "document", lambda: (SPEC, "# Title\n\n## Purpose\n\nText.\n")
    ),
    "FM_MISSING_CLOSING_DELIMITER": Case(
        "document", lambda: (SPEC, drop_closing_delimiter(document(SPEC)))
    ),
    "FM_FRONTMATTER_NOT_FIRST_LINE": Case(
        "document", lambda: (SPEC, "\n" + document(SPEC))
    ),
    "FM_DUPLICATE_KEY": Case(
        "document", edit(SPEC, ('layer: "specs"\n', 'layer: "specs"\nlayer: "specs"\n'))
    ),
    "FM_EMPTY_KEY": Case("document", edit(SPEC, ('layer: "specs"\n', ': "specs"\n'))),
    "FM_INVALID_KEY": Case(
        "document", edit(SPEC, ('layer: "specs"\n', 'la yer: "specs"\n'))
    ),
    "FM_INVALID_ENTRY": Case("document", edit(SPEC, ('layer: "specs"\n', "layer\n"))),
    "FM_UNSUPPORTED_SEQUENCE": Case(
        "document", edit(SPEC, ('layer: "specs"\n', "layer:\n  - specs\n"))
    ),
    "FM_UNSUPPORTED_NESTED_MAP": Case(
        "document", edit(SPEC, ('layer: "specs"\n', "layer:\n  inner: specs\n"))
    ),
    "FM_UNSUPPORTED_COMMENT": Case(
        "document", edit(SPEC, ('layer: "specs"\n', '# note\nlayer: "specs"\n'))
    ),
    "FM_UNSUPPORTED_ANCHOR": Case(
        "document", edit(SPEC, ('layer: "specs"', "layer: &anchor specs"))
    ),
    "FM_UNSUPPORTED_ALIAS": Case(
        "document", edit(SPEC, ('layer: "specs"', "layer: *alias"))
    ),
    "FM_UNSUPPORTED_TAG": Case(
        "document", edit(SPEC, ('layer: "specs"', "layer: !!str specs"))
    ),
    "FM_UNSUPPORTED_MERGE_KEY": Case(
        "document", edit(SPEC, ('layer: "specs"\n', '<<: *base\nlayer: "specs"\n'))
    ),
    "FM_UNSUPPORTED_BLOCK_SCALAR": Case(
        "document", edit(SPEC, ('layer: "specs"', "layer: |"))
    ),
    "FM_UNSUPPORTED_BOM": Case("document", lambda: (SPEC, "﻿" + document(SPEC))),
    "FM_INVALID_QUOTED_SCALAR": Case("document", set_key(SPEC, "version", '"0.1.0')),
    "FM_INVALID_TYPED_FIELD": Case(
        "document",
        edit(
            DIAGNOSTIC_PLAN_PATH,
            ('parent_ids: ["SPEC-9998"]', 'parent_ids: ["SPEC-9998", "SPEC-9998"]'),
        ),
    ),
    "FM_EMPTY_VALUE": Case("document", edit(SPEC, ('layer: "specs"', "layer: "))),
}

DOCUMENT_CASES = {
    "DOC_REQUIREMENT_INTERFACE_REFERENCE": Case(
        "document",
        lambda: (
            "docs/01.requirements/0001-agentic-sdlc-template-governance.md",
            append_role_document(
                document(
                    "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
                ),
                "\nA missing interface reference REQ-0001-IF-9999 needs an explicit owner.\n",
            ),
        ),
    ),
    "DOC_COMMON_DOCUMENT": Case(
        "document",
        lambda: (SPEC, document(SPEC).replace("### 본문과 규칙\n", "### Missing\n", 1)),
    ),
    "DOC_INVALID_OFFSET_DATETIME": Case(
        "document",
        lambda: (
            "docs/05.operations/04.incidents/2026/inc-0001-seeded/incident.md",
            '---\ntitle: "Seeded Incident"\nversion: "1.0.0"\n'
            'type: "operation/incident"\nstatus: "resolved"\n'
            'owner: "QA Inspector"\nupdated: "2026-09-28"\n'
            'layer: "operations"\nartifact_id: "inc-2026-0001"\n'
            'component: "incident"\nresolved_at: "2026-09-28T12:00:00"\n'
            'resolution_evidence: "Recovered service."\n---\n\n# Seeded Incident\n',
        ),
    ),
    "DOC_INVALID_STABLE_TASK_ID": Case(
        "document",
        set_key(
            DIAGNOSTIC_TASK_PATH,
            "initial_authorization",
            '"SPEC-9998-TSK-invalid"',
        ),
    ),
    "DOC_MISSING_KEY": Case("document", drop_key(SPEC, "owner")),
    "DOC_FORBIDDEN_KEY": Case(
        "document",
        edit(SPEC, ('layer: "specs"\n', 'layer: "specs"\nprofile: "spec-package"\n')),
    ),
    "DOC_UNKNOWN_KEY": Case(
        "document",
        edit(SPEC, ('layer: "specs"\n', 'layer: "specs"\nunregistered: "value"\n')),
    ),
    "DOC_INVALID_KEY_ORDER": Case("document", _swapped_key_order),
    "DOC_INVALID_LAYER": Case(
        "document", edit(SPEC, ('layer: "specs"', 'layer: "unregistered"'))
    ),
    "DOC_INVALID_STATUS": Case("document", set_key(SPEC, "status", '"unregistered"')),
    "DOC_INVALID_VERSION": Case("document", set_key(SPEC, "version", '"one"')),
    "DOC_UNQUOTED_VERSION": Case("document", set_key(SPEC, "version", "0.1.0")),
    "DOC_INVALID_DATE": Case("document", set_key(SPEC, "updated", '"2026-13-45"')),
    "DOC_UNQUOTED_DATE": Case("document", set_key(SPEC, "updated", "2026-09-02")),
    "DOC_INVALID_RELATION_ARRAY": Case(
        "document",
        edit(
            "docs/02.architecture/02.decisions/0022-form-generation-8-and-generation-7-projection.md",
            ('supersedes: ["ADR-0016"]', 'supersedes: "ADR-0016"'),
        ),
    ),
    "DOC_INVALID_BOOLEAN": Case(
        "document_forced_formats",
        seeded(
            lambda payload: spec_profile(payload)["scalar_formats"].update(
                {"owner": "boolean"}
            ),
            ('owner: "Governance Architect"', 'owner: "true"'),
        ),
    ),
    "DOC_TASK_EFFECTIVE_UNAVAILABLE": Case(
        "document",
        drop_key(DIAGNOSTIC_TASK_PATH, "status"),
    ),
    "DOC_H1_TITLE_MISMATCH": Case(
        "document", edit(GUIDE, ("\n# Workspace Onboarding", "\n# Onboarding"))
    ),
    # No live profile declares a conditional section; seed one on a copy.
    "DOC_CONDITIONAL_SECTION_MISSING": Case("codes", conditional_section_codes),
    "DOC_TABLE_ROWS": Case(
        "document",
        lambda: (SPEC, re.sub(r"(?m)^\| AC-[^\n]+\n", "", document(SPEC))),
    ),
    "DOC_MISSING_SUBSECTION": Case(
        "document", edit(GUIDE, ("### Authority\n", "#### Authority\n"))
    ),
    "DOC_UNKNOWN_SUBSECTION": Case(
        "document", edit(GUIDE, ("### Authority\n", "### Access\n"))
    ),
    "DOC_SUBSECTION_ORDER": Case(
        "document",
        edit(
            GUIDE,
            ("### Audience\n", "### @@\n"),
            ("### Outcome\n", "### Audience\n"),
            ("### @@\n", "### Outcome\n"),
        ),
    ),
    "DOC_DUPLICATE_SUBSECTION": Case(
        "document",
        edit(
            GUIDE,
            ("### Next Action\n", "### Symptoms\n\nRepeated.\n\n### Next Action\n"),
        ),
    ),
    "DOC_NONSUBSTANTIVE_SUBSECTION": Case(
        "document",
        lambda: (
            GUIDE,
            re.sub(
                r"(##### Expected Results\n).*?(?=\n#### Troubleshooting)",
                r"\1\n- [ ]\n",
                document(GUIDE),
                flags=re.S,
            ),
        ),
    ),
    "DOC_TABLE_COLUMNS": Case(
        "document",
        edit(
            "docs/05.operations/04.incidents/2026/inc-0001-pr-runner-isolation/incident.md",
            ("| 시각 | 확인된 사실 | 출처 |", "| 확인된 사실 | 시각 | 출처 |"),
        ),
    ),
    "DOC_SECTION_ORDER": Case(
        "document",
        edit(
            GUIDE,
            ("## Purpose\n", "## @@\n"),
            ("## Prerequisites\n", "## Purpose\n"),
            ("## @@\n", "## Prerequisites\n"),
        ),
    ),
    "DOC_NONSUBSTANTIVE_SECTION": Case(
        "document",
        lambda: (
            GUIDE,
            re.sub(
                r"(#### Purpose\n).*?(?=\n#### Prerequisites)",
                r"\1\n- [ ]\n",
                document(GUIDE),
                flags=re.S,
            ),
        ),
    ),
    "DOC_MISSING_SECTION": Case(
        "document", edit(SPEC, ("## Behavior Contract\n", "## Removed\n"))
    ),
    "DOC_UNKNOWN_SECTION": Case(
        "document",
        lambda: (
            SPEC,
            append_role_document(document(SPEC), "\n## Unregistered\n\nText.\n"),
        ),
    ),
    "DOC_DUPLICATE_SECTION": Case(
        "document",
        lambda: (
            SPEC,
            append_role_document(document(SPEC), "\n## Overview\n\nRepeated.\n"),
        ),
    ),
    "DOC_EMPTY_SECTION": Case(
        "document", edit(SPEC, ("## Overview\n\n", "## Overview\n\n## Scope\n\n"))
    ),
    "DOC_UNSAFE_PATH": Case("document", lambda: ("../outside.md", document(SPEC))),
    "DOC_IDENTITY_MISMATCH": Case(
        "document", set_key(SPEC, "artifact_id", '"SPEC-9999"')
    ),
    "DOC_PLACEHOLDER": Case(
        "document",
        lambda: (
            SPEC,
            re.sub(r"^# ", "# {{OWNER}} ", document(SPEC), count=1, flags=re.M),
        ),
    ),
    "DOC_AUTHORING_COMMENT": Case(
        "document",
        edit(SPEC, ("## Overview\n", "## Overview\n\n<!-- authoring note -->\n")),
    ),
    "DOC_README_DOCUMENTS_TABLE": Case(
        "document",
        edit(STAGE_README, ("| Path | Purpose |\n", "")),
    ),
    "DOC_EMPTY_VALUE": Case(
        "document_with_registry",
        seeded(
            lambda payload: spec_profile(payload)["scalar_formats"].update(
                {"owner": "non-empty"}
            ),
            ('owner: "Governance Architect"', 'owner: "   "'),
        ),
    ),
    "DOC_UNQUOTED_STRING": Case(
        "document_with_registry",
        seeded(
            lambda payload: spec_profile(payload)["scalar_formats"].update(
                {"owner": "quoted-string"}
            ),
            ('owner: "Governance Architect"', "owner: Governance Architect"),
        ),
    ),
    "DOC_NONCANONICAL_SCALAR_QUOTE": Case(
        "document", set_key(SPEC, "owner", "Governance Architect")
    ),
    "DOC_FORBIDDEN_SECTION": Case(
        "document_with_registry",
        seeded(
            lambda payload: spec_profile(payload).update(
                {"forbidden_sections": ["Extra"]}
            ),
            ("## Scope\n", "## Extra\n\n## Scope\n"),
        ),
    ),
}

CASES = {**FRONTMATTER_CASES, **DOCUMENT_CASES}


class DocumentDiagnosticEmissionTests(DiagnosticEmissionTestCase):
    def test_effective_task_status_seed_changes_a_valid_task(self) -> None:
        path = DIAGNOSTIC_TASK_PATH
        baseline = [
            item.code
            for item in contracts.validate_document(
                loaded_registry(), path=path, text=document(path)
            )
        ]
        self.assertNotIn("DOC_TASK_EFFECTIVE_UNAVAILABLE", baseline)
        self.assertIn(
            "DOC_TASK_EFFECTIVE_UNAVAILABLE",
            run_case(DOCUMENT_CASES["DOC_TASK_EFFECTIVE_UNAVAILABLE"]),
        )

    def test_every_registered_case_emits_its_code(self) -> None:
        self.assertTrue(CASES)
        for code, case in sorted(CASES.items()):
            with self.subTest(code=code):
                self.assert_emits(code, case)


if __name__ == "__main__":
    unittest.main()
