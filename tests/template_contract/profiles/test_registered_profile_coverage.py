#!/usr/bin/env python3
"""Verify every registered profile and native form can produce a valid document."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import unittest

from scripts.lib.common_document import (
    native_payload,
    profile_binding,
    wrap_document,
)
from tests.template_contract.support.document_contract_support import *  # noqa: F401,F403

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


class RegisteredProfileSynthesisTests(unittest.TestCase):
    """SPEC-0061: every registered profile can actually produce a valid document.

    Eleven registered profiles have no instance in this repository. Their
    contracts were exercised only by unit tests over the contract functions,
    never by a document travelling the path a real one takes. That gap hid a
    real defect: the package-owner path binding named the audit and research
    families and never the data family, so a data manifest could not have bound
    its identifier.
    """

    PACKAGE_NUMBER = "0999"
    MEMBER_NUMBER = "0998"
    YEAR = "2026"

    @classmethod
    def setUpClass(cls) -> None:
        registry, diagnostics = contracts.load_registry(REGISTRY_PATH, repo_root=ROOT)
        assert registry is not None and not diagnostics
        cls.registry = registry

    @classmethod
    def concrete_path(cls, target: str) -> str:
        """Turn a registered target glob into one concrete path.

        The replacements run longest pattern first so a member or incident stem
        is consumed before the bare four-digit group inside it.
        """

        value = target
        for pattern, replacement in (
            ("m[0-9][0-9][0-9][0-9]-*", f"m{cls.MEMBER_NUMBER}-synthetic"),
            ("tsk-[0-9][0-9][0-9][0-9]-*", f"tsk-{cls.MEMBER_NUMBER}-synthetic"),
            ("inc-[0-9][0-9][0-9][0-9]-*", f"inc-{cls.PACKAGE_NUMBER}-synthetic"),
            ("[0-9][0-9][0-9][0-9]/", f"{cls.YEAR}/"),
            ("[0-9][0-9][0-9][0-9]-*", f"{cls.PACKAGE_NUMBER}-synthetic"),
            ("*", "synthetic"),
        ):
            value = value.replace(pattern, replacement)
        return value

    @staticmethod
    def resolve_identity_form(form: str, path: str, fields: dict) -> str:
        """Resolve an identity form with a reader independent of the binder.

        Reusing the binder here would make the coverage agree with itself.
        Reading the tokens separately makes agreement between the two evidence.
        """

        segments = path.split("/")
        filename_number = re.search(r"(?<![0-9])([0-9]{4})(?![0-9])", segments[-1])
        directory_number = None
        for segment in reversed(segments[:-1]):
            match = re.search(r"(?<![0-9])([0-9]{4})-", segment)
            if match is not None:
                directory_number = match.group(1)
                break
        year_directory = next(
            (
                segment
                for segment in segments[:-1]
                if re.fullmatch(r"[0-9]{4}", segment)
            ),
            "",
        )
        tokens = {
            "filename_number": filename_number.group(1) if filename_number else "",
            "directory_number": directory_number or "",
            "year_directory": year_directory,
            "retired_prefix": "ADR",
            **fields,
        }
        return re.sub(
            r"\{(\w+)\}", lambda match: tokens.get(match.group(1), match.group(0)), form
        )

    @classmethod
    def synthesize(cls, profile, target: str) -> tuple[str, str]:
        path = cls.concrete_path(target)
        identity = profile.stable_identity
        fields: dict[str, object] = {}
        if "spec_id" in profile.required_keys:
            fields["spec_id"] = f"SPEC-{cls.PACKAGE_NUMBER}"
        if "parent_ids" in profile.required_keys:
            suffix = "" if profile.id == "sdlc:plan" else "-PLAN-0001"
            fields["parent_ids"] = [f"SPEC-{cls.PACKAGE_NUMBER}{suffix}"]
        for key in identity.keys:
            if key in fields:
                continue
            if key in identity.identity_forms:
                fields[key] = cls.resolve_identity_form(
                    identity.identity_forms[key], path, fields
                )
            elif key in identity.prefixes:
                fields[key] = f"{identity.prefixes[key]}-{cls.PACKAGE_NUMBER}"
            elif key == "component":
                fields[key] = profile.profile
        # Only a profile that requires `layer` needs one synthesized, and only a
        # profile that does not pin one needs it derived from the target.
        layer_value = profile.layer
        if not layer_value and "layer" in profile.required_keys:
            layer_value = cls.layer_for(target)
        values = {
            "name": Path(path).parent.name,
            "description": "Inspect a bounded synthetic change when explicitly requested.",
            "title": "Synthetic Document",
            "version": "1.0.0",
            "owner": "Governance Architect",
            "layer": layer_value,
            "status": profile.allowed_statuses[0],
            "updated": "2026-09-02",
            "archived_at": "2026-09-02",
            "created": "2026-09-02",
            "archive_reason": "Synthetic reason",
            "type": profile.authored_type
            or f"{profile.document_type}/{profile.profile}",
            **fields,
        }
        if profile.frontmatter_mode == "agent-skill":
            # Independent writer for the public native format, not the parser
            # or renderer under test. Governed meanings remain in metadata.
            entries = [f'{key}: "{values[key]}"' for key in ("name", "description")]
            entries.append("metadata:")
            entries.extend(
                f'  {key}: "{values[key]}"'
                for key in profile.required_keys
                if key not in {"name", "description"}
            )
            frontmatter = "\n".join(entries)
        else:
            frontmatter = "\n".join(
                f"{key}: {json.dumps(values[key], ensure_ascii=False)}"
                for key in (
                    tuple(profile.required_keys[:3])
                    + ("status",)
                    + tuple(profile.required_keys[3:])
                    if profile.id == "sdlc:task"
                    and "status" not in profile.required_keys
                    else profile.required_keys
                )
            )
        index_table = "| Path | Purpose |\n| --- | --- |\n"
        owns_index = bool(profile.readme.get("documents_table"))
        # The Task's declared tables carry its evidence and decisions (below).
        task_sections: dict[str, str] = {}
        parent = profile.readme.get("documents_parent") if owns_index else None
        role_heading = profile.readme.get("documents_heading") if owns_index else None
        if owns_index:
            assert parent in profile.required_sections and isinstance(role_heading, str)
        # A common-form profile also requires its registered H3s under each H2.
        h2_ids = {
            item.title: item.section_id
            for item in profile.form_sections
            if item.level == 2
        }

        tables: dict[str, list[list[str]]] = {}
        enum_sample: dict[str, str] = {}
        local_tables: dict[tuple[str, ...], list[list[str]]] = {}
        for declared in (profile.template_definition or {}).get("tables", []):
            if "heading_path" in declared:
                local_tables.setdefault(tuple(declared["heading_path"]), []).append(
                    declared["columns"]
                )
            elif declared.get("condition") not in {"multiple_items", "interface_refs"}:
                # The synthetic Task has one item and the synthetic Requirement
                # references no interface, so those conditional tables are absent.
                tables.setdefault(declared["section_id"], []).append(
                    declared["columns"]
                )
                # An enum column's synthetic cell takes its first allowed value.
                for column in declared["column_definitions"]:
                    if "allowed_values" in column:
                        enum_sample.setdefault(
                            column["key"], column["allowed_values"][0]
                        )

        def rendered(columns_list: list[list[str]]) -> str:
            return "".join(
                "\n\n| "
                + " | ".join(columns)
                + " |\n|"
                + " --- |" * len(columns)
                + "\n|"
                + " Synthetic |" * len(columns)
                for columns in columns_list
            )

        def local_table(section: str) -> str:
            """A profile without a common form places its tables by heading path."""
            return "".join(
                rendered(columns)
                if len(path) == 1
                else f"\n\n### {path[1]}\n\nSynthetic authored evidence."
                + rendered(columns)
                for path, columns in local_tables.items()
                if path[0] == section
            )

        # Typed columns of the Task tables need values their reader accepts.
        sample = {
            "Evidence": "EVD-0001",
            "Evidence ID": "EVD-0001",
            "Status": "draft",
            "Criteria": "AC-0999-01",
            "Criterion": "AC-0999-01",
            "Work Unit": "WU1",
            "Result": "NOT_RUN",
            "Required": "true",
            "Resolves": "none",
            "Acceptance": "pending",
            "Intent": "undecided",
            "Method": "review",
            "Command": "review",
            "Exit": "n/a",
            "Current Owner": "Docs Governance",
        }

        def table(section_id: str) -> str:
            return "".join(
                "\n\n| "
                + " | ".join(columns)
                + " |\n|"
                + " --- |" * len(columns)
                + "\n|"
                + "".join(
                    f" {sample.get(c, 'Synthetic') if profile.id == 'sdlc:task' else enum_sample.get(c, 'Synthetic')} |"
                    for c in columns
                )
                for columns in tables.get(section_id, [])
            )

        def registered_h3(section: str) -> set[str]:
            return {
                item.title
                for item in profile.form_sections
                if item.level == 3
                and item.parent_id == h2_ids.get(section)
                and item.requiredness == "required"
            }

        # A registered H4 extension whose condition always holds is required.
        always: dict[tuple[str, str], list[str]] = {}
        for extension in (profile.template_definition or {}).get("extensions", []):
            location = extension["location"]
            if len(location) == 3 and extension["condition"].startswith("always"):
                always.setdefault((location[0], location[1]), []).append(location[2])

        def subsections(section: str) -> str:
            return "".join(
                f"\n\n### {item.title}\n\nSynthetic authored evidence."
                + "".join(
                    f"\n\n#### {title}\n\nSynthetic authored evidence."
                    for title in always.get((section, item.title), [])
                )
                + (
                    f"\n\n#### Documents\n\n{index_table}"
                    if section == parent and item.title == role_heading
                    else ""
                )
                + table(item.section_id)
                for item in profile.form_sections
                if item.level == 3
                and item.parent_id == h2_ids.get(section)
                and item.requiredness == "required"
            )

        body = "\n\n".join(
            f"## {section}\n\n"
            + (
                "Synthetic authored evidence."
                if section == parent and role_heading in registered_h3(section)
                else "Synthetic authored evidence.\n\n"
                f"### {role_heading}\n\n#### Documents\n\n{index_table}"
                if section == parent
                else task_sections.get(section, "Synthetic authored evidence.")
            )
            # A role core table may be bound to the H2 itself.
            + table(h2_ids.get(section, ""))
            + subsections(section)
            + local_table(section)
            for section in profile.required_sections
        )
        if profile.id == "sdlc:task" and values["status"] == "completed":
            body = body.replace("| pending |", "| accepted |").replace(
                "| NOT_RUN | draft synthetic work |",
                "| PASS | synthetic retained terminal shape, not authorization |",
            )
        text = f"---\n{frontmatter}\n---\n\n# Synthetic Document\n\n{body}\n"
        binding = profile_binding(ROOT, profile.id, path)
        if not binding["native_payload"]:
            text = wrap_document(
                text,
                kind=binding["kind"],
                scope={
                    "subject": "Synthetic document",
                    "layer": binding["scope_layer"],
                },
                lifecycle=None if binding["status_mapping"] else "draft",
            )
        return path, text

    # A profile that serves one stage pins its layer. Decision D4 merged the
    # three Stage 01-03 stage-README profiles into one, whose targets sit in
    # three stages and so declare three different layers; that profile requires
    # `layer` and pins none. Synthesis then has to read the layer off the target
    # the same way the document itself does - from the stage it lives in.
    STAGE_LAYERS = {
        "01.requirements": "requirements",
        "02.architecture": "architecture",
        "03.specs": "specs",
        "05.operations": "operations",
        "90.references": "references",
        "98.archive": "archive",
    }

    @classmethod
    def layer_for(cls, target: str) -> str:
        parts = target.split("/")
        if len(parts) > 1 and parts[0] == "docs":
            layer = cls.STAGE_LAYERS.get(parts[1])
            if layer is not None:
                return layer
        raise AssertionError(f"no layer pinned and none derivable from {target}")

    def governed_targets(self):
        for profile in self.registry.profiles:
            if profile.exception_class == "native-format":
                continue
            for target in profile.targets:
                # Retained Stage 98 bodies are kept in Git history, not validated.
                if target.startswith("docs/98.archive/") and not target.startswith(
                    ("docs/98.archive/README", "docs/98.archive/04.tombstones/")
                ):
                    continue
                yield profile, target

    def diagnose(self, path: str, text: str) -> list[str]:
        codes = {
            item.code
            for item in contracts.validate_document(self.registry, path=path, text=text)
        }
        profiles = [
            profile
            for profile in self.registry.profiles
            if any(
                contracts._posix_glob_match(target, path) for target in profile.targets
            )
            # Two profiles may share a path; the authored type decides, as in
            # `resolve_profile`.
            and (
                profile.frontmatter_mode == "agent-skill"
                or f'type: "{profile.authored_type or f"{profile.document_type}/{profile.profile}"}"'
                in text
            )
        ]
        self.assertEqual(1, len(profiles), path)
        parsed, parse_diagnostics = contracts.parse_profile_frontmatter(
            text, path=path, profile=profiles[0]
        )
        if parsed is not None and not parse_diagnostics:
            codes.update(
                item.code
                for item in contracts.validate_repository_contracts(
                    self.registry, (parsed,), root=ROOT
                )
            )
        codes.update(item.code for item in parse_diagnostics)
        return sorted(codes)

    def test_every_registered_profile_produces_a_valid_document(self) -> None:
        checked = 0
        for profile, target in self.governed_targets():
            path, text = self.synthesize(profile, target)
            checked += 1
            with self.subTest(profile=profile.id, path=path):
                self.assertEqual([], self.diagnose(path, text))
        self.assertGreater(checked, 0)

    def test_synthesized_native_skill_keeps_name_and_metadata_boundaries(self) -> None:
        profile = next(
            item for item in self.registry.profiles if item.id == "governance:skill"
        )
        path, text = self.synthesize(profile, profile.targets[0])
        self.assertEqual([], self.diagnose(path, text))
        wrong_name = text.replace('name: "synthetic"', 'name: "another-skill"', 1)
        self.assertNotEqual(text, wrong_name)
        self.assertIn("FM_SKILL_NAME", self.diagnose(path, wrong_name))
        missing_owner = text.replace('  owner: "Governance Architect"\n', "", 1)
        self.assertNotEqual(text, missing_owner)
        self.assertIn("DOC_MISSING_KEY", self.diagnose(path, missing_owner))

    def test_the_profiles_without_an_instance_are_covered(self) -> None:
        """The families this coverage exists for must be inside it."""

        covered = {profile.id for profile, _target in self.governed_targets()}
        without_instance = {
            profile.id
            for profile in self.registry.profiles
            if profile.exception_class != "native-format"
            # `any(ROOT.glob(...) for ...)` is always true: each `glob` call
            # returns a generator object, and a generator is truthy whether or
            # not it yields. Count the yielded paths instead.
            and not any(
                True for target in profile.targets for _match in ROOT.glob(target)
            )
        }
        self.assertTrue(without_instance)
        self.assertEqual(set(), without_instance - covered)

    def test_the_coverage_detects_a_broken_owner_binding(self) -> None:
        """Without this control the coverage could pass while asserting nothing.

        A package owner declares a number its directory must repeat. Moving the
        document to another package directory must break that binding.
        """

        profile = next(
            item for item in self.registry.profiles if item.id == "reference:data-pack"
        )
        path, text = self.synthesize(profile, profile.targets[0])
        moved = path.replace(f"{self.PACKAGE_NUMBER}-synthetic", "0001-elsewhere")
        self.assertNotEqual(path, moved)

        self.assertEqual([], self.diagnose(path, text))
        self.assertIn("ARTIFACT_PATH_ID_MISMATCH", self.diagnose(moved, text))


class RegisteredNativeFormTests(unittest.TestCase):
    """SPEC-0061: a native form satisfies its contract as generated output."""

    @classmethod
    def setUpClass(cls) -> None:
        registry, diagnostics = contracts.load_registry(REGISTRY_PATH, repo_root=ROOT)
        assert registry is not None and not diagnostics
        cls.registry = registry
        cls.native = [
            profile
            for profile in registry.profiles
            if profile.exception_class == "native-format"
        ]

    def test_every_native_form_validates_at_its_target(self) -> None:
        self.assertTrue(self.native)
        for profile in self.native:
            text = native_payload((ROOT / profile.template).read_text(encoding="utf-8"))
            for target in profile.targets:
                path = RegisteredProfileSynthesisTests.concrete_path(target)
                if profile.id in {"governance:claude-skill", "governance:codex-skill"}:
                    rendered = next(ROOT.glob(target))
                    path = rendered.relative_to(ROOT).as_posix()
                    text = rendered.read_text(encoding="utf-8")
                with self.subTest(profile=profile.id, path=path):
                    self.assertEqual(
                        [],
                        contracts.validate_document(
                            self.registry, path=path, text=text
                        ),
                    )


class TemplateInstructionSourceTests(unittest.TestCase):
    """SPEC-0063: a template keeps its instructions where a document cannot copy them."""

    @classmethod
    def setUpClass(cls) -> None:
        registry, diagnostics = contracts.load_registry(REGISTRY_PATH, repo_root=ROOT)
        assert registry is not None and not diagnostics
        cls.registry = registry
        cls.sample = "docs/99.templates/02.templates/03.specs/spec.template.md"
        cls.text = (ROOT / cls.sample).read_text(encoding="utf-8")

    def codes(self, text: str, path: str | None = None) -> list[str]:
        return [
            item.code
            for item in contracts.validate_template_asset(
                self.registry, path=path or self.sample, text=text
            )
        ]

    def test_every_registered_template_keeps_the_source_contract(self) -> None:
        templates = sorted({profile.template for profile in self.registry.profiles})
        self.assertTrue(templates)
        for relative in templates:
            with self.subTest(template=relative):
                text = (ROOT / relative).read_text(encoding="utf-8")
                self.assertNotIn(
                    "DOC_TEMPLATE_VISIBLE_INSTRUCTION",
                    self.codes(text, path=relative),
                )

    def test_a_visible_instruction_is_rejected(self) -> None:
        seeded = self.text.replace(
            "## Overview\n",
            "## Overview\n\nDescribe the observable behavior this document states.\n",
            1,
        )
        self.assertNotEqual(self.text, seeded)
        self.assertIn("DOC_TEMPLATE_VISIBLE_INSTRUCTION", self.codes(seeded))

    def test_a_comment_or_placeholder_is_not_an_instruction(self) -> None:
        cases = {
            "comment": "<!-- Author prompt: Describe the observable behavior. -->",
            "placeholder": "{{OBSERVABLE_BEHAVIOR}}",
            "multiple placeholder lines": "{{FIRST_LINE}}\n{{SECOND_LINE}}",
        }
        for label, insert in cases.items():
            with self.subTest(case=label):
                text = self.text.replace(
                    "## Overview\n", f"## Overview\n\n{insert}\n", 1
                )
                self.assertNotEqual(self.text, text)
                self.assertNotIn("DOC_TEMPLATE_VISIBLE_INSTRUCTION", self.codes(text))


if __name__ == "__main__":
    unittest.main()
