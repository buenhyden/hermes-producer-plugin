"""R45-10: every Registry profile projects into the TemplateDefinition schema."""

from __future__ import annotations

import copy
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from shutil import copy2
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import importlib.util  # noqa: E402

_SPEC = importlib.util.spec_from_file_location(
    "project_template_definitions",
    ROOT / "scripts/docs/project-template-definitions.py",
)
projection = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(projection)

REGISTRY = ROOT / "docs/99.templates/registry.json"
SCHEMA = ROOT / "docs/99.templates/01.contracts/template-definition.schema.json"


class TemplateDefinitionProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.validator, _ = projection.schema_validator()

    def errors(self, value: dict) -> list[str]:
        return [error.message for error in self.validator.iter_errors(value)]

    def test_current_edition_pins_schema_and_numeric_grammar(self) -> None:
        record = next(
            r
            for r in self.registry["contract_adoptions"]
            if r["contract_id"] == "TemplateDefinition"
        )
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        frontmatter = json.loads(
            SCHEMA.with_name("document-frontmatter.schema.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            record["content_digest"],
            projection.digest(
                {"schema": schema, "version": frontmatter["properties"]["version"]}
            ),
        )

    def test_every_profile_projects_into_the_schema(self) -> None:
        for profile_id, value in projection.project(self.registry).items():
            with self.subTest(profile=profile_id):
                self.assertEqual([], self.errors(value))

    def test_common_document_projection_preserves_payload_and_binds_current_outer(
        self,
    ) -> None:
        core = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/common-document-contract.json"
            ).read_text()
        )
        projected = projection.project(self.registry)
        for profile in self.registry["profiles"]:
            with self.subTest(profile=profile["id"]):
                document = projected[profile["id"]].get("common_document")
                self.assertIsInstance(
                    document,
                    dict,
                    "the real definition projection must consume the adopted common contract",
                )
                self.assertEqual(core["contract_id"], document["contract_id"])
                self.assertEqual(core["version"], document["version"])
                self.assertEqual(core["headings"], document["headings"])
                self.assertEqual(core["metadata"], document["metadata"])
                self.assertEqual(core["relation_kinds"], document["relation_kinds"])
                self.assertEqual(
                    ["Relation", "Target", "Purpose"],
                    document["relation_table"]["columns"],
                )
                self.assertFalse(document["relation_table"]["required"])
                self.assertEqual(
                    core["payload_profiles"][document["kind"]],
                    document["payload_profile"],
                )
                expected = profile.get("form_contract", {}).get(
                    "sections", profile["template_definition"]["headings"]
                )
                self.assertEqual(expected, projected[profile["id"]]["headings"])
                self.assertIn("conditions", projected[profile["id"]])

    def test_common_projection_rejects_altered_source_and_unregistered_target_binding(
        self,
    ) -> None:
        relative = Path("docs/99.templates/01.contracts")
        profile = next(p for p in self.registry["profiles"] if p["id"] == "sdlc:spec")
        for case in ("source digest", "target binding", "missing profile"):
            with self.subTest(case=case), TemporaryDirectory() as temp:
                root = Path(temp)
                (root / relative).mkdir(parents=True)
                for name in (
                    "common-document-contract.json",
                    "common-document-bindings.json",
                ):
                    copy2(ROOT / relative / name, root / relative / name)
                selected = (
                    root
                    / relative
                    / (
                        "common-document-contract.json"
                        if case == "source digest"
                        else "common-document-bindings.json"
                    )
                )
                data = json.loads(selected.read_text())
                if case == "source digest":
                    data["metadata"]["owner"]["rule"] += " altered"
                elif case == "target binding":
                    data["profiles"][profile["id"]]["target_overrides"][
                        "unregistered.md"
                    ] = {"kind": "spec"}
                else:
                    del data["profiles"][profile["id"]]
                selected.write_text(json.dumps(data))
                with (
                    patch.object(projection, "ROOT", root),
                    self.assertRaises(ValueError),
                ):
                    projection.project_profile(profile, self.registry)

    def test_projection_separates_current_edition_from_contract_identity(self) -> None:
        profiles = projection.project(self.registry)
        bound = profiles["sdlc:requirement"]
        local = profiles["governance:knowledge"]
        bound_form = next(
            p["form_contract"]
            for p in self.registry["profiles"]
            if p["id"] == "sdlc:requirement"
        )
        self.assertEqual(bound_form["contract_id"], bound.get("contract_id"))
        self.assertNotEqual(bound["template_id"], bound.get("contract_id"))
        self.assertEqual(local["template_id"], local.get("contract_id"))
        self.assertNotEqual("profile-local", local["contract_version"])
        for invalid in ("profile-local", "01.2.3", "1.2.3-rc.1", "1.2.3\n"):
            with self.subTest(invalid=invalid):
                self.assertTrue(self.errors({**bound, "contract_version": invalid}))

    def test_the_schema_rejects_release_aliases(self) -> None:
        value = projection.project(self.registry)["operation:runbook"]
        for role in ("Release Notes", "operations:RELEASES", "product-release"):
            with self.subTest(role=role):
                self.assertTrue(self.errors({**value, "role": role}))
        for role in ("Prerelease Analysis", "Changelog"):
            with self.subTest(role=role):
                self.assertEqual([], self.errors({**value, "role": role}))

    def test_cli_rejects_drift_in_the_adopted_edition_or_schema(self) -> None:
        frontmatter = SCHEMA.with_name("document-frontmatter.schema.json")
        for edited, field in (
            (SCHEMA, "purpose"),
            (frontmatter, "version"),
            (REGISTRY, None),
        ):
            with self.subTest(file=edited.name), TemporaryDirectory() as temp:
                root = Path(temp)
                target = root / SCHEMA.parent.relative_to(ROOT)
                target.mkdir(parents=True)
                for original in (REGISTRY, SCHEMA, frontmatter):
                    copy2(original, root / original.relative_to(ROOT))
                changed_path = root / edited.relative_to(ROOT)
                changed = json.loads(changed_path.read_text(encoding="utf-8"))
                if field is None:
                    adoption = next(
                        r
                        for r in changed["contract_adoptions"]
                        if r["contract_id"] == "TemplateDefinition"
                    )
                    adoption["version"] = "16.0.0"
                else:
                    changed["properties"][field]["minLength"] = 2
                changed_path.write_text(json.dumps(changed), encoding="utf-8")
                stderr = StringIO()
                with (
                    patch.object(projection, "ROOT", root),
                    redirect_stdout(StringIO()),
                    redirect_stderr(stderr),
                ):
                    self.assertEqual(1, projection.main())
                self.assertIn("TemplateDefinition adoption digest", stderr.getvalue())

    def test_a_missing_or_unknown_field_fails_the_schema(self) -> None:
        value = projection.project(self.registry)["sdlc:requirement"]
        dropped = copy.deepcopy(value)
        dropped.pop("headings")
        self.assertTrue(self.errors(dropped))
        widened = copy.deepcopy(value)
        widened["extensions"] = [{"condition": "c", "unknown": "x"}]
        self.assertTrue(self.errors(widened))

    def test_section_conditions_project_the_registry_validation_bindings(self) -> None:
        projected = projection.project(self.registry)
        for profile in self.registry["profiles"]:
            with self.subTest(profile=profile["id"]):
                self.assertEqual(
                    profile["template_definition"]["conditions"],
                    projected[profile["id"]].get("conditions"),
                )

        changed = copy.deepcopy(self.registry)
        decision = next(
            p for p in changed["profiles"] if p["id"] == "sdlc:architecture-decision"
        )
        # No live profile declares a condition now; add a synthetic one.
        decision["template_definition"]["conditions"].append(
            {
                "section_id": "decision.consequences.2",
                "evaluation": "front-matter",
                "basis": "Synthetic: a superseding decision records it.",
                "keys_any": ["supersedes"],
                "statuses_any": [],
            }
        )
        self.assertNotEqual(
            projected[decision["id"]], projection.project(changed)[decision["id"]]
        )
        self.assertEqual(
            projection.edition_digests(self.registry),
            projection.edition_digests(changed),
        )

    def test_schema_distinguishes_section_condition_evaluations(self) -> None:
        value = projection.project(self.registry)["operation:guide"]
        condition = {"section_id": "conditional-section", "basis": "Evidence applies"}
        review = {**condition, "evaluation": "content-review"}
        metadata = {
            **condition,
            "evaluation": "front-matter",
            "keys_any": ["supersedes"],
            "statuses_any": [],
        }
        for allowed in (
            [],
            [review],
            [metadata],
            [{**metadata, "keys_any": [], "statuses_any": ["superseded"]}],
        ):
            with self.subTest(allowed=allowed):
                self.assertEqual([], self.errors({**value, "conditions": allowed}))

        for rejected in (
            [{**review, "keys_any": []}],
            [{**condition, "evaluation": "unknown"}],
            [{key: val for key, val in metadata.items() if key != "statuses_any"}],
            [{**metadata, "keys_any": []}],
            [{**metadata, "keys_any": [""]}],
            [{**metadata, "basis": " "}],
        ):
            with self.subTest(rejected=rejected):
                self.assertTrue(self.errors({**value, "conditions": rejected}))
        self.assertTrue(
            self.errors({key: val for key, val in value.items() if key != "conditions"})
        )

    def test_status_required_keys_project_as_conditional(self) -> None:
        rows = {
            row["name"]: row
            for row in projection.project(self.registry)["operation:incident"][
                "metadata"
            ]
        }
        self.assertEqual("conditional", rows["resolved_at"]["requiredness"])
        self.assertIn("resolved", rows["resolved_at"]["condition"])
        guide = {
            row["name"]: row
            for row in projection.project(self.registry)["operation:guide"]["metadata"]
        }
        self.assertEqual("conditional", guide["superseded_by"]["requiredness"])
        self.assertIn("superseded", guide["superseded_by"]["condition"])

    def test_task_status_and_initial_authorization_carry_their_conditions(self) -> None:
        rows = {
            row["name"]: row
            for row in projection.project(self.registry)["sdlc:task"]["metadata"]
        }
        for key, words in (
            ("status", "single-item Task"),
            ("initial_authorization", "initial status"),
        ):
            with self.subTest(key=key):
                self.assertEqual("conditional", rows[key]["requiredness"])
                self.assertIn(words, rows[key]["condition"])

    def test_a_key_condition_must_name_an_optional_key(self) -> None:
        sys.path.insert(0, str(ROOT))
        from scripts.lib.registry_parsing import _parse_registry_text

        data = copy.deepcopy(self.registry)
        task = next(p for p in data["profiles"] if p["id"] == "sdlc:task")
        task["key_conditions"] = {"title": "never"}
        _, diagnostics = _parse_registry_text(json.dumps(data), source_path="r.json")
        self.assertTrue(diagnostics)

    def test_regression_paths_exist_and_promotion_follows_its_targets(self) -> None:
        import re

        stages = (
            ".agents/",
            "docs/00.workspace/",
            "docs/01.requirements/",
            "docs/02.architecture/",
            "docs/05.operations/",
        )
        for profile in self.registry["profiles"]:
            definition = profile["template_definition"]
            with self.subTest(profile=profile["id"]):
                for case in definition["validation"]["regression"]:
                    path = re.match(r"`([^`]+)`", case)
                    self.assertIsNotNone(path, case)
                    self.assertTrue((ROOT / path.group(1)).exists(), case)
                target = (
                    any(t.startswith(stages) for t in profile["targets"])
                    and "readme" not in profile["id"]
                    and profile["id"]
                    not in {"governance:agents-folder", "governance:claude-folder"}
                    and profile.get("prose_language") != "native"
                )
                self.assertEqual(
                    target or profile["id"] == "sdlc:task",
                    "promotion" in definition["relationships"],
                )

    def test_an_unknown_relation_kind_is_rejected(self) -> None:
        from dataclasses import replace

        from scripts.lib.document_contracts import load_registry
        from scripts.lib.registry_role_graphs import validate_form_adoptions

        registry = load_registry(REGISTRY, repo_root=ROOT)[0]
        profiles = list(registry.profiles)
        first = profiles[0]
        profiles[0] = replace(
            first,
            template_definition={
                **first.template_definition,
                "relationships": ["authority", "kinship"],
            },
        )
        found: list[str] = []
        validate_form_adoptions(
            replace(registry, profiles=tuple(profiles)),
            lambda code, **kwargs: found.append(code),
        )
        self.assertIn("REG_INVALID_FORM_ADOPTION", found)

    def test_relationships_come_from_the_registry(self) -> None:
        task = projection.project(self.registry)["sdlc:task"]["relationships"]
        kinds = [entry.split(":", 1)[0] for entry in task]
        self.assertIn("traceability", kinds)
        self.assertIn("promotion", kinds)
        self.assertTrue(all("Reverse:" in entry for entry in task))

    def test_common_contract_digest_is_its_normalized_source(self) -> None:
        import hashlib

        contract = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/common-document-contract.json"
            ).read_text(encoding="utf-8")
        )
        canonical = json.dumps(
            contract, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        digests = projection.edition_digests(self.registry)
        self.assertEqual(
            "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            digests[f"{contract['contract_id']}/{contract['version']}"],
        )
        # Local schema and vocabulary digests are not common-meaning digests.
        self.assertFalse(
            any(
                edition.startswith(("TemplateDefinition/", "repository-vocabulary/"))
                for edition in digests
            )
        )

    def test_digests_are_stable_and_follow_the_registry(self) -> None:
        first = projection.edition_digests(self.registry)
        self.assertEqual(first, projection.edition_digests(self.registry))
        self.assertIn("README-SURFACE-FORM-1/1.0.0", first)
        self.assertIn("workspace-document-role-design/4.0.0", first)
        # Each edition's digest moves when a profile bound to it changes.
        for edition in (
            "README-SURFACE-FORM-1/1.0.0",
            "workspace-document-role-design/4.0.0",
        ):
            changed = copy.deepcopy(self.registry)
            bound = next(
                p
                for p in changed["profiles"]
                if p.get("form_contract")
                and "/".join(
                    (
                        p["form_contract"]["contract_id"],
                        p["form_contract"]["contract_version"],
                    )
                )
                == edition
            )
            bound["template_definition"]["purpose"] += " Changed."
            with self.subTest(edition=edition):
                self.assertNotEqual(
                    first[edition], projection.edition_digests(changed)[edition]
                )

    def test_local_paths_stay_out_of_the_edition_digest(self) -> None:
        moved = copy.deepcopy(self.registry)
        guide = next(p for p in moved["profiles"] if p["id"] == "operation:guide")
        definition = guide["template_definition"]
        definition["consumer_paths"] = ["elsewhere.py"]
        definition["policy_refs"] = ["elsewhere.md"]
        definition["vocabulary_refs"] = ["elsewhere.md"]
        definition["validation"]["regression"] = ["elsewhere passes"]
        definition["migration"]["meaning_map"] = "Another history."
        for key in moved["key_definitions"].values():
            key["consumers"] = ["elsewhere.py"]
        self.assertEqual(
            projection.edition_digests(self.registry),
            projection.edition_digests(moved),
        )


class AdoptionRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from scripts.lib.document_contracts import load_registry

        cls.registry = load_registry(REGISTRY, repo_root=ROOT)[0]

    def codes(self, records) -> list[str]:
        from dataclasses import replace

        from scripts.lib.registry_role_graphs import validate_form_adoptions

        found: list[str] = []
        validate_form_adoptions(
            replace(self.registry, contract_adoptions=tuple(records)),
            lambda code, **kwargs: found.append(code),
        )
        return found

    def test_every_current_contract_is_adopted_with_existing_consumers(self) -> None:
        editions = {
            (r["contract_id"], r["version"]): r
            for r in self.registry.contract_adoptions
        }
        required_contracts = {
            "workspace-document-role-design",
            "repository-vocabulary",
            "TemplateDefinition",
            "QA-STAGES-1",
            "WORKSPACE-DOCUMENT-CORE",
        }
        self.assertLessEqual(required_contracts, {edition[0] for edition in editions})
        profile_ids = {profile.id for profile in self.registry.profiles}
        for edition, record in editions.items():
            with self.subTest(edition=edition):
                self.assertIn(record["state"], {"approved", "adopted"})
                for path in record["scope"]:
                    if path not in profile_ids:
                        self.assertTrue((ROOT / path).exists(), path)
        self.assertEqual([], self.codes(self.registry.contract_adoptions))

    def test_duplicate_edition_is_rejected(self) -> None:
        records = list(self.registry.contract_adoptions)
        self.assertIn("REG_INVALID_FORM_ADOPTION", self.codes(records + records[-1:]))

    def test_bad_state_date_or_digest_is_rejected(self) -> None:
        records = list(self.registry.contract_adoptions)
        vocabulary = next(
            i
            for i, r in enumerate(records)
            if r["contract_id"] == "repository-vocabulary"
        )
        for name, change in {
            "state": {"state": "final"},
            "approved after effect": {"approved_at": "2099-01-01"},
            "digest": {"content_digest": "sha256:" + "0" * 64},
            "impossible date": {"approved_at": "2026-02-31"},
            "impossible effective date": {"effective_from": "2026-02-31"},
            "path-less scope": {"scope": [""]},
        }.items():
            with self.subTest(case=name):
                changed = list(records)
                changed[vocabulary] = {**records[vocabulary], **change}
                self.assertIn("REG_INVALID_FORM_ADOPTION", self.codes(changed))


if __name__ == "__main__":
    unittest.main()
