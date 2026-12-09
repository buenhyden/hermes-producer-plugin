"""Generation 9: the Plan writes the promotion plan; the Task records receipts.

The Plan's Promotion Map > Owner and Receipt rows name each durable meaning's
origin, target document and verification. The integration Task's Promotion
Receipt rows record what was actually reflected, matched to a Plan row by
Promotion ID. Generation-8 Plans and Tasks are left to `task_promotion`.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

try:
    from .form_generation_nine import GENERATION9_COLUMNS, _table_header
    from .task_generation9 import _final_candidate, _table
    from .policy_paths import current_path
    from .task_generation7_rows import RESULTS
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generation_nine import GENERATION9_COLUMNS, _table_header
    from task_generation9 import _final_candidate, _table
    from policy_paths import current_path
    from task_generation7_rows import RESULTS

PLAN_PATH = ("Promotion Map", "Owner and Receipt")
RECEIPT_PATH = ("Handoff", "Promotion Receipt")
ORIGIN = re.compile(r"AC-[0-9]{4}-[0-9]{2,3}|SPEC-[0-9]{4}(?:-PLAN-[0-9]{4})?")
COLUMNS = {path: new for (_, path), (_, new) in GENERATION9_COLUMNS.items()}


def _body(source: str) -> str:
    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    parts = source.split("---", 2)
    body = parts[2] if len(parts) == 3 and parts[0].strip() == "" else source
    return generation10_view(body)


def _generation9(rows, path) -> bool:
    return rows is not None and all(tuple(row) == COLUMNS[path] for row in rows)


def plan_rows(plan_source: str) -> tuple[list[dict[str, str]] | None, list[str]]:
    """A generation-9 Plan's promotion rows and their findings; None if gen 8."""

    rows = _table(_body(plan_source), PLAN_PATH)
    if (
        rows == []
        and _table_header(_body(plan_source), PLAN_PATH) == COLUMNS[PLAN_PATH]
    ):
        return [], ["the generation-9 Plan has no promotion row; state none explicitly"]
    if not rows or not _generation9(rows, PLAN_PATH):
        return None, []
    findings: list[str] = []
    if len(rows) == 1 and rows[0]["Promotion ID"].casefold() == "none":
        return [], []
    seen: set[str] = set()
    for row in rows:
        ident = row["Promotion ID"]
        if ident in seen:
            findings.append(f"Plan promotion {ident} is listed twice")
        seen.add(ident)
        if not re.fullmatch(r"`[^`\s]+`", row["Target Document"]):
            findings.append(f"Plan promotion {ident} names no target document")
        if not ORIGIN.fullmatch(row["Origin"].strip("`")):
            findings.append(
                f"Plan promotion {ident} origin is not an AC, Spec or Plan ID"
            )
    return rows, findings


def _reaches(root: Path, older: str, newer: str) -> bool:
    """`older` equals or is an ancestor of `newer`; False when unknown."""

    try:
        return (
            subprocess.run(
                ["git", "-C", str(root), "merge-base", "--is-ancestor", older, newer],
                capture_output=True,
                timeout=30,
            ).returncode
            == 0
        )
    except (OSError, subprocess.SubprocessError):
        return False


def receipt_findings(
    plan_source: str,
    task_source: str,
    *,
    completed: bool,
    root: Path | None = None,
    task_id: str | None = None,
    final: str | None = None,
) -> list[str]:
    """Cross-check a generation-9 Task receipt against its Plan's rows."""

    if task_id is None:
        match = re.search(r'^artifact_id: "([^"]+)"', task_source, re.M)
        task_id = match.group(1) if match else None
    if final is None:
        final = _final_candidate(_body(task_source))
    planned, findings = plan_rows(plan_source)
    if not completed:
        findings = [i for i in findings if "no promotion row" not in i]
    for row in planned or []:
        # A Plan written before ADR-0028 keeps a moved policy's former path.
        target = current_path(row["Target Document"].strip("`"), root)
        if root is not None and target and not (Path(root) / target).exists():
            findings.append(
                f"Plan promotion {row['Promotion ID']} target {target} does not exist"
            )
    receipts = _table(_body(task_source), RECEIPT_PATH)
    receipt_gen9 = bool(receipts) and _generation9(receipts, RECEIPT_PATH)
    if planned is None:
        if receipt_gen9:
            findings.append(
                "a generation-9 Promotion Receipt needs a generation-9 Plan"
            )
        return findings
    if not receipt_gen9:
        receipts = []
    by_id = {row["Promotion ID"]: row for row in planned}
    seen: set[str] = set()
    for row in receipts or []:
        ident = row["Promotion ID"]
        if ident.casefold() == "none":
            if row["Durable contract"].casefold() not in {"", "none"}:
                findings.append(
                    "a receipt row with Promotion ID none records a real contract"
                )
            continue
        plan = by_id.get(ident)
        if plan is None:
            findings.append(f"receipt {ident} matches no Plan promotion row")
            continue
        if ident in seen:
            findings.append(f"receipt {ident} is recorded more than once")
            continue
        seen.add(ident)
        if current_path(row["Promoted to"].strip("`"), root) != current_path(
            plan["Target Document"].strip("`"), root
        ):
            findings.append(f"receipt {ident} target differs from the Plan row")
        if task_id is not None and plan["Receipt Task"].strip("`") != task_id:
            findings.append(
                f"receipt {ident} is in {task_id}, but the Plan names "
                f"{plan['Receipt Task']} as its receipt Task"
            )
        # The target commit is any commit reachable from the Final candidate;
        # its order against the Plan's approval is not checked, because the
        # promoted text may land before the Plan records its approval.
        commit = row["Target Commit"].strip("`")
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            findings.append(f"receipt {ident} target commit {commit} is not a SHA")
        elif root is not None and not (
            final
            and re.fullmatch(r"[0-9a-f]{40}", final)
            and _reaches(root, commit, final)
        ):
            findings.append(
                f"receipt {ident} target commit {commit} is not reachable from "
                "the Final candidate"
            )
        if row["Consumer Updated"] not in {"yes", "not-needed"}:
            findings.append(
                f"receipt {ident} Consumer Updated must be yes or not-needed"
            )
        if row["Verification Result"] not in RESULTS:
            findings.append(f"receipt {ident} Verification Result is not a result")
        elif completed and row["Verification Result"] != "PASS":
            findings.append(
                f"receipt {ident} of a completed Task must verify with PASS"
            )
        if row["Accepted By"].casefold() in {"", "none"}:
            findings.append(f"receipt {ident} names no Accepted By")
    if completed:
        findings.extend(
            f"Plan promotion {ident} has no Task receipt"
            for ident in sorted(by_id.keys() - seen)
        )
    return findings
