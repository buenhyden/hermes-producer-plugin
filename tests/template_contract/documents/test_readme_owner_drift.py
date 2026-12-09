"""DOC-10: a README index Owner cell copies its member's front-matter owner."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
for path in (ROOT, ROOT / "scripts/validation", ROOT / "scripts/lib"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from scripts.validation.docs_scan import readme_owner_issues  # noqa: E402

README = """# Stage

| Path | Purpose | Owner |
| --- | --- | --- |
| [0001-req.md](./0001-req.md) | A requirement | [Product Manager](../roles/pm.md) |
| [AGENTS.md](./AGENTS.md) | Router | - |
| [notes](./notes/) | A folder | [Docs Governance](../roles/dg.md) |
"""


class ReadmeOwnerDriftTests(unittest.TestCase):
    def issues(self, owner: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "stage/notes").mkdir(parents=True)
            (root / "stage/README.md").write_text(README, encoding="utf-8")
            (root / "stage/0001-req.md").write_text(
                f'---\ntitle: "Req"\nowner: "{owner}"\n---\n\n# Req\n', encoding="utf-8"
            )
            return readme_owner_issues("stage/README.md", README, root)

    def test_matching_owner_passes(self) -> None:
        self.assertEqual([], self.issues("Product Manager"))

    def test_changed_owner_is_reported(self) -> None:
        issues = self.issues("System Architect")
        self.assertEqual(1, len(issues))
        self.assertIn("DOC_README_OWNER_DRIFT", issues[0])

    def test_dash_cell_on_an_owned_file_is_reported(self) -> None:
        text = README.replace("| [Product Manager](../roles/pm.md) |", "| - |")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "stage").mkdir()
            (root / "stage/0001-req.md").write_text(
                '---\nowner: "Product Manager"\n---\n', encoding="utf-8"
            )
            issues = readme_owner_issues("stage/README.md", text, root)
        self.assertEqual(1, len(issues))

    def test_padded_header_and_folder_readme_are_checked(self) -> None:
        text = README.replace(
            "| Path | Purpose | Owner |", "| Path | Purpose | Owner |  "
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "stage/notes").mkdir(parents=True)
            (root / "stage/0001-req.md").write_text(
                '---\nowner: "Product Manager"\n---\n', encoding="utf-8"
            )
            (root / "stage/notes/README.md").write_text(
                '---\nowner: "Technical Writer"\n---\n', encoding="utf-8"
            )
            issues = readme_owner_issues("stage/README.md", text, root)
        self.assertEqual(1, len(issues))
        self.assertIn("notes", issues[0])

    def test_escaped_pipe_in_purpose_is_not_a_cell_break(self) -> None:
        text = README.replace("| A requirement |", "| A \\| B requirement |")
        self.assertNotEqual(README, text)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "stage").mkdir()
            (root / "stage/0001-req.md").write_text(
                '---\nowner: "Product Manager"\n---\n', encoding="utf-8"
            )
            self.assertEqual([], readme_owner_issues("stage/README.md", text, root))

    def test_folder_without_readme_copies_its_members_shared_owner(self) -> None:
        def issues(
            cell_owner: str, owners: tuple[str, ...], plain: bool = False
        ) -> list[str]:
            text = README.replace("[Docs Governance](../roles/dg.md)", cell_owner)
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "stage/notes").mkdir(parents=True)
                if plain:
                    (root / "stage/notes/plain.md").write_text(
                        "A note without front matter.\n", encoding="utf-8"
                    )
                (root / "stage/0001-req.md").write_text(
                    '---\nowner: "Product Manager"\n---\n', encoding="utf-8"
                )
                for number, owner in enumerate(owners):
                    (root / f"stage/notes/000{number}-n.md").write_text(
                        f'---\nowner: "{owner}"\n---\n', encoding="utf-8"
                    )
                return readme_owner_issues("stage/README.md", text, root)

        self.assertEqual([], issues("Technical Writer", ("Technical Writer",) * 2))
        drift = issues("Docs Governance", ("Technical Writer", "Technical Writer"))
        self.assertEqual(1, len(drift))
        self.assertIn("notes", drift[0])
        self.assertEqual([], issues("Docs Governance", ("A", "B")))
        # A file without front matter states no owner and cannot hide drift.
        drift = issues("Docs Governance", ("Technical Writer",) * 2, plain=True)
        self.assertEqual(1, len(drift))

    def test_live_indexes_have_no_owner_drift(self) -> None:
        for readme in (
            "docs/01.requirements/README.md",
            "docs/02.architecture/README.md",
        ):
            with self.subTest(readme=readme):
                text = (ROOT / readme).read_text(encoding="utf-8")
                self.assertEqual([], readme_owner_issues(readme, text, ROOT))


if __name__ == "__main__":
    unittest.main()
