"""Generation-9 Task checks: identified inputs and decided acceptance.

Legacy rows keep their recorded candidate checks. A common-document Task names
its actual inputs, tools and settings, checking explicit Git identities when
supplied. Both forms retain the same decision and failure obligations at every
Task status. Generation-8 bodies remain with the generation-7 reader.
"""

from __future__ import annotations

import dataclasses
import glob
import re
import subprocess
from pathlib import Path

try:
    from .form_generation_nine import generation_of_body, GENERATION9_COLUMNS
    from .form_generations import GENERATION9, _leaves, profile_of
    from .frontmatter_parsing import parse_frontmatter
    from .task_generation7_rows import _cells, criterion_rows_v7
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generation_nine import generation_of_body, GENERATION9_COLUMNS
    from form_generations import GENERATION9, _leaves, profile_of
    from frontmatter_parsing import parse_frontmatter
    from task_generation7_rows import _cells, criterion_rows_v7

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

SHA = re.compile(r"[0-9a-f]{40}\Z")
TREE = re.compile(r"tree:[0-9a-f]{40}\Z")
TASK_ID = re.compile(r"SPEC-([0-9]{4})-TSK-([0-9]{4})\Z")
OPEN = frozenset({"FAIL", "ERROR", "NOT_RUN", "CANCELLED"})
INTENTS = frozenset({"accept", "reject", "not-required", "undecided"})
RESULTS_PATH = ("Verification Evidence", "Results")
DECISIONS_PATH = ("Acceptance Decision", "Criterion Decisions")


def _table(body: str, path: tuple[str, ...]) -> list[dict[str, str]] | None:
    """The rows of the one table directly under `path`, keyed by column."""

    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    body = generation10_view(body)
    for leaf, text in _leaves(body)[1]:
        if leaf != path:
            continue
        lines = [line for line in text.splitlines() if line.lstrip().startswith("|")]
        if len(lines) < 2:
            return None
        header = _cells(lines[0])
        rows = [_cells(line) for line in lines[2:]]
        if header is None or any(
            row is None or len(row) != len(header) for row in rows
        ):
            return None
        return [dict(zip(header, row)) for row in rows]
    return None


def _final_candidate(body: str) -> str | None:
    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    body = generation10_view(body)
    for leaf, text in _leaves(body)[1]:
        if leaf[-1:] != ("Ownership",):
            continue
        for line in text.splitlines():
            cells = _cells(line)
            if cells and len(cells) == 3 and cells[0] == "Final candidate":
                return cells[1].strip("`")
    return None


def _git(root: Path, *args: str) -> int | None:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, timeout=30
        ).returncode
    except (OSError, subprocess.SubprocessError):
        return None


def _shallow(root: Path) -> bool:
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--is-shallow-repository"],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return True
    return out.returncode != 0 or out.stdout.strip() != "false"


def _object_type(root: Path, name: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "cat-file", "-t", name],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def _reaches(root: Path, older: str, newer: str) -> bool | None:
    """True when `older` equals or is an ancestor of `newer`; None if unknown.

    Reachability from the branch, not object existence: a commit that exists
    only as an unreachable object (for example after a squash merge rewrote
    the branch) does not count, so these packages merge with merge commits.
    """

    if older == newer:
        return _object_type(root, older) == "commit" or None
    code = _git(root, "merge-base", "--is-ancestor", older, newer)
    if code == 0:
        return True
    if code == 1:
        return False
    return None


def _tokens(cell: str) -> tuple[list[str], list[str], list[str]]:
    """Commit SHAs, tree:<sha> items, and anything else, from a Candidate."""

    commits, trees, other = [], [], []
    for token in re.split(r"[;,\s]+", cell.replace("`", " ")):
        if not token:
            continue
        if SHA.fullmatch(token):
            commits.append(token)
        elif TREE.fullmatch(token):
            trees.append(token[5:])
        else:
            other.append(token)
    return commits, trees, other


def final_candidate_issues(final: str | None, rows, root: Path | None) -> list[str]:
    """The Final candidate is one full commit SHA reachable from HEAD."""

    if final is None:
        if any(row["Result"] == "PASS" for row in rows):
            return ["a Task with a PASS row needs a Final candidate row in Ownership"]
        return []
    if not SHA.fullmatch(final):
        return [f"Final candidate {final} must be a full 40-hex commit SHA"]
    if root is None:
        return []
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    if head.returncode != 0:
        return ["Final candidate is unavailable: no Git HEAD to bind to"]
    reaches = _reaches(root, final, head.stdout.strip())
    if reaches is None:
        return [
            f"Final candidate {final} is unavailable: shallow clone or no history"
            if _shallow(root)
            else f"Final candidate {final} does not exist"
        ]
    if not reaches:
        return [f"Final candidate {final} is not reachable from HEAD"]
    return []


def _candidate_issues(row: dict[str, str], final: str | None, root: Path | None):
    evidence = row["Evidence"]
    commits, trees, other = _tokens(row["Candidate"])
    automated = row["Method"] == "automated"
    if other or (automated and (len(commits) != 1 or trees)):
        return [
            f"{evidence} automated PASS needs exactly one 40-hex candidate commit"
            if automated
            else f"{evidence} review names a candidate that is not a commit or tree:<sha>"
        ]
    if not commits:
        return [f"{evidence} review PASS cites no reviewed candidate commit"]
    if root is None:
        return []
    issues = []
    for tree in trees:
        if _object_type(root, tree) != "tree":
            issues.append(f"{evidence} tree:{tree} does not resolve to a tree")
    for commit in commits:
        if final is None:
            issues.append(
                f"{evidence} PASS has no Final candidate in Ownership to bind to"
            )
            break
        reaches = _reaches(root, commit, final)
        if reaches is None:
            # Fail closed: a shallow clone cannot prove the commit either way.
            issues.append(
                f"{evidence} candidate {commit} is unavailable: shallow clone or no history"
                if _shallow(root)
                else f"{evidence} candidate {commit} does not exist"
            )
        elif not reaches:
            issues.append(
                f"{evidence} candidate {commit} is not an ancestor of the Final candidate"
            )
    return issues


def _input_git_refs(value: str):
    commits, trees, _ = _tokens(value)
    malformed = []
    for kind, identity in re.findall(r"\b(commit|tree):([^\s;,`]+)", value):
        if SHA.fullmatch(identity) is None:
            malformed.append(f"{kind}:{identity}")
        elif kind == "commit":
            commits.append(identity)
        else:
            trees.append(identity)
    return sorted(set(commits)), sorted(set(trees)), malformed


def _input_issues(row: dict[str, str], final: str | None, root: Path | None):
    """New common forms identify actual inputs without a universal commit pin."""

    value = row["Candidate"].strip().strip("`")
    if (
        not value
        or value.casefold() in {"none", "n/a", "unknown", "head", "latest", "current"}
        or re.search(r"\{\{|\b(?:TODO|TBD)\b", value)
    ):
        return [f"{row['Evidence']} PASS needs an identified input and dependencies"]
    settings = row["Tool and Config"].strip()
    if (
        not settings
        or settings.casefold() in {"none", "n/a", "unknown"}
        or re.search(r"\{\{|\b(?:TODO|TBD)\b", settings)
    ):
        return [f"{row['Evidence']} PASS needs identified tools and settings"]
    commits, trees, malformed = _input_git_refs(value)
    if malformed:
        return [f"{row['Evidence']} has malformed Git input {', '.join(malformed)}"]
    if root is None:
        return []
    issues = []
    for commit in commits:
        if _object_type(root, commit) != "commit":
            issues.append(f"{row['Evidence']} input commit {commit} does not exist")
        elif final is not None and not _reaches(root, commit, final):
            issues.append(
                f"{row['Evidence']} input commit {commit} is outside its declared Final candidate"
            )
    for tree in trees:
        if _object_type(root, tree) != "tree":
            issues.append(f"{row['Evidence']} input tree:{tree} does not exist")
    return issues


def _results_issues(rows, final, root, *, concrete_inputs=False) -> list[str]:
    issues: list[str] = []
    for row in rows:
        evidence = row["Evidence"]
        method, command, exit_code = row["Method"], row["Command"], row["Exit"]
        if method not in {"automated", "review"}:
            issues.append(f"{evidence} Method must be automated or review")
            continue
        if method == "automated" and row["Result"] not in {"NOT_RUN", "CANCELLED"}:
            if not re.fullmatch(r"`[^`;&|]+`", command):
                issues.append(f"{evidence} Command must name one command it ran")
            if re.search(r"independent\s+review", row["Tool and Config"], re.I):
                issues.append(
                    f"{evidence} an automated row cannot claim independent review"
                )
        if method == "review":
            # A review has no process exit; 0 is accepted as "completed".
            if exit_code not in {"n/a", "0"}:
                issues.append(f"{evidence} a review row's Exit must be n/a or 0")
        elif not (
            exit_code.isdigit()
            or (row["Result"] in {"NOT_RUN", "CANCELLED"} and exit_code == "n/a")
        ):
            issues.append(
                f"{evidence} Exit must be an integer, or n/a for a run that did not happen"
            )
        if row["Result"] != "PASS":
            continue
        if re.search(r"02\.architecture/(?:02\.)?decisions/", row["Location"]):
            issues.append(f"{evidence} PASS cannot cite an ADR as its run record")
        if method == "automated":
            if not re.fullmatch(r"`[^`]+`", command):
                issues.append(f"{evidence} automated PASS names no command it ran")
            if exit_code != "0":
                issues.append(f"{evidence} PASS with exit {exit_code} is not a pass")
        elif command != "review":
            issues.append(f"{evidence} review PASS must name review as its Command")
        issues.extend(
            _input_issues(row, final, root)
            if concrete_inputs
            else _candidate_issues(row, final, root)
        )
    return issues


def _scope(row: dict[str, str]) -> tuple[frozenset[str], str]:
    return (
        frozenset(ref.strip() for ref in row["Criteria"].split(";") if ref.strip()),
        row["Work Unit"],
    )


def _resolutions(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Each failed row a later same-scope PASS names in Resolves.

    The same rule as the generation-7 resolution map: the resolving row comes
    later, observes the same criteria and Work Unit, and passed.
    """

    resolved: dict[str, dict[str, str]] = {}
    for index, row in enumerate(rows):
        if row["Result"] != "PASS" or row["Resolves"].strip() in {"", "none"}:
            continue
        earlier = {old["Evidence"]: old for old in rows[:index]}
        for ref in (item.strip() for item in row["Resolves"].split(";")):
            old = earlier.get(ref)
            if old is not None and old["Result"] in OPEN and _scope(old) == _scope(row):
                resolved[ref] = row
    return resolved


def _open_required(rows: list[dict[str, str]], criterion: str) -> list[str]:
    """Required non-PASS rows for a criterion that no later PASS resolves."""

    resolved = _resolutions(rows)
    return [
        row["Evidence"]
        for row in rows
        if row["Required"] == "true"
        and row["Result"] in OPEN
        and criterion in _scope(row)[0]
        and row["Evidence"] not in resolved
    ]


def _newer_failure_issues(
    rows, root: Path | None, *, concrete_inputs=False
) -> list[str]:
    """A FAIL on a newer candidate is never closed by a PASS on an older one."""

    if root is None:
        return []
    issues = []
    for failed, resolver in _resolutions(rows).items():
        token_reader = _input_git_refs if concrete_inputs else _tokens
        old = token_reader(
            next(r for r in rows if r["Evidence"] == failed)["Candidate"]
        )[0]
        new = token_reader(resolver["Candidate"])[0]
        if concrete_inputs and (not old or not new):
            # Scoped input changes still require the generation-7 semantic review.
            continue
        for before in old:
            if any(_reaches(root, before, after) for after in new):
                continue
            issues.append(
                f"{resolver['Evidence']} resolves {failed} from a candidate that "
                f"does not descend from {before}"
            )
    return issues


def _owns(root: Path, task_id: str, criterion: str) -> bool:
    match = TASK_ID.fullmatch(task_id)
    if match is None:
        return False
    spec, number = match.groups()
    for name in glob.glob(
        str(root / f"docs/03.specs/{spec}-*/01.tasks/tsk-{number}-*.md")
    ):
        text = Path(name).read_text(encoding="utf-8")
        parsed, _ = parse_frontmatter(text, path=name)
        status = parsed.fields.get("status") if parsed is not None else None
        if status is not None and status.value == "cancelled":
            return False  # A cancelled Task cannot take a criterion.
        rows, valid = criterion_rows_v7(text)
        if valid and any(row.criterion == criterion for row in rows):
            return True
    return False


def _decision_issues(decisions, results, root, cancelled_criteria, own_id=None):
    issues: list[str] = []
    reassigned: list[str] = []
    unowned: list[str] = []
    for row in decisions:
        criterion, intent = row["Criterion"], row["Intent"]
        target = row["Reassigned To"].strip("`")
        if intent not in INTENTS:
            issues.append(f"{criterion} Intent must be one of {sorted(INTENTS)}")
        if intent != "undecided" and row["Accepted By"].casefold() in {"", "none"}:
            issues.append(f"{criterion} decision names no Accepted By")
        if row["Acceptance"] == "accepted":
            if intent != "accept":
                issues.append(f"{criterion} is accepted without accept intent")
            if not any(criterion in _scope(result)[0] for result in results):
                issues.append(f"{criterion} is accepted with no result row")
            if target.casefold() != "none":
                issues.append(f"{criterion} is both accepted and reassigned")
            for evidence in _open_required(results, criterion):
                issues.append(
                    f"{criterion} is accepted while required {evidence} is open"
                )
        if target.casefold() != "none":
            if target == own_id:
                issues.append(f"{criterion} is reassigned to its own Task")
            elif (
                re.fullmatch(r"AC-[0-9]{4}", criterion)
                and own_id is not None
                and (origin := TASK_ID.fullmatch(own_id))
                and (destination := TASK_ID.fullmatch(target))
                and origin[1] != destination[1]
            ):
                issues.append(f"{criterion} is reassigned outside its owning Spec")
            elif root is not None and not _owns(root, target, criterion):
                issues.append(
                    f"{criterion} reassigned to {target}, which does not hold it"
                )
            reassigned.append(criterion)
        elif "not-required" in {intent, row["Acceptance"]}:
            unowned.append(criterion)
    named = {row["Criterion"] for row in decisions}
    for criterion in sorted(cancelled_criteria - set(reassigned)):
        issues.append(
            f"{criterion} of a cancelled item has no reassigned owner"
            if criterion in named
            else f"{criterion} of a cancelled item has no Criterion Decisions row"
        )
    return issues, tuple(reassigned), tuple(unowned)


def apply_generation9(text: str, result, *, root: Path | None = None):
    """Add the generation-9 checks to a generation-7 reader's result."""

    parsed, errors = parse_frontmatter(text, path="<Task>")
    if parsed is None or errors:
        return result
    body = parsed.body
    try:
        from .common_document import envelope_findings, is_enveloped, role_view
    except ImportError:
        from common_document import envelope_findings, is_enveloped, role_view
    concrete_inputs = is_enveloped(text)
    if concrete_inputs and (outer_issues := envelope_findings(text)):
        return dataclasses.replace(
            result,
            state="unavailable",
            valid=False,
            complete=False,
            issues=tuple([*result.issues, *outer_issues]),
        )
    body = role_view(body)
    if (
        profile_of(body) != "sdlc:task"
        or generation_of_body("sdlc:task", body) != GENERATION9
    ):
        return result
    results = _table(body, RESULTS_PATH)
    decisions = _table(body, DECISIONS_PATH)
    expected = {path: new for (_, path), (_, new) in GENERATION9_COLUMNS.items()}
    issues: list[str] = []
    if results is None or any(tuple(row) != expected[RESULTS_PATH] for row in results):
        issues.append("generation-9 Results table is malformed")
        results = []
    if decisions is None or any(
        tuple(row) != expected[DECISIONS_PATH] for row in decisions
    ):
        issues.append("generation-9 Criterion Decisions table is malformed")
        decisions = []
    final = _final_candidate(body)
    if not concrete_inputs or final is not None:
        issues.extend(final_candidate_issues(final, results, root))
    issues.extend(
        _results_issues(results, final, root, concrete_inputs=concrete_inputs)
    )
    issues.extend(_newer_failure_issues(results, root, concrete_inputs=concrete_inputs))
    states = dict(result.item_states)
    cancelled = {
        criterion
        for item, criteria in result.item_acceptance
        if states.get(item) == "cancelled"
        for criterion in criteria
    } - {
        criterion
        for item, criteria in result.item_acceptance
        if states.get(item) != "cancelled"
        for criterion in criteria
    }
    own_id = parsed.fields.get("artifact_id")
    found, reassigned, unowned = _decision_issues(
        decisions,
        results,
        root,
        cancelled,
        own_id.value if own_id is not None else None,
    )
    issues.extend(found)
    if not issues:
        return dataclasses.replace(
            result, reassigned=reassigned, unowned_not_required=unowned
        )
    return dataclasses.replace(
        result,
        state="unavailable",
        valid=False,
        complete=False,
        issues=tuple([*result.issues, *issues]),
        reassigned=reassigned,
        unowned_not_required=unowned,
    )


def missing_tdd_phases(body: str) -> list[str] | None:
    """The TDD phases a generation-9 behavior Task lacks; None if not gen 9.

    RED is a FAIL row and GREEN a PASS row whose Resolves names a RED row,
    both read from the Results columns. Quality Standards R45 makes an
    expected RED a FAIL with its reproduction context; `Required` states
    whether the row blocks acceptance, not whether it is RED. REFACTOR is a
    review-method PASS row or, the one marker word read, `REFACTOR` in
    Resolution Links.
    """

    if generation_of_body("sdlc:task", body) != GENERATION9:
        return None
    rows = _table(body, RESULTS_PATH) or []
    red = {row["Evidence"] for row in rows if row["Result"] == "FAIL"}
    green = any(
        ref.strip() in red
        for row in rows
        if row["Result"] == "PASS"
        for ref in row["Resolves"].split(";")
    )
    links = next(
        (text for leaf, text in _leaves(body)[1] if leaf[-1:] == ("Resolution Links",)),
        "",
    )
    refactor = any(
        row["Method"] == "review" and row["Result"] == "PASS" for row in rows
    ) or re.search(r"\bREFACTOR\b", links, re.IGNORECASE)
    return [
        phase
        for phase, present in (("RED", red), ("GREEN", green), ("REFACTOR", refactor))
        if not present
    ]


def has_deterministic_completion_check(body: str) -> bool | None:
    """Report an automated PASS for generation 9, or defer to older forms."""

    if generation_of_body("sdlc:task", body) != GENERATION9:
        return None
    return any(
        row["Method"] == "automated" and row["Result"] == "PASS"
        for row in _table(body, RESULTS_PATH) or []
    )


def generation9_cells(body: str) -> list[tuple[str, ...]]:
    """(Evidence, Method, Tool and Config, Exit) per generation-9 Results row."""
    if generation_of_body("sdlc:task", body) != GENERATION9:
        return []
    return [
        (row["Evidence"], row["Method"], row["Tool and Config"], row["Exit"])
        for row in _table(body, RESULTS_PATH) or []
    ]


def generation9_history_preserved(root: Path, path: Path, revision: str | None) -> bool:
    """Each committed generation-9 Results row keeps its own cells (M6)."""
    try:
        from .task_resolution import _git, _horizon_revision
    except ImportError:
        from task_resolution import _git, _horizon_revision
    relative = path.relative_to(root).as_posix()
    commits = _git(
        root,
        "rev-list",
        "--reverse",
        _horizon_revision(root, path, revision),
        "--",
        relative,
    )
    if commits is None:
        return False
    versions = []
    for oid in commits.split():
        source = _git(root, "show", f"{oid.decode()}:{relative}")
        if source is None:
            return False
        parsed, _ = parse_frontmatter(source.decode("utf-8", "replace"), path=relative)
        versions.append(generation9_cells(parsed.body) if parsed else [])
    if revision is None:
        try:
            current, _ = parse_frontmatter(
                path.read_text(encoding="utf-8"), path=relative
            )
        except OSError:
            return False
        versions.append(generation9_cells(current.body) if current else [])
    return all(
        later[: len(earlier)] == earlier
        for earlier, later in zip(versions, versions[1:])
    )
