#!/usr/bin/env python3
"""Regenerate the Requirement's Verification Links owners from the AD (DOC-09).

The Architecture Description's Requirement Disposition table is the single
writer; this rewrites only the owners cell of each matching Verification Links row.
`scripts/validation/docs_relations.py` reports any remaining drift.
"""

from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validation"))
import docs_relations  # noqa: E402


def derive(root: Path = docs_relations.ROOT) -> None:
    found, problem = docs_relations.relation_documents(root)
    if problem:
        raise SystemExit(problem)
    if found is None:
        # Same answer as the check: no Requirement and AD means nothing to derive.
        print("No Requirement and Architecture Description pair to derive from.")
        return
    expected = docs_relations.disposition_rows(root)
    if expected is None:
        raise SystemExit("Requirement Disposition table is missing")
    owners = {row[0]: row[1] for row in expected}
    for relative in found[0]:
        path = root / relative
        text = path.read_text(encoding="utf-8")
        parsed = docs_relations.table(text, docs_relations.REQUIREMENT_HEADING)
        if parsed is None:
            continue
        lines = text.split("\n")
        first, rows = parsed
        for offset, row in enumerate(rows):
            if row[0] in owners and len(row) > 1 and row[1] != owners[row[0]]:
                cells = docs_relations.split_row(lines[first + offset])
                cells[1] = owners[row[0]]
                lines[first + offset] = "| " + " | ".join(cells) + " |"
        path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    derive()
    problems = docs_relations.downstream_findings()
    for problem in problems:
        print(f"- {problem}")
    sys.exit(1 if problems else 0)
