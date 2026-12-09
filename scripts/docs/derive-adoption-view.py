#!/usr/bin/env python3
"""Regenerate the Stage 99 README adoption view from the Registry (GOV-06).

The Registry's `contract_adoptions` is the ledger; this rewrites only the block
under the README's Adopted Contracts heading. `scripts/validation/docs_ledger.py`
reports any remaining drift.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validation"))
import docs_ledger  # noqa: E402


def derive(root: Path = docs_ledger.ROOT) -> None:
    data = json.loads((root / docs_ledger.REGISTRY).read_text(encoding="utf-8"))
    path = root / docs_ledger.README
    text = path.read_text(encoding="utf-8")
    bounds = docs_ledger._view_bounds(text)
    if bounds is None:
        raise SystemExit("The README has no Adopted Contracts heading to fill")
    view = docs_ledger.render_adoption_view(
        data, level=6 if docs_ledger.is_enveloped(text) else 4
    )
    path.write_text(text[: bounds[0]] + view + text[bounds[1] :], encoding="utf-8")


if __name__ == "__main__":
    derive()
    problems = docs_ledger.ledger_findings()
    for problem in problems:
        print(f"- {problem}")
    sys.exit(1 if problems else 0)
