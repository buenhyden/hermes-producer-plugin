"""The common outer preserves real role and native consumers."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.lib.document_content import _section_map
from scripts.lib.frontmatter_parsing import parse_frontmatter
from tests.template_contract.support.derived_workspace import is_derived  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SOURCE_TREES = ("scripts/lib", "scripts/validation")
BODY = """# A real view

## 문서 개요
### 목적과 독자
An actual reader finds this view.
### 책임과 적용 범위
The named owner maintains its real boundary.
## 내용 계약
### 입력과 전제
The current source supplies the input.
### 본문과 규칙
#### Scope
The actual role owns this scope.
##### Inputs
Concrete source files are the input.
###### Ownership
The named role owns the write.
```markdown
#### This stays literal
```
#### Evidence
The command produced its observed result.
## 적용과 확인
### 적용 방법
Use this view for its declared purpose.
### 확인 기준
Check the real scope and observations.
## 관계와 출처
### 관련 문서
The current owner supplies related documents.
### 외부 근거
No external recommendation is adopted by this synthetic view.
"""
HEADER = """---
title: "A real view"
version: "1.0.0"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-11-20"
scope: {"subject":"Synthetic workspace model","layer":"workspace"}
---
"""


class CommonDocumentTests(unittest.TestCase):
    def test_existing_section_reader_consumes_the_role_inside_the_outer(self):
        sections, duplicate = _section_map(BODY)
        self.assertEqual(["Scope", "Evidence"], list(sections))
        self.assertEqual([], duplicate)
        self.assertIn("### Inputs", sections["Scope"])

    def test_common_reader_rejects_source_meaning_changed_without_adoption(self):
        from scripts.lib.common_document import CONTRACT, BINDINGS, profile_binding

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in (CONTRACT, BINDINGS):
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, destination)
            contract = json.loads((root / CONTRACT).read_text())
            contract["headings"]["문서 개요"][0] = "Unauthorized meaning"
            (root / CONTRACT).write_text(json.dumps(contract))
            with self.assertRaisesRegex(ValueError, "digest"):
                profile_binding(root, "governance:workspace-glossary")

    def test_section_rules_cover_exactly_the_common_subheadings(self):
        from unittest.mock import patch

        from scripts.lib import registry_role_graphs
        from scripts.lib.common_document import CONTRACT, _layout

        contract = json.loads((ROOT / CONTRACT).read_text())
        titles = {title for pair in contract["headings"].values() for title in pair}
        self.assertEqual(titles, set(contract["section_rules"]))
        self.assertTrue(
            all(rule.strip() for rule in contract["section_rules"].values())
        )
        broken = dict(contract["section_rules"])
        broken.pop("외부 근거")
        for rules in (broken, {**broken, "외부 근거": " "}):
            changed = {**contract, "section_rules": rules}
            canonical = json.dumps(
                changed, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            )
            pin = "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            with (
                tempfile.TemporaryDirectory() as directory,
                patch.dict(
                    registry_role_graphs.CONTRACT_SOURCES,
                    {(changed["contract_id"], changed["version"]): pin},
                ),
            ):
                root = Path(directory)
                (root / CONTRACT).parent.mkdir(parents=True)
                (root / CONTRACT).write_text(json.dumps(changed, ensure_ascii=False))
                with self.assertRaisesRegex(ValueError, "section rules"):
                    _layout(root)

    def test_scope_is_a_closed_typed_object(self):
        parsed, errors = parse_frontmatter(HEADER + BODY, path="view.md")
        self.assertEqual([], errors)
        self.assertEqual(
            {"subject": "Synthetic workspace model", "layer": "workspace"},
            json.loads(parsed.fields["scope"].value),
        )
        for scope in (
            '{"subject":"","layer":"workspace"}',
            '{"subject":"Real","layer":"specs"}',
            '{"subject":"Real","layer":"workspace","extra":"wrong"}',
            '{"layer":"workspace"}',
            '{"subject":"Real","layer":[]}',
            '{"subject":"First","subject":"Second","layer":"workspace"}',
        ):
            with self.subTest(scope=scope):
                invalid = HEADER.replace(
                    '{"subject":"Synthetic workspace model","layer":"workspace"}',
                    scope,
                )
                parsed, errors = parse_frontmatter(invalid + BODY, path="view.md")
                self.assertIsNone(parsed)
                self.assertTrue(errors)

    def test_role_view_preserves_lines_and_literal_code(self):
        from scripts.lib.common_document import role_view

        source = HEADER + BODY
        view = role_view(source)
        self.assertEqual(len(source.splitlines()), len(view.splitlines()))
        self.assertTrue(view.startswith(HEADER))
        self.assertIn("# A real view", view)
        self.assertIn("## Scope", view)
        self.assertIn("#### Ownership", view)
        self.assertIn("```markdown\n#### This stays literal\n```", view)
        self.assertEqual(
            source.splitlines().index("#### Scope"),
            view.splitlines().index("## Scope"),
        )

    def test_invalid_outer_is_not_admitted_as_a_usable_role(self):
        from scripts.lib.common_document import envelope_findings, role_view

        for broken in (
            BODY.replace("### 본문과 규칙\n", ""),
            BODY.replace("### 적용 방법\n", "").replace("### 확인 기준\n", ""),
            BODY.replace("## 적용과 확인", "## Unknown outer"),
            BODY.replace("### 목적과 독자", "### 책임과 적용 범위"),
        ):
            with self.subTest(broken=broken):
                self.assertTrue(envelope_findings(broken))
                self.assertEqual(broken, role_view(broken))

    def test_optional_sections_are_omitted_instead_of_pointing_at_the_payload(self):
        from scripts.lib.common_document import (
            common_document_findings,
            envelope_findings,
            pointer_only_sections,
            role_view,
        )

        head, rest = BODY.split("## 문서 개요\n", 1)
        payload = rest.split("### 본문과 규칙\n", 1)[1].split("## 적용과 확인\n", 1)[0]
        minimal = head + "## 내용 계약\n### 본문과 규칙\n" + payload
        self.assertEqual([], envelope_findings(minimal))
        self.assertIn("## Scope", role_view(minimal))
        for broken in (
            minimal + "## 적용과 확인\n### Unknown\nText.\n",
            minimal + "## 관계와 출처\n### 외부 근거\nA.\n### 관련 문서\nB.\n",
        ):
            self.assertTrue(envelope_findings(broken))
        payload_link = (
            HEADER + head + "## 내용 계약\n### 본문과 규칙\n[Scope](#scope)\n"
        )
        self.assertEqual([], pointer_only_sections(payload_link))
        authored = "Check the real scope and observations."
        for pointer, expected in (
            ("Content: [본문과 규칙](#본문과-규칙).", ["확인 기준"]),
            ("확인 기준: [Scope](#scope), [Evidence](#evidence).", ["확인 기준"]),
            ("Document: A. View. Content: [Scope](#scope).", ["확인 기준"]),
            ("[본문과 규칙](#본문과-규칙).", ["확인 기준"]),
            ("See [Scope](#scope).", ["확인 기준"]),
            ("- [Scope](#scope)\n- [Evidence](#evidence)", ["확인 기준"]),
            ("Confirm that every check exits 0: [Scope](#scope).", []),
            (
                "Document: A View. Operators read this first. Details: [Scope](#scope).",
                [],
            ),
            ("After [Scope](#scope):\n\n```bash\nmake setup\n```", []),
            ("Run each check that [Scope](#scope) names.", []),
            ("Content: [Owner](../owner.md).", []),
        ):
            with self.subTest(pointer=pointer):
                source = HEADER + BODY.replace(authored, pointer)
                self.assertEqual(expected, pointer_only_sections(source))
                findings = common_document_findings(
                    source,
                    profile_id="governance:workspace-architecture",
                    path="view.md",
                )
                self.assertEqual(
                    [
                        f"omit `{t}`: it only links back into this document"
                        for t in expected
                    ],
                    findings,
                )

    def test_wrapping_refuses_a_source_without_a_payload(self):
        from scripts.lib.common_document import wrap_document

        with self.assertRaisesRegex(ValueError, "role payload"):
            wrap_document(
                HEADER.split("scope:", 1)[0] + "---\n# Title only\n",
                kind="architecture-description",
                scope={"subject": "sample", "layer": "workspace"},
            )

    def test_wrapper_reads_back_without_changing_existing_payload(self):
        from scripts.lib.common_document import role_view, wrap_document

        source = (
            HEADER.split("scope:", 1)[0]
            + "---\n# A real view\n\n## Scope\nKeep the obligation.\n### Inputs\nKeep the input.\n"
        )
        wrapped = wrap_document(
            source,
            kind="architecture-description",
            scope={"subject": "Synthetic workspace model", "layer": "workspace"},
        )
        self.assertIn("#### Scope\nKeep the obligation.", wrapped)
        self.assertIn("## Scope\nKeep the obligation.", role_view(wrapped))
        self.assertEqual(
            wrapped,
            wrap_document(
                wrapped,
                kind="architecture-description",
                scope={"subject": "Synthetic workspace model", "layer": "workspace"},
            ),
        )

    def test_native_payload_preserves_native_bytes_and_rejects_ambiguity(self):
        from scripts.lib.common_document import native_payload

        native = 'name = "safe-role"\ndeveloper_instructions = "Use the owner."\n'
        source = BODY.replace(
            "#### Scope\n",
            "<!-- native-payload:start -->\n```toml\n"
            + native
            + "```\n<!-- native-payload:end -->\n#### Scope\n",
            1,
        )
        self.assertEqual(native, native_payload(source))
        self.assertEqual(native, native_payload(native))
        for broken in (
            source.replace("<!-- native-payload:end -->", ""),
            source + "<!-- native-payload:start -->\n",
            source.replace("```toml\n", "not a fence\n", 1),
        ):
            with self.subTest(broken=broken):
                with self.assertRaises(ValueError):
                    native_payload(broken)

    def test_metadata_uses_one_kind_and_explicit_execution_lifecycle(self):
        from scripts.lib.common_document import canonical_metadata, profile_binding

        metadata = canonical_metadata(
            HEADER + BODY,
            profile_id="governance:workspace-architecture",
            path="docs/00.workspace/02.architecture/01.descriptions/0001-workspace-control-plane.md",
        )
        self.assertEqual("architecture-description", metadata["kind"])
        self.assertEqual("active", metadata["lifecycle"])
        with self.assertRaises(ValueError):
            canonical_metadata(
                HEADER.replace(
                    'type: "governance/workspace-architecture"',
                    'type: "governance/workspace-architecture"\nkind: "architecture-description"',
                )
                + BODY,
                profile_id="governance:workspace-architecture",
                path="model.md",
            )
        task = (
            HEADER.replace(
                'type: "governance/workspace-architecture"', 'type: "sdlc/task"'
            )
            .replace('status: "active"', 'status: "completed"')
            .replace(
                '"layer":"workspace"',
                '"layer":'
                + json.dumps(profile_binding(ROOT, "sdlc:task")["scope_layer"]),
            )
        )
        with self.assertRaisesRegex(ValueError, "lifecycle"):
            canonical_metadata(task + BODY, profile_id="sdlc:task", path="task.md")
        explicit = task.replace(
            'status: "completed"', 'status: "completed"\nlifecycle: "draft"'
        )
        self.assertEqual(
            "draft",
            canonical_metadata(explicit + BODY, profile_id="sdlc:task", path="task.md")[
                "lifecycle"
            ],
        )

    def test_native_definition_rejects_a_known_but_wrong_kind(self):
        from scripts.lib.common_document import canonical_metadata

        descriptor = HEADER.replace(
            'type: "governance/workspace-architecture"\nstatus: "active"',
            'kind: "native-asset"\nlifecycle: "draft"',
        ).replace('"layer":"workspace"', '"layer":"template"')
        self.assertEqual(
            "native-asset",
            canonical_metadata(
                descriptor + BODY,
                profile_id="governance:codex-agent",
                path="native.template.md",
            )["kind"],
        )
        with self.assertRaisesRegex(ValueError, "explicit profile binding"):
            canonical_metadata(
                descriptor.replace('kind: "native-asset"', 'kind: "guide"') + BODY,
                profile_id="governance:codex-agent",
                path="native.template.md",
            )

    def test_native_fenced_agent_headings_and_blockquote_are_not_outer_sections(self):
        from scripts.lib.common_document import native_payload

        native = "# AGENTS.md\n\n> A native route.\n\n<!-- Author prompt: describe the input. -->\n## Scope\n\n### Allowed Scope\nThe native reader owns this structure.\n"
        start = BODY.index("#### Scope\n")
        end = BODY.index("## 적용과 확인\n")
        definition = (
            BODY[:start]
            + "<!-- native-payload:start -->\n```markdown\n"
            + native
            + "```\n<!-- native-payload:end -->\n"
            + BODY[end:]
        )
        self.assertEqual(native, native_payload(definition))

    def test_only_recorded_unchanged_legacy_facts_are_admitted(self):
        from scripts.lib.common_document import common_document_findings

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            contracts = root / "docs/99.templates/01.contracts"
            contracts.mkdir(parents=True)
            for name in (
                "common-document-contract.json",
                "common-document-bindings.json",
            ):
                shutil.copyfile(
                    ROOT / "docs/99.templates/01.contracts" / name, contracts / name
                )
            bindings_path = contracts / "common-document-bindings.json"
            bindings = json.loads(bindings_path.read_text())
            fact = '---\ntitle: "Recorded fact"\nversion: "1.0.0"\ntype: "reference/data"\nstatus: "published"\nowner: "Researcher"\nupdated: "2026-11-20"\n---\n# Recorded fact\n\n## Facts\nOne observed source.\n'
            path = "docs/90.references/03.data/0001-synthetic/m0001-fact.md"
            bindings["legacy_policy"]["frozen_documents"] = {
                path: {
                    "profile_id": "reference:data",
                    "status": "published",
                    "content_digest": "sha256:"
                    + hashlib.sha256(fact.encode()).hexdigest(),
                }
            }
            bindings_path.write_text(json.dumps(bindings))
            self.assertEqual(
                [],
                common_document_findings(
                    fact,
                    profile_id="reference:data",
                    path=path,
                    root=root,
                    require_outer=True,
                ),
            )
            for source, target in (
                (fact + "Changed.\n", path),
                (fact, path.replace("m0001", "m0002")),
            ):
                self.assertTrue(
                    common_document_findings(
                        source,
                        profile_id="reference:data",
                        path=target,
                        root=root,
                        require_outer=True,
                    )
                )
            proof = bindings["legacy_policy"]["frozen_documents"][path]
            for bad_proof in (
                {key: value for key, value in proof.items() if key != "content_digest"},
                {**proof, "content_digest": "sha256:" + "0" * 64},
                {
                    **proof,
                    "content_digest": proof["content_digest"].removeprefix("sha256:"),
                },
            ):
                with self.subTest(proof=bad_proof):
                    bindings["legacy_policy"]["frozen_documents"][path] = bad_proof
                    bindings_path.write_text(json.dumps(bindings))
                    self.assertTrue(
                        common_document_findings(
                            fact,
                            profile_id="reference:data",
                            path=path,
                            root=root,
                            require_outer=True,
                        )
                    )
            bindings["legacy_policy"]["frozen_documents"][path] = proof
            bindings_path.write_text(json.dumps(bindings))
            boundary = bindings["legacy_policy"]["spec_through"]
            self.assertEqual(
                [],
                common_document_findings(
                    fact,
                    profile_id="sdlc:spec",
                    path=f"docs/03.specs/{boundary:04d}-old/spec.md",
                    root=root,
                    require_outer=True,
                ),
            )
            self.assertTrue(
                common_document_findings(
                    fact,
                    profile_id="sdlc:spec",
                    path=f"docs/03.specs/{boundary + 1:04d}-new/spec.md",
                    root=root,
                    require_outer=True,
                )
            )

    def test_legacy_and_native_body_examples_are_not_common_metadata(self):
        from scripts.lib.common_document import common_document_findings

        body = "# Example\n\n```yaml\nscope: synthetic example\nlifecycle: draft\n```\n"
        for profile, path, text in (
            (
                "sdlc:task",
                "docs/03.specs/0125-old/01.tasks/tsk-0001-old.md",
                '---\ntitle: "Legacy"\n---\n' + body,
            ),
            ("governance:agents-root", "AGENTS.md", body),
        ):
            with self.subTest(profile=profile):
                self.assertEqual(
                    [],
                    common_document_findings(
                        text, profile_id=profile, path=path, require_outer=True
                    ),
                )

    def test_new_metadata_without_the_outer_is_not_a_legacy_alias(self):
        from scripts.lib.common_document import common_document_findings

        self.assertTrue(
            common_document_findings(
                HEADER + "# A real view\n\n## Scope\nReal body.\n",
                profile_id="governance:workspace-architecture",
                path="view.md",
            )
        )

    def test_role_projection_ends_an_unclosed_fence_with_its_list_container(self):
        from scripts.lib.common_document import envelope_findings, role_view

        source = BODY.replace(
            "#### Evidence\n",
            "- Example:\n  ```md\n  ## Fake\n\n#### Evidence\n",
        )
        self.assertEqual([], envelope_findings(source))
        self.assertIn("## Evidence\n", role_view(source))
        self.assertNotIn("## Fake", "\n".join(_section_map(source)[0]))

    def test_copied_path_owner_has_synthetic_authorization_without_source_history(self):
        from scripts.lib.document_contracts import load_registry
        from scripts.lib.lifecycle_transitions import _authorized_initial_evidence
        from tests.template_contract.support.workspace_support import copy_workspace

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "fixture"
            copy_workspace(root)
            registry, errors = load_registry(
                root / "docs/99.templates/registry.json", repo_root=root
            )
            self.assertEqual([], errors)
            relative = "docs/00.workspace/01.project/0002-glossary.md"
            profile = next(
                row
                for row in registry.profiles
                if row.id == "governance:workspace-glossary"
            )
            source = (root / relative).read_text()
            fields = parse_frontmatter(source, path=relative)[0].fields
            if is_derived() and "initial_authorization" not in fields:
                self.skipTest("no initial authorization is recorded here")
            task_id = fields["initial_authorization"].value
            self.assertIsNone(
                _authorized_initial_evidence(
                    registry, root, profile, relative, None, "active", task_id
                )
            )
            task_path = next(
                path
                for path in (root / "docs/03.specs").glob("*/01.tasks/*.md")
                if f'artifact_id: "{task_id}"' in path.read_text()
            )
            text = task_path.read_text()
            self.assertIn("Synthetic fixture", text)
            task_path.write_text(
                "\n".join(
                    line
                    for line in text.splitlines()
                    if not line.startswith(f"| {relative} |")
                )
                + "\n"
            )
            self.assertIsNotNone(
                _authorized_initial_evidence(
                    registry, root, profile, relative, None, "active", task_id
                )
            )

    def test_wrapper_writes_an_outer_section_only_for_authored_text(self):
        from scripts.lib.common_document import role_view, wrap_document

        source = (
            '---\ntitle: "안내"\nversion: "1.0.0"\ntype: "operation/guide"\n'
            'status: "draft"\nowner: "Technical Writer"\n---\n# 안내\n\n'
            "## Purpose\n실제 사용 안내를 유지합니다.\n"
        )
        scope = {"subject": "Synthetic guidance", "layer": "product"}
        wrapped = wrap_document(source, kind="guide", scope=scope)
        self.assertIn("## Purpose\n실제 사용 안내를 유지합니다.", role_view(wrapped))
        self.assertEqual(1, wrapped.count("\n### "))
        described = wrap_document(
            source, kind="guide", scope=scope, overview="운영자가 읽습니다."
        )
        self.assertIn("### 목적과 독자\n\n운영자가 읽습니다.\n", described)
        self.assertEqual(2, described.count("\n### "))

    def test_common_plan_task_ids_bind_only_regular_direct_parent_tasks(self):
        from scripts.lib.common_document import wrap_document
        from scripts.lib.document_path_binding import (
            bound_work_unit_task,
            bound_work_unit_acceptance,
        )
        from scripts.lib.task_evidence import effective_task
        from tests.template_contract.support.generation_nine_fixture import (
            task,
            decision,
            git_repo,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git_repo(root)
            package = root / "docs/03.specs/0126-fixture"
            task_path = package / "01.tasks/tsk-0001-fixture.md"
            task_path.parent.mkdir(parents=True)
            header = (
                '---\ntitle: "Fixture"\nversion: "1.0.0"\nowner: "Docs Governance"\n'
            )
            spec = (
                header
                + 'type: "sdlc/spec"\nstatus: "approved"\nartifact_id: "SPEC-0126"\n---\n# Fixture\n\n## Acceptance Criteria\nLocal AC-0001.\n'
            )
            plan = (
                header
                + 'type: "sdlc/plan"\nstatus: "approved"\nartifact_id: "SPEC-0126-PLAN-0001"\nparent_ids: ["SPEC-0126"]\n---\n# Fixture\n\n## Work Breakdown\n### Work Units\nThe actual assignment is SPEC-0126-TSK-0001.\n'
            )
            authored_task = (
                task(
                    "",
                    decision(
                        intent="undecided",
                        acceptance="pending",
                        evidence="none",
                        accepted_by="none",
                    ),
                    final=None,
                )
                .replace("SPEC-0097", "SPEC-0126")
                .replace("AC-0097-01", "AC-0001")
            )
            scope = {"subject": "Synthetic package", "layer": "product"}
            (package / "spec.md").write_text(
                wrap_document(spec, kind="spec", scope=scope)
            )
            plan_path = package / "plan.md"
            plan_path.write_text(wrap_document(plan, kind="plan", scope=scope))
            wrapped_task = wrap_document(
                authored_task, kind="task", scope=scope, lifecycle="draft"
            )
            task_path.write_text(wrapped_task)
            self.assertEqual(
                task_path, bound_work_unit_task(root, plan_path, "SPEC-0126-TSK-0001")
            )
            state = effective_task(wrapped_task, generation="11.0.0")
            self.assertTrue(state.valid, state.issues)
            self.assertTrue(
                bound_work_unit_acceptance(
                    {"AC-0001"}, "Check actual behavior", state.acceptance_ids
                )
            )
            self.assertFalse(
                bound_work_unit_acceptance(
                    {"AC-0002"}, "Check actual behavior", state.acceptance_ids
                )
            )
            self.assertIsNone(
                bound_work_unit_task(root, plan_path, "SPEC-0126-TSK-9999")
            )
            task_path.write_text(
                wrapped_task.replace(
                    'parent_ids: ["SPEC-0126-PLAN-0001"]',
                    'parent_ids: ["SPEC-0999-PLAN-0001"]',
                )
            )
            self.assertIsNone(
                bound_work_unit_task(root, plan_path, "SPEC-0126-TSK-0001")
            )
            task_path.write_text(wrapped_task)
            plan_path.write_text(
                plan_path.read_text().replace("### 본문과 규칙", "### Broken")
            )
            self.assertIsNone(
                bound_work_unit_task(root, plan_path, "SPEC-0126-TSK-0001")
            )

    def test_native_skill_initial_status_reads_the_output_payload(self):
        from scripts.lib.document_contracts import load_registry
        from scripts.lib.registry_initial_status import validate_initial_status_form
        from pathlib import PurePosixPath

        registry, errors = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        self.assertEqual([], errors)
        profile = next(
            item for item in registry.profiles if item.id == "governance:skill"
        )
        source = (ROOT / profile.template).read_text()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in (
                "docs/99.templates/01.contracts/common-document-contract.json",
                "docs/99.templates/01.contracts/common-document-bindings.json",
            ):
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, destination)
            template = root / profile.template
            template.parent.mkdir(parents=True)
            template.write_text(
                source.replace('lifecycle: "draft"', 'lifecycle: "active"', 1)
            )
            findings = []
            validate_initial_status_form(
                profile,
                PurePosixPath(profile.template),
                root,
                lambda code, **data: findings.append((code, data)),
            )
            self.assertEqual([], findings)
            altered = source.replace('  status: "draft"', '  status: "active"', 1)
            self.assertNotEqual(source, altered)
            template.write_text(altered)
            validate_initial_status_form(
                profile,
                PurePosixPath(profile.template),
                root,
                lambda code, **data: findings.append((code, data)),
            )
            self.assertEqual("REG_INVALID_INITIAL_STATUS", findings[0][0])
            self.assertEqual("active", findings[0][1]["actual"])


if __name__ == "__main__":
    unittest.main()
